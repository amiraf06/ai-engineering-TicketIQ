"""Train O1 and O2, compare them (O3) and test whether the labels are learnable.

    python -m ticketiq.evaluate

Writes evaluation/model_comparison.json and saves both fitted models to models/.
"""

import json
import platform
import time

import joblib
import numpy as np
import pandas as pd
import scipy
import sklearn
from scipy.stats import binomtest
from sklearn.model_selection import StratifiedGroupKFold, cross_val_predict

from . import config as cfg
from .modelling import (
    MODELS,
    detailed_score,
    make_pipeline,
    make_text,
    near_duplicate_groups,
    score,
    split,
)
from .prepare import load_prepared, sha256_bytes, write_json

REPLY_MARKER = r"\b(?:re|sent (?:mon|tues|wednes|thurs|fri|satur|sun)day)\b"
RESULTS_PATH = cfg.EVALUATION_DIR / "model_comparison.json"


def latency_ms(model, texts):
    """Single-ticket prediction time after loading; the first call is a warm-up."""
    model.predict([texts[0]])
    timings = []
    for text in texts:
        start = time.perf_counter()
        model.predict([text])
        timings.append((time.perf_counter() - start) * 1000)
    return {
        "n": len(timings),
        "median": round(float(np.median(timings)), 3),
        "p90": round(float(np.percentile(timings, 90)), 3),
    }


def label_signal(train_text, train_labels, train_groups):
    """Check whether the text carries information about the label.

    Uses the training split only: real labels are compared with shuffled labels.
    """
    folds = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=cfg.RANDOM_SEED)
    shuffled = np.random.default_rng(cfg.RANDOM_SEED).permutation(train_labels)

    def cross_validate(name, labels):
        predicted = cross_val_predict(
            make_pipeline(name), train_text, labels, groups=train_groups, cv=folds, n_jobs=4
        )
        return score(labels, predicted)

    result = {name: cross_validate(name, train_labels) for name in ["majority", *MODELS]}
    result["O2_with_shuffled_labels"] = cross_validate("O2_linear_svc", shuffled)
    return {"cross_validation_on_training_split": result}


def reply_check(text, labels, train, test):
    """Does O2 depend on texts that look like email reply threads?

    Added after the main results were known, as a check on RAI2. It is not a
    selection criterion.
    """
    marked = text.str.contains(REPLY_MARKER).to_numpy()
    clean_train, clean_test = train[~marked[train]], test[~marked[test]]
    trained_on_all = make_pipeline("O2_linear_svc").fit(text.iloc[train], labels.iloc[train])
    trained_on_clean = make_pipeline("O2_linear_svc").fit(
        text.iloc[clean_train], labels.iloc[clean_train]
    )

    def measure(model, rows):
        return {
            "n": len(rows),
            "majority_accuracy": round(float(labels.iloc[rows].value_counts(normalize=True).max()), 4),
            **score(labels.iloc[rows], model.predict(text.iloc[rows])),
        }

    return {
        "marker": REPLY_MARKER,
        "marked_rows": int(marked.sum()),
        "marked_test_rows": measure(trained_on_all, test[marked[test]]),
        "unmarked_test_rows": measure(trained_on_all, clean_test),
        "trained_and_tested_without_marked_rows": measure(trained_on_clean, clean_test),
    }


def main():
    frame = load_prepared()
    text, labels = make_text(frame), frame[cfg.TARGET]
    groups = near_duplicate_groups(frame[cfg.TEXT])
    train, test = split(frame, groups)

    results = {
        "dataset_sha256": sha256_bytes(cfg.PREPARED_PATH.read_bytes()),
        "environment": {
            "python": platform.python_version(),
            "platform": platform.system(),
            "pandas": pd.__version__,
            "scikit-learn": sklearn.__version__,
            "scipy": scipy.__version__,
        },
        "split": {
            "random_seed": cfg.RANDOM_SEED,
            "train_rows": len(train),
            "test_rows": len(test),
            "test_index_sha256": sha256_bytes(",".join(map(str, test)).encode()),
            "near_duplicate_cosine_threshold": cfg.NEAR_DUPLICATE_COSINE,
            "near_duplicate_groups_with_multiple_rows": int(
                (np.bincount(groups) > 1).sum()
            ),
            "groups_spanning_train_and_test": len(set(groups[train]) & set(groups[test])),
        },
        "settings": "scikit-learn defaults for TF-IDF and both classifiers; no tuning",
        "held_out_test": {},
    }

    cfg.MODEL_DIR.mkdir(exist_ok=True)
    majority = make_pipeline("majority").fit(text.iloc[train], labels.iloc[train])
    baseline = majority.predict(text.iloc[test])
    results["held_out_test"]["majority"] = score(labels.iloc[test], baseline)
    chance = float((labels.iloc[test] == baseline).mean())

    above_chance = {}
    for name in MODELS:
        start = time.perf_counter()
        model = make_pipeline(name).fit(text.iloc[train], labels.iloc[train])
        training_seconds = time.perf_counter() - start
        predicted = model.predict(text.iloc[test])
        correct = int((predicted == labels.iloc[test]).sum())
        p_value = float(binomtest(correct, len(test), chance, alternative="greater").pvalue)
        above_chance[name] = p_value < 0.05
        results["held_out_test"][name] = {
            **detailed_score(labels.iloc[test], predicted),
            "training_accuracy": round(
                float(model.score(text.iloc[train], labels.iloc[train])), 4
            ),
            "p_value_better_than_majority": round(p_value, 4),
            "training_seconds": round(training_seconds, 2),
            "latency_ms": latency_ms(model, text.iloc[test].tolist()),
        }
        joblib.dump(
            {"model": model, "name": name, "better_than_chance": above_chance[name]},
            cfg.MODEL_DIR / f"{name}.joblib",
        )

    results["label_signal"] = label_signal(
        text.iloc[train], labels.iloc[train].to_numpy(), groups[train]
    )
    results["reply_check"] = reply_check(text, labels, train, test)
    results["conclusion"] = (
        "Beats the majority-class baseline: "
        + ", ".join(name for name, ok in above_chance.items() if ok)
        if any(above_chance.values())
        else "Neither model beats the majority-class baseline; no model is recommended."
    )
    write_json(RESULTS_PATH, results)

    for name, metrics in results["held_out_test"].items():
        print(f"{name:20} accuracy={metrics['accuracy']} macro_f1={metrics['macro_f1']}")
    print(json.dumps(results["label_signal"], indent=2))
    print(json.dumps(results["reply_check"], indent=2))
    print(results["conclusion"])


if __name__ == "__main__":
    main()
