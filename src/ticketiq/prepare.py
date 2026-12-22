"""The single TicketIQ data-preparation pipeline.

Implements "Approach B" from docs/week3_preparation_decisions.md: trim, redact,
exclude inputs that carry conflicting labels, then remove exact duplicates.

    python -m ticketiq.prepare           build the prepared table and manifests
    python -m ticketiq.prepare --check   rebuild in memory and compare hashes
"""

import argparse
import hashlib
import json
import re
from datetime import datetime, timezone

import pandas as pd

from . import config as cfg

EMAIL_RE = re.compile(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", re.IGNORECASE)
PHONE_RE = re.compile(r"(?<!\w)(?:\+?\d[\d\s().-]{6,}\d)(?!\w)")


class PreparationError(ValueError):
    """The source or the prepared table breaks a pipeline contract."""


def sha256_bytes(data):
    return hashlib.sha256(data).hexdigest()


def normalize(value):
    """Case- and whitespace-insensitive form, used only for comparisons."""
    return re.sub(r"\s+", " ", str(value).strip().casefold())


def _redact_phone(match):
    digits = re.sub(r"\D", "", match.group())
    return "[REDACTED_PHONE]" if 8 <= len(digits) <= 15 else match.group()


def clean_text(value):
    """Trim and redact one text. Also applied to live prediction input."""
    text = EMAIL_RE.sub("[REDACTED_EMAIL]", str(value).strip())
    return PHONE_RE.sub(_redact_phone, text)


def prepare_frame(raw):
    """Return (prepared table, counts) without touching ``raw``."""
    missing = [c for c in cfg.COLUMNS if c not in raw.columns]
    if missing:
        raise PreparationError(f"Required columns missing: {missing}")

    frame = raw[cfg.COLUMNS].copy()
    if frame.isna().any().any():
        raise PreparationError("Missing values in required columns.")
    originals = frame.astype(str)
    if originals.apply(lambda s: s.str.strip().eq("")).any().any():
        raise PreparationError("Blank values in required columns.")

    frame[cfg.TARGET] = originals[cfg.TARGET].str.strip()
    for column in (cfg.SUBJECT, cfg.DESCRIPTION):
        frame[column] = originals[column].map(clean_text)

    unexpected = sorted(set(frame[cfg.TARGET]) - set(cfg.LABELS))
    if unexpected:
        raise PreparationError(f"Unexpected labels: {unexpected}")

    keys = [frame[c].map(normalize).rename(c) for c in (cfg.SUBJECT, cfg.DESCRIPTION)]
    conflicting = frame.groupby(keys)[cfg.TARGET].transform("nunique") > 1
    kept = frame[~conflicting]
    prepared = kept.drop_duplicates().reset_index(drop=True)

    text = frame[cfg.SUBJECT] + "\n" + frame[cfg.DESCRIPTION]
    counts = {
        "source_rows": len(frame),
        "conflicting_groups_excluded": int(
            pd.concat(keys, axis=1)[conflicting].drop_duplicates().shape[0]
        ),
        "conflicting_records_excluded": int(conflicting.sum()),
        "exact_duplicate_rows_removed": len(kept) - len(prepared),
        "prepared_rows": len(prepared),
        "emails_redacted_in_source": int(text.str.count(r"\[REDACTED_EMAIL\]").sum()),
        "phones_redacted_in_source": int(text.str.count(r"\[REDACTED_PHONE\]").sum()),
    }
    return prepared, counts


def validate(prepared):
    """Raise unless every output contract holds; return the check results."""
    keys = [prepared[c].map(normalize) for c in (cfg.SUBJECT, cfg.DESCRIPTION)]
    text = prepared[cfg.SUBJECT] + "\n" + prepared[cfg.DESCRIPTION]
    checks = {
        "non_empty": len(prepared) > 0,
        "schema": prepared.columns.tolist() == cfg.COLUMNS,
        "no_missing": not prepared.isna().any().any(),
        "all_expected_labels": set(prepared[cfg.TARGET]) == set(cfg.LABELS),
        "no_exact_duplicates": not prepared.duplicated().any(),
        "no_conflicting_inputs": bool(
            (prepared.groupby(keys)[cfg.TARGET].nunique() <= 1).all()
        ),
        "no_detected_emails": not text.str.contains(EMAIL_RE).any(),
    }
    checks = {name: bool(ok) for name, ok in checks.items()}
    failed = [name for name, ok in checks.items() if not ok]
    if failed:
        raise PreparationError(f"Output validation failed: {failed}")
    return checks


def to_csv_bytes(frame):
    """Serialise identically on every platform (UTF-8, LF line endings)."""
    return frame.to_csv(index=False, lineterminator="\n").encode("utf-8")


def read_source(path=None):
    path = path or cfg.RAW_PATH
    if not path.exists():
        raise FileNotFoundError(
            f"Source not found: {path}\nDownload it from {cfg.SOURCE_URL}"
        )
    digest = sha256_bytes(path.read_bytes())
    if digest != cfg.SOURCE_SHA256:
        raise PreparationError(
            f"Source SHA-256 is {digest}, expected {cfg.SOURCE_SHA256}. "
            "The file is a different version, or Git/an editor changed its line "
            "endings. Download it again rather than editing it."
        )
    return pd.read_csv(path, encoding="utf-8")


def build():
    """Run the pipeline in memory and return everything needed to publish it."""
    raw = read_source()
    prepared, counts = prepare_frame(raw)
    checks = validate(prepared)
    data = to_csv_bytes(prepared)
    return raw, prepared, counts, checks, data


def make_manifests(raw, prepared, counts, checks, data):
    generated = datetime.now(timezone.utc).isoformat(timespec="seconds")
    source_path = cfg.RAW_PATH.relative_to(cfg.ROOT).as_posix()
    output_path = cfg.PREPARED_PATH.relative_to(cfg.ROOT).as_posix()
    output = {
        "path": output_path,
        "sha256": sha256_bytes(data),
        "bytes": len(data),
        "rows": len(prepared),
        "columns": cfg.COLUMNS,
        "label_counts": {
            k: int(v)
            for k, v in prepared[cfg.TARGET].value_counts().sort_index().items()
        },
    }
    source = {
        "path": source_path,
        "sha256": cfg.SOURCE_SHA256,
        "url": cfg.SOURCE_URL,
        "owner": "suraj520",
        "version": "Version 1",
        "licence": "CC0: Public Domain, as displayed on Kaggle",
    }
    lineage = {
        "pipeline_version": "week3-v2",
        "generated_at_utc": generated,
        "project": "TicketIQ",
        "generator": "python -m ticketiq.prepare",
        "storage": "Neither the raw source CSV nor the prepared CSV is tracked in Git. Both are kept locally.",
        "source": source,
        "output": output,
        "processing": [
            "Select subject, description and Ticket Type.",
            "Trim outer whitespace.",
            "Redact detected emails; redact phone-like patterns of 8-15 digits.",
            "Exclude normalised inputs that carry more than one label.",
            "Remove exact duplicate rows.",
        ],
        "counts": counts,
        "validation": checks,
        "limitations": [
            "General customer-support data, not verified ITSM incidents.",
            "Labels show no detectable association with the ticket subject; see "
            "docs/dataset_validity_report.md.",
            "Pattern-based redaction does not guarantee anonymisation.",
        ],
    }
    execution = {
        "pipeline_version": lineage["pipeline_version"],
        "generated_at_utc": generated,
        "data_type": "tabular",
        "sources": [{"path": source_path, "sha256": cfg.SOURCE_SHA256}],
        "outputs": [{"path": output_path, "sha256": output["sha256"]}],
        "source_output_mapping": [{"source": source_path, "output": output_path}],
        "inspection": {
            "rows": len(raw),
            "columns": raw.columns.tolist(),
            "missing": {k: int(v) for k, v in raw.isna().sum().items()},
            "exact_duplicates": int(raw.duplicated().sum()),
        },
        "validation": checks,
        "lineage_manifest": cfg.MANIFEST_PATH.relative_to(cfg.ROOT).as_posix(),
    }
    return lineage, execution


def write_json(path, payload):
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(payload, indent=2, ensure_ascii=False) + "\n"
    path.write_bytes(text.encode("utf-8"))


def load_prepared():
    """Read the prepared table, refusing one that does not match its manifest."""
    if not cfg.PREPARED_PATH.exists():
        raise FileNotFoundError(
            f"{cfg.PREPARED_PATH} not found. Run: python -m ticketiq.prepare"
        )
    expected = json.loads(cfg.MANIFEST_PATH.read_text(encoding="utf-8"))
    data = cfg.PREPARED_PATH.read_bytes()
    if sha256_bytes(data) != expected["output"]["sha256"]:
        raise PreparationError("Prepared table does not match data/week3_manifest.json.")
    return pd.read_csv(cfg.PREPARED_PATH, encoding="utf-8")


def main(argv=None):
    parser = argparse.ArgumentParser(description="Prepare the TicketIQ dataset.")
    parser.add_argument("--check", action="store_true", help="verify, write nothing")
    args = parser.parse_args(argv)

    raw, prepared, counts, checks, data = build()
    if args.check:
        load_prepared()
        if data != cfg.PREPARED_PATH.read_bytes():
            raise PreparationError("Rebuilt output differs from the prepared table.")
        print("PASS: source, prepared table and manifest agree.")
    else:
        lineage, execution = make_manifests(raw, prepared, counts, checks, data)
        cfg.PREPARED_PATH.parent.mkdir(parents=True, exist_ok=True)
        cfg.PREPARED_PATH.write_bytes(data)
        write_json(cfg.MANIFEST_PATH, lineage)
        write_json(cfg.PIPELINE_MANIFEST_PATH, execution)
        print("Prepared table and manifests written.")
    print(json.dumps(counts, indent=2))
    print("Output SHA-256:", sha256_bytes(data))


if __name__ == "__main__":
    main()
