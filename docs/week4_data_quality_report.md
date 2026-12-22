---
title: "TicketIQ: Week 4 Data Quality and Bias Report"
author: "Amir Asyraaf | AI Engineering, UTM"
date: "23 December 2026"
---

# TicketIQ: Week 4 Data Quality and Bias Report

**Version:** 2.0, 23 December 2026  
**Dataset:** S02, IT Service Ticket Classification Dataset (Kaggle, Adison Goh, Version 1)  
**Decision:** **GO WITH CONDITIONS** (Section 8)

This is a new audit of the new dataset. No finding was carried over from the earlier audit, which covered the replaced dataset and remains in Git history at commit `f8eeec2`. The reason for the change is in [`dataset_validity_report.md`](dataset_validity_report.md).

## 1. Scope and method

TicketIQ predicts one of eight categories from the text of a support ticket. The audit therefore asks whether the text and the labels are good enough for that task.

Every check ran on all 47,837 records, not on a sample. The file has two columns: `Document` (ticket text) and `Topic_group` (label). The main requirements tested are RAI1 (privacy), RAI2 (no later information), RAI3 (class imbalance) and RAI4 (duplicates before splitting). No ticket text is quoted in this report.

**Order of work.** The data checks gave a GO decision before the Topic 5 evaluation started. This written report was completed after that run. The gate did not use the results of the ten Topic 5 tickets or of candidate C.

## 2. Five-dimension quality scorecard

| Dimension | Finding | Evidence | Impact | Decision |
|---|---|---|---|---|
| Completeness | No missing or blank value in either column | Full count in [`week3_pipeline.ipynb`](../notebooks/week3_pipeline.ipynb) | FR1 to FR4 can use every record | **Pass** |
| Consistency | All eight labels are spelled one way. No text has two labels. The rebuilt table matches both manifests | `python -m ticketiq.prepare --check` | NFR3 is met in this environment | **Pass** |
| Accuracy | The labels follow the text: LinearSVC reaches 84.8% in cross-validation, against 23.6% with shuffled labels. Who assigned the labels is unknown | [`model_comparison.json`](../evaluation/model_comparison.json) | The task can be learned. The labels are not proven correct | **Pass with a limitation** |
| Timeliness | The file was last updated on 18 February 2024. The dates of the tickets are unknown | Kaggle metadata | Products and wording may have changed | **Warning** |
| Uniqueness | No exact duplicate. 1,635 near-duplicate groups cover 7,200 records (15.1%) | TF-IDF cosine similarity of 0.9 or more | A random split would leak. The project split keeps each group on one side | **Pass with a control** |

## 3. Validation findings

**V1, traceable to RAI4: no duplicate may cross the split. Result: Pass.** There are no exact duplicates. All near-duplicate groups stay on one side, so 0 groups span the 38,647 training and 9,190 test records.

**V2, traceable to RAI1: no unnecessary identifier field may be a model input. Result: Pass, with a residual risk.** The file has no name, email or phone column, and pattern checks found 0 email addresses and 0 phone numbers. Names can still appear inside the text. A search for 39 common first names and surnames matched at most 97 records. Other names were not searched for, so the true number is unknown.

**V3, traceable to RAI2: no later information may be used as input. Result: Pass at field level, with a residual risk.** The file has no resolution, status or closing field. However, 15,995 records (33.4%) contain "re" or "sent" with a weekday, which often mark an email reply. Some texts may therefore include content written after the first message.

The effect on the results appears small. LinearSVC scores 85.4% on test records with these markers and 84.4% on those without. When marked records are also removed from training, accuracy on the unmarked test records is 84.5%. This check cannot find replies that lack the markers.

## 4. Coverage and anomalies

**The categories are uneven.** The largest class has 7.7 times as many tickets as the smallest.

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

**Near-duplicates mostly agree on the label.** Two tickets in the same near-duplicate group share a label 97.8% of the time, against 18.6% expected by chance. Even so, 168 groups (961 records) contain more than one label, which shows some inconsistent labelling. Large groups dominate the 97.8% figure; the average agreement per group is 91.9%.

**Purchase tickets repeat most.** Near-duplicates make up 46.0% of Purchase records, compared with 9.9% of Hardware records. Purchase therefore has less variety than its count suggests.

**The text is not natural text.** It has no capital letters and no digits, and many common words are missing. The uploader does not explain these steps. A model trained on it may behave differently on text typed by a user.

**Length varies widely.** The median is 26 words. There are 287 records with five words or fewer, and 413 with more than 300 words.

**Some records are not in English.** A search for common Romanian words flagged 932 records (1.9%) in which at least one word in five matched. This is an estimate, not a language test.

## 5. Bias assessment

**Representation bias is plausible.** The vocabulary, including product names and forms, may come from one organisation. A model could learn that organisation's habits and perform worse elsewhere. The source does not name the organisation, so this risk is inferred, not measured.

**Class imbalance is a measured risk.** In the held-out test, LinearSVC finds 71.7% of Administrative rights tickets but 87.3% of Hardware tickets. Of the 325 Administrative rights tickets, 68 were predicted as Hardware. Users with such requests would more often receive a wrong suggestion.

**Language bias is possible.** Tickets with Romanian text are few, and their accuracy was Not Tested.

The control is to report every class separately, use macro-F1 beside accuracy, and keep a human reviewer for each suggestion.

## 6. Privacy, rights and governance

| Question | Finding |
|---|---|
| Provenance | Kaggle, `adisongoh`, Version 1. SHA-256 `044fdace…b9dd4d4` is checked on every run. The original organisation is **N.V.** |
| Rights | CC0: Public Domain, as declared by the uploader on Kaggle; checked 23 December 2026. Whether the uploader had the right to declare it is **N.V.** |
| Consent | The people who wrote the tickets are not known to have agreed to publication (**N.V.**) |
| Sensitive content | 518 records mention maternity, mostly as "maternity leave", and 57 contain the word "sick". Only 3 of the 518 also contain one of six searched names. No bank detail or home address was found by the pattern checks |
| Storage | Raw file, prepared table and trained models stay local and are ignored by Git. Trained models also store words from the tickets |
| Maintenance | The owner reviews staged files before every commit and repeats this audit if the source changes |

**Residual risk from the earlier dataset.** The old raw file, which had name and email columns, was removed from the public branch history on 23 December 2026. Existing clones, and commits cached by GitHub, may still hold it.

## 7. Mitigations

| Mitigation | Status | Residual risk |
|---|---|---|
| Keep near-duplicates on one side of the split | Done and tested | Similar tickets below the 0.9 threshold can still cross |
| Keep ticket CSVs and trained models out of Git | Done | A local copy can still be shared by mistake |
| Publish no ticket text | Done | None known |
| Report per-class results | Done in Topic 5 | Small classes give less certain figures |
| Have a sample of labels checked independently | **Open**, owner to arrange | Label errors remain unknown until then |
| Test on natural tickets from real use | **Open**, needed before any deployment | Performance in real use is unknown |

## 8. Quality-gate decision

**Decision: GO WITH CONDITIONS.** The data may be used to train, compare and select a model for the V1 academic prototype.

**Reason.** The table is complete, has no exact duplicates or conflicting labels, and can be rebuilt exactly. Its labels carry a clear signal, which the replaced dataset did not. The remaining issues limit the claims but do not block the experiment.

**Conditions:**

1. Ticket text, both CSV files and trained models must not be published.
2. Results must be described as results on this dataset, not as proof of performance in a real help desk.
3. Per-class results must be reported beside accuracy.
4. A model must not be deployed until it has been tested on real, independently labelled tickets and the privacy basis has been confirmed.

**Re-review triggers:** the source file or its hash changes, the licence changes, a sensitive personal record is found, or anyone proposes real use.

## Appendix: how to repeat the checks

| Check | Command or file |
|---|---|
| Source hash, schema, labels, duplicates, patterns | `python notebooks/week3_dataset_inspection.py` |
| Rebuild and compare hashes | `python -m ticketiq.prepare --check` |
| Label signal, split overlap, reply markers | `python -m ticketiq.evaluate`, saved in [`model_comparison.json`](../evaluation/model_comparison.json) |

The near-duplicate agreement, name, maternity, length and Romanian-word counts came from one-off local scripts on 23 December 2026. The scripts are not in the repository, because they hold lists of personal names.
