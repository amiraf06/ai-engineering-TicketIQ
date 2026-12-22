# TicketIQ: Dataset Validity Report

> **Note, 23 December 2026:** this report is the reason the dataset was changed. TicketIQ now uses S02, the IT Service Ticket Classification Dataset; see the [data inventory](week3_data_inventory.md). The report below describes the old dataset, S01, and is unchanged. Its decision to keep that dataset no longer applies.

**Date:** 23 December 2026  
**Dataset:** S01, Customer Support Ticket Dataset (Kaggle, `suraj520`, Version 1)  
**Status:** Final for the Week 2–4 data audit. The dataset is retained with documented limitations  
**Question:** Do the `Ticket Type` labels reflect what the tickets say?

## Answer

No evidence was found that they do in any useful way. The labels show no detectable association with the ticket subject, and tickets with identical descriptions share a label only slightly more often than chance. This is a data-quality finding. It does not report model performance, which belongs to the modelling stage.

## Why there were two row counts

| Rows | Source | Status |
|---:|---|---|
| 8,469 | Every source record. The earlier `week3_data_preparation.py` kept duplicates and conflicting labels and wrote `ticketiq_dataset.csv`. | Superseded and removed |
| 8,240 | Approach B, the selected method: 205 records in 85 conflicting groups excluded, then 24 exact duplicates removed. | The only prepared table |

The Colab notebook produced the 8,240-row table, but the 8,469-row file was the one committed. Both used the same manifest filename.

## Evidence

- **No association between subject and label was detected.** Chi-squared = 41.0, 60 degrees of freedom, p = 0.97 on the 8,240 prepared rows. The raw file gives 39.6 and p = 0.98.
- **The wording contradicts the labels.** Of 576 source tickets with the subject "Refund request", 119 are labelled `Refund request` and 126 `Cancellation request`.
- **Every subject has every label.** All 16 subjects occur with all five labels.
- **Identical descriptions rarely agree.** In the raw file, 457 tickets share their description with at least one other ticket. Pairs with the same description have the same label 21.5% of the time, against 20.0% expected by chance. A permutation test puts this small excess at the edge of significance (one-sided p of about 0.03). Even if real, it is far too small to make the label predictable. This was a one-off check that is not in the committed code.

These checks do not rule out a weak relationship in the wording of the descriptions. That can only be tested when the models are evaluated.

## Likely cause

This is an inference, not a confirmed fact. All 8,469 descriptions contain an unfilled template placeholder such as `{product_purchased}`, and the labels do not follow the subjects. This is consistent with generated records whose labels were assigned without reference to the text. The Kaggle description does not say how the records or labels were made. All customer emails use reserved `example.*` domains, but Kaggle says this was intentional for privacy, so it is not reliable evidence of generated data.

Cleaning cannot restore information that the labels do not contain. Relabelling the tickets by hand or by rule would create a different dataset and would need its own annotation protocol.

## Decision

**Owner:** Amir Asyraaf. **Date:** 23 December 2026. **Status:** closed.

The project keeps this dataset, the 8,240-row prepared table and its cleaning pipeline. Changing the source was considered and declined, so the project scope stays as planned.

## What this finding does and does not show

| Supported by the evidence | Not supported |
|---|---|
| Labels are not associated with ticket subjects | The labels are proven to be random |
| Checking label validity before modelling matters | The dataset is proven to be synthetic |
| Any model result on this data needs careful interpretation | Anything about performance on a real IT help desk |

## Effect on later work

The dataset may be used for the planned model experiment. Every model must be compared with a majority-class baseline, and this finding must be reported beside the results. Conclusions about real use would need genuine tickets with documented, independently checked labels.
