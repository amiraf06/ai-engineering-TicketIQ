"""Shared split, model definitions and metrics for O1, O2 and O3."""

import re
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from sklearn.dummy import DummyClassifier
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    precision_recall_fscore_support,
)
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.naive_bayes import MultinomialNB
from sklearn.pipeline import Pipeline
from sklearn.svm import LinearSVC

from . import config as cfg
from .prepare import normalize

MODELS = {
    "O1_multinomial_nb": MultinomialNB,
    "O2_linear_svc": lambda: LinearSVC(random_state=cfg.RANDOM_SEED),
}


def make_text(frame):
    return frame[cfg.TEXT]


def make_pipeline(name):
    """TF-IDF lives inside the pipeline, so it is only ever fitted on training data."""
    classifier = (
        DummyClassifier(strategy="most_frequent") if name == "majority" else MODELS[name]()
    )
    return Pipeline([("tfidf", TfidfVectorizer()), ("classifier", classifier)])


def near_duplicate_groups(texts, threshold=cfg.NEAR_DUPLICATE_COSINE, block=400):
    """Group ticket texts whose TF-IDF cosine similarity reaches ``threshold``.

    Uses no labels. Digits and punctuation are ignored, so texts that differ only
    in those are always grouped.
    """
    keys = texts.map(lambda v: re.sub(r"[\W\d_]+", " ", normalize(v)).strip())
    unique = keys.drop_duplicates().tolist()
    position = {key: i for i, key in enumerate(unique)}
    vectors = TfidfVectorizer(token_pattern=r"(?u)\b\w+\b", dtype=np.float32).fit_transform(unique)
    transposed = vectors.T.tocsr()

    def pairs(start):
        similar = (vectors[start : start + block] @ transposed).tocoo()
        hit = similar.data >= threshold
        return similar.row[hit] + start, similar.col[hit]

    with ThreadPoolExecutor(4) as pool:
        found = list(pool.map(pairs, range(0, len(unique), block)))
    rows, columns = (np.concatenate(part) for part in zip(*found))
    graph = coo_matrix((np.ones(len(rows)), (rows, columns)), shape=(len(unique),) * 2)
    component = connected_components(graph, directed=False)[1]
    return keys.map(position).map(lambda i: component[i]).to_numpy()


def split(frame, groups):
    """One stratified split in which no near-duplicate group spans both sides."""
    folds = StratifiedGroupKFold(
        n_splits=round(1 / cfg.TEST_FRACTION), shuffle=True, random_state=cfg.RANDOM_SEED
    )
    train, test = next(folds.split(frame, frame[cfg.TARGET], groups))
    if set(groups[train]) & set(groups[test]):
        raise AssertionError("Near-duplicate group spans train and test.")
    return train, test


def score(truth, predicted):
    precision, recall, f1, _ = precision_recall_fscore_support(
        truth, predicted, labels=cfg.LABELS, average="macro", zero_division=0
    )
    return {
        "accuracy": round(float(accuracy_score(truth, predicted)), 4),
        "macro_precision": round(float(precision), 4),
        "macro_recall": round(float(recall), 4),
        "macro_f1": round(float(f1), 4),
    }


def detailed_score(truth, predicted):
    report = classification_report(
        truth, predicted, labels=cfg.LABELS, output_dict=True, zero_division=0
    )
    return {
        **score(truth, predicted),
        "per_class": {
            label: {k: round(float(v), 4) for k, v in report[label].items()}
            for label in cfg.LABELS
        },
        "confusion_matrix": {
            "labels": cfg.LABELS,
            "rows_true_columns_predicted": confusion_matrix(
                truth, predicted, labels=cfg.LABELS
            ).tolist(),
        },
    }
