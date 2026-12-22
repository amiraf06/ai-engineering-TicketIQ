"""Inspect the raw dataset without printing any ticket text.

    python notebooks/week3_dataset_inspection.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from ticketiq import config as cfg  # noqa: E402
from ticketiq.prepare import EMAIL_RE, PHONE_RE, normalize, read_source  # noqa: E402


def main():
    df = read_source()  # stops if the file is missing or its SHA-256 differs
    text, label = df[cfg.TEXT].astype(str), df[cfg.TARGET]
    key = text.map(normalize)
    words = text.str.split().str.len()

    print("===== OVERVIEW =====")
    print("Rows and columns:", df.shape, "|", df.columns.tolist())
    print("Missing values:", df.isna().sum().to_dict())
    print("Blank texts:", int(text.str.strip().eq("").sum()))

    print("\n===== DUPLICATES AND CONFLICTS =====")
    print("Exact duplicate rows:", int(df.duplicated().sum()))
    print("Repeated normalised texts:", int(key.duplicated().sum()))
    print("Texts with more than one label:", int((label.groupby(key).nunique() > 1).sum()))

    print("\n===== CATEGORIES =====")
    counts = label.value_counts()
    for name, count in counts.items():
        print(f"{name:24}{count:7}{count / len(df):8.1%}")

    print("\n===== TEXT QUALITY =====")
    print("Words: min", words.min(), "| median", words.median(), "| max", words.max())
    print("Texts with upper case:", int(text.str.contains("[A-Z]").sum()))
    print("Texts with digits:", int(text.str.contains(r"\d").sum()))

    print("\n===== PERSONAL DATA PATTERNS =====")
    print("Emails:", int(text.str.contains(EMAIL_RE).sum()))
    print("Phone-like numbers:", int(text.str.contains(PHONE_RE).sum()))


if __name__ == "__main__":
    main()
