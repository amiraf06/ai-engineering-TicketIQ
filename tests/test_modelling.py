import json
import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from ticketiq import config as cfg  # noqa: E402
from ticketiq import predict  # noqa: E402
from ticketiq.modelling import (  # noqa: E402
    MODELS,
    detailed_score,
    make_pipeline,
    make_text,
    near_duplicate_groups,
    split,
)

WORDS = ["alpha", "bravo", "charlie", "delta", "echo"]


def learnable_frame(per_label=40):
    """Synthetic data where one word reveals the label, as a positive control."""
    rng = np.random.default_rng(0)
    rows = [
        [f"about {word}", " ".join([word, *rng.choice(list("abcdefghijkl") * 9, 9),
                                     f"token{label}{i}x"]), label]
        for word, label in zip(WORDS, cfg.LABELS)
        for i in range(per_label)
    ]
    return pd.DataFrame(rows, columns=cfg.COLUMNS)


class SplitTests(unittest.TestCase):
    def test_near_duplicates_are_grouped(self):
        base = "my laptop screen flickers whenever the charger is connected at night"
        groups = near_duplicate_groups(
            pd.Series([base, base.upper() + "!! 42", "please cancel my plan", base])
        )
        self.assertEqual(groups[0], groups[1])
        self.assertEqual(groups[0], groups[3])
        self.assertNotEqual(groups[0], groups[2])

    def test_groups_never_span_the_split_and_split_repeats(self):
        frame = learnable_frame()
        groups = np.arange(len(frame)) // 2
        train, test = split(frame, groups)
        self.assertFalse(set(groups[train]) & set(groups[test]))
        self.assertEqual(sorted([*train, *test]), list(range(len(frame))))
        np.testing.assert_array_equal(test, split(frame, groups)[1])


class ModelTests(unittest.TestCase):
    def setUp(self):
        self.frame = learnable_frame()
        self.text = make_text(self.frame)
        self.train, self.test = split(self.frame, np.arange(len(self.frame)))

    def test_models_learn_when_labels_are_learnable(self):
        labels = self.frame[cfg.TARGET]
        for name in MODELS:
            with self.subTest(name):
                model = make_pipeline(name).fit(
                    self.text.iloc[self.train], labels.iloc[self.train]
                )
                result = detailed_score(
                    labels.iloc[self.test], model.predict(self.text.iloc[self.test])
                )
                self.assertGreater(result["macro_f1"], 0.95)
                self.assertEqual(set(result["per_class"]), set(cfg.LABELS))

    def test_vocabulary_excludes_words_seen_only_in_test(self):
        texts = pd.Series(["alpha common", "bravo common"])
        model = make_pipeline("O1_multinomial_nb").fit(texts, cfg.LABELS[:2])
        model.predict(["unseenword"])
        self.assertNotIn("unseenword", model.named_steps["tfidf"].vocabulary_)


class PredictTests(unittest.TestCase):
    def bundle(self, better):
        frame = learnable_frame(5)
        model = make_pipeline("O1_multinomial_nb").fit(make_text(frame), frame[cfg.TARGET])
        return {"model": model, "name": "test", "better_than_chance": better}

    def test_returns_known_label_with_review_notice(self):
        result = predict.predict(self.bundle(True), "about alpha", "alpha problem")
        self.assertEqual(result["suggested_category"], cfg.LABELS[0])
        self.assertIn("human review", result["notice"])
        self.assertIsNone(result["warning"])

    def test_warns_when_model_is_no_better_than_chance(self):
        self.assertIsNotNone(predict.predict(self.bundle(False), "a b", "c d")["warning"])

    def test_rejects_blank_input(self):
        for subject, description in (("", "text"), ("text", "   ")):
            with self.subTest(subject=subject), self.assertRaises(ValueError):
                predict.predict(self.bundle(True), subject, description)


class PublishedEvidenceTests(unittest.TestCase):
    """The committed JSON evidence must describe the same dataset and items."""

    def load(self, *parts):
        return json.loads(cfg.ROOT.joinpath(*parts).read_text(encoding="utf-8"))

    def test_manifests_and_results_agree(self):
        digest = self.load("data", "week3_manifest.json")["output"]["sha256"]
        execution = self.load("data", "pipeline_v1", "tabular", "pipeline_manifest.json")
        results = self.load("evaluation", "model_comparison.json")
        self.assertEqual(execution["outputs"][0]["sha256"], digest)
        self.assertEqual(results["dataset_sha256"], digest)
        self.assertEqual(results["split"]["groups_spanning_train_and_test"], 0)

    def test_week5_specification(self):
        items = self.load("evaluation", "week5_private_eval.json")
        self.assertEqual(len(items), 10)
        self.assertEqual(len({i["input_reference"] for i in items}), 10)
        self.assertGreaterEqual(len({i["category"] for i in items}), 3)


if __name__ == "__main__":
    unittest.main()
