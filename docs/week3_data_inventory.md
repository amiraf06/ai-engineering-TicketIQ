# Week 3: Data Inventory

**Version:** 2.0 (23 December 2026). This version describes the current dataset, S02. The inventory of the replaced dataset, S01, remains in Git history at commit `f8eeec2`.

## Source

- Dataset: IT Service Ticket Classification Dataset
- URL: https://www.kaggle.com/datasets/adisongoh/it-service-ticket-classification-dataset
- File: `all_tickets_processed_improved_v3.csv`, 14,568,920 bytes
- SHA-256: `044fdace33fa564e1e60453f2941dafc95539c99878b0d32746950394b9dd4d4`
- Observed size: 47,837 records and 2 columns
- Owner: Adison Goh (`adisongoh`) on Kaggle
- Version: Version 1, last updated 18 February 2024
- Licence: CC0: Public Domain, as declared by the uploader on Kaggle; checked 23 December 2026

The dataset is described as IT service tickets, which fits the project better than the old general customer-support data. The uploader does not document which organisation the tickets came from, how they were collected or who labelled them. These points are N.V. (not verified).

## Requirement-to-data mapping (A1)

| Requirement | Data needed | Field or evidence | Constraint |
|---|---|---|---|
| FR1 | Ticket text | `Document` | One text column. The source has no subject, and none was invented |
| FR2 | Text for TF-IDF | `Document` | Fit the vectorizer on training data only |
| FR3, FR4 | Shared target | `Topic_group` | Eight supplied categories, not independently verified |
| RAI1 | No personal identifiers | No name or email column; email and phone patterns redacted | A few personal names remain in the text |
| RAI2 | Information from submission time | `Document` | Some texts look like reply threads, so later content may be present |
| RAI4 | Duplicate and conflict checks | `Document`, `Topic_group` | 0 exact duplicates and 0 conflicts; near-duplicates are grouped before the split |
| NFR3 | Repeatable preparation | Paths, hashes, manifests | Preparation stops if a hash differs |

## Inventory and inspection evidence (A3)

| Source ID | File | Purpose | Rights | Evidence |
|---|---|---|---|---|
| S02 | `all_tickets_processed_improved_v3.csv` | Support-ticket classification | CC0 as declared by the uploader | [`week3_pipeline.ipynb`](../notebooks/week3_pipeline.ipynb): schema, missing values, duplicates, labels and text checks |
| S02-SUBSET-01 | First five records | Representative subset | Same as S02 | Notebook table with labels and text lengths only |
| S02-SUBSET-02 | One record per category | Label-stratified subset | Same as S02 | Notebook table with labels and text lengths only |

## Findings

- Neither column has missing or blank values.
- There are no exact duplicate rows, no repeated texts and no text with more than one label.
- The categories are uneven, from 13,617 tickets (28.5%) to 1,760 (3.7%):

| Category | Tickets | Share |
|---|---:|---:|
| Hardware | 13,617 | 28.5% |
| HR Support | 10,915 | 22.8% |
| Access | 7,125 | 14.9% |
| Miscellaneous | 7,060 | 14.8% |
| Storage | 2,777 | 5.8% |
| Purchase | 2,464 | 5.2% |
| Internal Project | 2,119 | 4.4% |
| Administrative rights | 1,760 | 3.7% |

- The median ticket has 26 words. The shortest has 2 and the longest has 981.
- The text was already preprocessed before publication. It has no capital letters and no digits, and many common words are missing. How this was done is not documented.
- No email address, phone number or URL was found. A few personal names remain.

## Storage and privacy

The raw file is kept only in `data/raw/`, and the prepared table only in `data/processed/prepared_table.csv`. Neither is tracked in Git, because names remain in the text. Published notebooks show labels and text lengths, never ticket text. The tracked manifest is `data/week3_manifest.json`.

## Why the dataset changed

The project first used S01, the Customer Support Ticket Dataset. Its labels showed no detectable association with the ticket text, and no model beat the majority-class baseline. The evidence is in [`dataset_validity_report.md`](dataset_validity_report.md). The owner replaced it with S02 on 23 December 2026.
