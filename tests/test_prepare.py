import sys
import unittest
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from ticketiq import config as cfg  # noqa: E402
from ticketiq import prepare  # noqa: E402


def frame(rows):
    return pd.DataFrame(rows, columns=cfg.COLUMNS)


def one_per_label():
    return [[f"Subject {i}", f"Body {i}", label] for i, label in enumerate(cfg.LABELS)]


class CleanTextTests(unittest.TestCase):
    def test_redacts_email(self):
        self.assertEqual(
            prepare.clean_text(" write to a.b@example.com now "),
            "write to [REDACTED_EMAIL] now",
        )

    def test_redacts_phone_like_numbers(self):
        for number in ("1-800-555-0199", "(555) 010-9999", "+60 12 345 6789"):
            with self.subTest(number):
                cleaned = prepare.clean_text(f"call {number} today")
                self.assertIn("[REDACTED_PHONE]", cleaned)
                self.assertNotIn(number[-4:], cleaned)

    def test_keeps_numbers_that_are_not_phone_length(self):
        for text in ("version 1.2.3 .4 5", "step 1        2", "id 12345678901234567890"):
            with self.subTest(text):
                self.assertEqual(prepare.clean_text(text), text)


class PrepareFrameTests(unittest.TestCase):
    def test_removes_conflicts_then_duplicates(self):
        rows = one_per_label() + [
            ["Dup", "same", cfg.LABELS[0]],
            ["Dup", "same", cfg.LABELS[0]],
            ["Clash", "text", cfg.LABELS[0]],
            ["clash ", "TEXT", cfg.LABELS[1]],
        ]
        prepared, counts = prepare.prepare_frame(frame(rows))
        self.assertEqual(len(prepared), 6)
        self.assertEqual(counts["conflicting_groups_excluded"], 1)
        self.assertEqual(counts["conflicting_records_excluded"], 2)
        self.assertEqual(counts["exact_duplicate_rows_removed"], 1)
        self.assertTrue(all(prepare.validate(prepared).values()))

    def test_does_not_change_the_source(self):
        raw = frame(one_per_label())
        before = raw.copy()
        prepare.prepare_frame(raw)
        pd.testing.assert_frame_equal(raw, before)

    def test_rejects_bad_input(self):
        good = frame(one_per_label())
        bad = {
            "missing column": good.drop(columns=[cfg.TARGET]),
            "missing value": good.assign(**{cfg.DESCRIPTION: None}),
            "blank value": good.assign(**{cfg.SUBJECT: "  "}),
            "unknown label": good.assign(**{cfg.TARGET: "Other"}),
        }
        for name, value in bad.items():
            with self.subTest(name), self.assertRaises(prepare.PreparationError):
                prepare.prepare_frame(value)

    def test_validate_rejects_lost_label_and_conflict(self):
        good = frame(one_per_label())
        with self.assertRaises(prepare.PreparationError):
            prepare.validate(good.iloc[1:])
        clash = good.iloc[[0]].assign(**{cfg.TARGET: cfg.LABELS[1]})
        with self.assertRaises(prepare.PreparationError):
            prepare.validate(pd.concat([good, clash]))

    def test_output_uses_lf_only(self):
        self.assertNotIn(b"\r", prepare.to_csv_bytes(frame(one_per_label())))


@unittest.skipUnless(
    cfg.RAW_PATH.exists() and cfg.PREPARED_PATH.exists(), "local dataset not available"
)
class LocalDataTests(unittest.TestCase):
    def test_rebuild_matches_prepared_table_and_manifest(self):
        _, _, counts, _, data = prepare.build()
        self.assertEqual(data, cfg.PREPARED_PATH.read_bytes())
        self.assertEqual(len(prepare.load_prepared()), counts["prepared_rows"])


if __name__ == "__main__":
    unittest.main()
