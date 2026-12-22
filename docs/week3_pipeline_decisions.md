# TicketIQ: Week 3 Pipeline Decisions, Stage Contracts and Traceability

**Version:** 2.0 (23 December 2026)  
**Status:** Current for dataset S02. Version 1.2, for the replaced dataset, remains in Git history at commit `f8eeec2`

## 1. Purpose and requirement traceability

This document records why the TicketIQ data pipeline works as it does. The pipeline prepares ticket text and category labels. It does not train a model.

| ID | Requirement | Pipeline contribution |
|---|---|---|
| O1, O2 | Train a baseline and an advanced model on the same task | One prepared table for both |
| O3 | Compare the models fairly | One set of labels and one source hash |
| FR1 | Accept ticket text as input | Selects `Document` |
| FR2 | Preprocess text and build features | Cleans the text. TF-IDF is fitted later, on training data only |
| RAI1 | Exclude unnecessary personal identifiers | Redacts email and phone patterns |
| RAI2 | Use only information available at submission | Uses ticket text only; reply content inside the text cannot be ruled out |
| RAI4 | Check duplicates before splitting | Removes exact duplicates and conflicts; near-duplicates are grouped at the split |
| NFR3 | Repeatable results | Fixed source hash, two manifests and a `--check` command |

## 2. Selected data source

The source is S02, the IT Service Ticket Classification Dataset by Adison Goh on Kaggle, Version 1. The file `all_tickets_processed_improved_v3.csv` has 47,837 records and two columns, `Document` and `Topic_group`. The full record is in [`week3_data_inventory.md`](week3_data_inventory.md).

The eight categories are Access, Administrative rights, HR Support, Hardware, Internal Project, Miscellaneous, Purchase and Storage.

## 3. Preparation comparison

| Evidence | Approach A | Approach B (selected) |
|---|---:|---:|
| Source records | 47,837 | 47,837 |
| Conflicting records excluded | Not applied | 0 |
| Exact duplicates removed | Not applied | 0 |
| Emails and phone numbers redacted | 0 | 0 |
| Prepared records | 47,837 | 47,837 |

Approach B was selected because it enforces the integrity rules in RAI4. On this source the rules find nothing to remove, so the choice does not change the data. It does not prove that the labels are correct.

## 4. Selected configuration

| Setting | Value |
|---|---|
| Source file | `all_tickets_processed_improved_v3.csv` |
| Columns kept | `Document`, `Topic_group` |
| Text cleaning | Trim outer whitespace |
| Email handling | Redact email patterns |
| Phone handling | Redact phone-like patterns of 8 to 15 digits |
| Conflicts | Exclude the whole group |
| Duplicates | Remove exact duplicates |
| Expected output | 47,837 rows, 2 columns, 8 labels |

## 5. Accepted limitations

1. The tickets' origin and the labelling method are not documented.
2. The text was preprocessed by someone else before publication, and the steps are not documented.
3. A few personal names remain, because pattern checks do not find names.
4. The categories are uneven, so macro-F1 and per-class results must be reported.
5. Similar tickets with different labels remain in 168 near-duplicate groups.
6. This is an academic pipeline, not a production service.

## 6. ETL or ELT

**ETL is selected.** The pipeline reads the CSV, cleans and checks it in memory, and only then saves the result. This order means that an invalid table is never stored.

## 7. Batch or streaming

**Batch is selected.** The source is one static file, and V1 has no live ticket feed. A batch run can also be repeated and compared by hash.

## 8. Output storage and provenance

One command, `python -m ticketiq.prepare`, writes three files:

| File | Content | In Git |
|---|---|---|
| `data/processed/prepared_table.csv` | Prepared table, 14,520,734 bytes | No |
| `data/week3_manifest.json` | Lineage: hashes, steps, counts and validation | Yes |
| `data/pipeline_v1/tabular/pipeline_manifest.json` | Execution record | Yes |

- Source SHA-256: `044fdace33fa564e1e60453f2941dafc95539c99878b0d32746950394b9dd4d4`
- Prepared SHA-256: `c027d4fbee2b486897c4b8f042dfb1d5a5a9a7b327147828469964136958d232`

The licence is CC0: Public Domain, as declared by the uploader on Kaggle. It was checked on 23 December 2026.

## 9. Stage contracts and failure responses

| Stage | Contract | Failure response |
|---|---|---|
| Ingest | The source exists and its SHA-256 matches | Stop. Download the correct version again |
| Inspect | Both columns exist, with no missing or blank values | Stop. Check the source before going on |
| Prepare | Text is trimmed and redacted; conflicts and duplicates are excluded | Stop if the transformation fails |
| Validate | Schema, eight labels, duplicates, conflicts and email checks pass | Stop. Do not save the table |
| Record lineage | Both manifests hold the same source and output hashes | Stop and rerun the pipeline |

## 10. Completion evidence

On 23 December 2026 the source hash matched, the pipeline produced 47,837 rows, and `--check` rebuilt a byte-identical table. The run is shown in [`week3_pipeline.ipynb`](../notebooks/week3_pipeline.ipynb). This shows repeatability, not label quality.

## 11. Pipeline diagram

![TicketIQ data pipeline](week3_pipeline_diagram.png)

The project owner redrew this diagram for S02 on 23 December 2026. Its file name and counts match `data/week3_manifest.json`: 47,837 source rows, 0 conflicting records, 0 exact duplicates and 47,837 prepared rows. The bottom row shows the modelling stage, which first ran in Topic 5.
