# Week 3 — Data Preparation Decisions

## Selected pathway
Pathway B (CSV/Excel) is selected. Raw source: `data/raw/customer_support_tickets.csv`. Prepared output: `data/processed/prepared_table.csv`. Manifest: `data/week3_manifest.json`. Pipeline: `src/ticketiq/prepare.py`. The original comparison was run in `notebooks/week3_pipeline.ipynb` in Google Colab. Raw source remains unchanged.

## Selected fields
- Inputs: `Ticket Subject`, `Ticket Description`
- Target: `Ticket Type`
- Exclude all other source fields, including direct identifiers, priority and post-submission/outcome fields.

## Alternatives compared
| Area | Approach A | Approach B (selected; all five labels remain) |
|---|---|---|
| Whitespace | Trim outer whitespace | Same |
| Email patterns | Redact detected emails | Same |
| Conflicting normalised input groups | Retain and flag | Exclude complete groups with multiple labels |
| Exact duplicate modelling rows | Retain | Remove after conflict exclusion |
| Phone-like patterns (8 to 15 digits) | Redact | Redact |
| Brace placeholders | Preserve | Preserve |

Approach B prevents identical normalised inputs carrying contradictory labels and reduces duplicate leakage. Exclusion does not prove which source label is correct. The notebook compares actual row counts, duplicate counts, missingness and class counts; it stops if any of the five expected labels disappear.

## Validation and lineage
Reload the prepared CSV and verify schema, row count, missingness, all five labels, exact duplicates, conflicting normalised inputs, non-empty output and file size. The B4 manifest records source/output paths and SHA-256 hashes, processing method, source metadata, comparison counts and limitations. Reopen the manifest and recompute both hashes. The original notebook ran these checks. In the maintained pipeline, `python -m ticketiq.prepare --check` rebuilds the table and compares it with the saved file and its recorded hash, which also confirms the row count.

## Privacy and storage
Exclude `Customer Name` and `Customer Email`; redact detected emails and phone-like patterns of 8 to 15 digits. Some of these may be order or serial numbers, which is an accepted loss. Pattern checks cannot guarantee anonymisation. Neither the raw CSV nor the prepared CSV is tracked in Git (raw CSV decision changed on 23 December 2026). The raw CSV was also removed from the public branch history on that date. Existing clones, and commits cached by GitHub, may still hold the old data. Colab `/content` is temporary; persist outputs in an access-controlled location.

## Limitations and required decision
1. General customer support, not verified ITSM incident data.
2. `Ticket Type` is uploader-supplied, not independently verified ground truth.
3. Excluded conflict groups remain in unchanged raw source.
4. Personal information that the two patterns miss may remain.
5. All descriptions contain a brace-delimited placeholder pattern. They are kept; the Week 4 addendum gives the reason.
6. `Ticket Type` shows no detectable association with the ticket subject. See [`dataset_validity_report.md`](dataset_validity_report.md).
7. **Some conflicts remain at description level.** After preparation, 49 identical descriptions (217 rows) still carry more than one label, because their subjects differ. The rule compares subject and description together, so "no conflicting inputs" applies only to that combination. The rows are kept because the subject is part of the model input. The later split must keep identical descriptions on one side, so that they cannot cause train/test leakage.

**Dataset suitability decision (closed 23 December 2026):** the source is retained as an accepted limitation. The project makes no claim about real IT help-desk performance.

**Revision, 23 December 2026:** the original notebook also redacted phone-like patterns, but this document said they were only flagged. The text now matches the pipeline.
