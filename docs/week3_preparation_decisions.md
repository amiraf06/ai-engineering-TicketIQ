# Week 3: Data Preparation Decisions

**Version:** 2.0 (23 December 2026), for dataset S02. The decisions for the replaced dataset remain in Git history at commit `f8eeec2`.

## Selected pathway

Pathway B (CSV or Excel) is selected. The raw source is `data/raw/all_tickets_processed_improved_v3.csv` and is never changed. The code is [`src/ticketiq/prepare.py`](../src/ticketiq/prepare.py), the output is `data/processed/prepared_table.csv`, and the lineage record is `data/week3_manifest.json`.

## Selected fields

- **Input:** `Document`, called "ticket text" in this project.
- **Target:** `Topic_group`, with eight categories.
- The source has only these two columns. It has no separate subject, so none was created.

## Alternatives compared

| Area | Approach A | Approach B (selected) |
|---|---|---|
| Whitespace | Trim outer whitespace | Same |
| Email patterns | Redact | Same |
| Phone-like patterns (8 to 15 digits) | Redact | Same |
| Texts with more than one label | Keep and flag | Exclude the whole group |
| Exact duplicates | Keep | Remove |
| Rows after preparation | 47,837 | 47,837 |

Both approaches give the same table on this source, because it has no exact duplicates and no conflicting texts. Approach B is kept because its rules protect the split if the source file ever changes.

## Validation and lineage

The pipeline checks the source hash, schema, missing values, all eight labels, duplicates, conflicts and email patterns. It stops if any check fails. `python -m ticketiq.prepare --check` rebuilds the table and compares it with the saved file and both manifests.

## Near-duplicates

Near-duplicates are kept in the table and handled at the split. Texts with a TF-IDF cosine similarity of 0.9 or more form one group, and a group never crosses the split. There are 1,635 such groups with more than one row, covering 7,200 rows. The result is 38,647 training rows and 9,190 test rows.

## Privacy and storage

Redaction found no email address or phone number to remove. Pattern checks cannot find personal names, and a few names remain. The names are not removed, because no reliable list or tool was tested. For this reason both CSV files stay local and no ticket text is published.

## Limitations

1. The origin of the tickets and the labelling method are not documented (N.V.).
2. The labels are supplied by the uploader and are not independently verified.
3. The source text is already preprocessed, so it differs from what a user would type.
4. Some texts look like email reply threads and may hold content written after the first submission.
5. In 168 near-duplicate groups (961 rows), similar tickets have different labels. They are kept because the texts are not identical.
