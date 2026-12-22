# Week 3 — Data Inventory

## Source
- Dataset: Customer Support Ticket Dataset
- URL: https://www.kaggle.com/datasets/suraj520/customer-support-ticket-dataset
- File: `customer_support_tickets.csv`
- Format: structured CSV
- Observed source dimensions: 8,469 records × 17 columns
- Version 1; author `suraj520`; CC0 1.0 Universal as displayed on Kaggle.
- Rights recheck, 23 December 2026: Kaggle's dataset metadata lists "CC0: Public Domain", Version 1, last updated 2 June 2023. This is the uploader's declaration; the origin of the records is not documented there.

The dataset represents general customer support. Its public description does not establish that records are authentic ITSM incidents. It is a proxy, not evidence of real IT help-desk applicability.

## Requirement-to-data mapping (A1)

| Requirement | Data needed | Fields / evidence | Constraint |
|---|---|---|---|
| FR1 | Initial ticket text | `Ticket Subject`, `Ticket Description` | General support, not verified ITSM. |
| FR2 | Text for TF-IDF | Same text fields | Template-heavy content; fit vectorizer on training data only. |
| FR3/FR4 | Shared target | `Ticket Type` | Five supplied labels; not independently verified. |
| RAI1 | Exclude identifiers | Exclude name/email columns; redact detected emails and phone-like values | Residual PII possible. |
| RAI2 | Initial-submission information | Subject/description only; exclude resolution/status/response/outcome fields | No post-submission inputs. |
| RAI4 | Duplicate/conflict checks | Subject, description, target | Initial audit: 42 duplicate rows in selected projection; 85 conflicting combined input groups involving 205 records. |
| NFR3 | Repeatable preparation | Explicit path, hashes, manifest | Model seed/configuration recorded later. |

## Inventory and A3 evidence

| Source ID | Filename / URL | Type and purpose | Version/date/owner | Access/rights | Inspection evidence |
|---|---|---|---|---|---|
| S01 | `customer_support_tickets.csv` — Kaggle URL above | CSV for candidate support-ticket classification | Version 1; `suraj520`; metadata showed 3.95 MB and ~3 years since update at inspection | Public Kaggle; CC0 1.0 displayed; rechecked 23 December 2026 | `notebooks/week3_pipeline.ipynb`: schema, dtypes, missingness, duplicates, labels, text and consistency audits |
| S01-SUBSET-01 | First five records | Representative subset | Derived from S01 | Same rights as S01 | Notebook table shows subject, target and text lengths |
| S01-SUBSET-02 | One row per `Ticket Type` | Label-stratified subset | Derived from S01 | Same rights as S01 | Notebook table shows categories and text lengths |

## Selected fields
Inputs: `Ticket Subject`, `Ticket Description`. Target: `Ticket Type`. All other 14 fields are excluded, including direct identifiers, priority and post-submission/outcome fields.

## Initial findings
- 8,469 records; 17 columns.
- No missing values in selected subject, description and target fields.
- 0 full-row duplicates; 0 duplicate Ticket IDs.
- 42 duplicate rows in the selected three-column projection.
- 16 unique subjects; all occur with all five labels.
- All 8,469 descriptions contain a brace-delimited placeholder pattern.
- 49 normalised description groups have multiple labels (446 records). After preparation, 49 groups (217 rows) still do; see [`week3_preparation_decisions.md`](week3_preparation_decisions.md).
- 85 normalised subject-description groups have multiple labels (205 records).
- Initial pattern scan: 80 email patterns in descriptions; 102 phone-like patterns flagged. Pattern counts are not counts of confirmed individuals or phone numbers.

## Storage and privacy
Raw source: `data/raw/customer_support_tickets.csv`, kept locally and not tracked in Git since 23 December 2026. It was also removed from the public branch history on that date. Existing clones, and commits cached by GitHub, may still hold the old data. Prepared output: `data/processed/prepared_table.csv`. Manifest: `data/week3_manifest.json`. The prepared table is generated locally and is not in Git. Prepared data is not guaranteed fully anonymised.

Version 1 of this inventory marked the two subsets "keep private". A later decision to keep the raw file public was reversed on 23 December 2026. The notebook shows only their subjects, labels and text lengths, not full descriptions.

## Suitability limitation
The source is general customer support, not verified ITSM incident data. Only one of five categories is `Technical issue`, and the labels show no detectable association with the ticket subject.

**Decision, 23 December 2026:** the dataset is retained as an accepted limitation. Results must not be presented as evidence of IT help-desk performance. See [`dataset_validity_report.md`](dataset_validity_report.md).
