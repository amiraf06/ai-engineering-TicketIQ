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
from scipy.stats import binomtest, chi2_contingency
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


def label_signal(frame, train_text, train_labels, train_groups):
    """Check whether the text says anything about the label.

    Model checks use the training split only. The chi-squared test uses every row,
    as a description of the dataset; nothing is tuned from it.
    """
    table = pd.crosstab(frame[cfg.SUBJECT], frame[cfg.TARGET])
    chi2, p_value, dof, _ = chi2_contingency(table)
    folds = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=cfg.RANDOM_SEED)
    shuffled = np.random.default_rng(cfg.RANDOM_SEED).permutation(train_labels)

    result = {"cross_validation_on_training_split": {}}
    for name in ["majority", *MODELS]:
        predicted = cross_val_predict(
            make_pipeline(name), train_text, train_labels, groups=train_groups, cv=folds
        )
        result["cross_validation_on_training_split"][name] = score(train_labels, predicted)
    predicted = cross_val_predict(
        make_pipeline("O2_linear_svc"), train_text, shuffled, groups=train_groups, cv=folds
    )
    result["cross_validation_on_training_split"]["O2_with_shuffled_labels"] = score(
        shuffled, predicted
    )
    result["subject_vs_label_chi_squared"] = {
        "statistic": round(float(chi2), 2),
        "degrees_of_freedom": int(dof),
        "p_value": round(float(p_value), 4),
    }
    return result


def main():
    frame = load_prepared()
    text, labels = make_text(frame), frame[cfg.TARGET]
    groups = near_duplicate_groups(frame[cfg.DESCRIPTION])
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
        frame, text.iloc[train], labels.iloc[train].to_numpy(), groups[train]
    )
    results["conclusion"] = (
        "At least one model beats the majority-class baseline."
        if any(above_chance.values())
        else "Neither model beats the majority-class baseline; no model is recommended."
    )
    write_json(RESULTS_PATH, results)

    for name, metrics in results["held_out_test"].items():
        print(f"{name:20} accuracy={metrics['accuracy']} macro_f1={metrics['macro_f1']}")
    print(json.dumps(results["label_signal"], indent=2))
    print(results["conclusion"])


if __name__ == "__main__":
    main()
