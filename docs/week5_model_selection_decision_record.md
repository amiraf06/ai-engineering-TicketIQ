# TicketIQ: Model Selection Decision Record (MSDR)

**Version:** 3.0 | **Date:** 23 December 2026 | **Owner:** Amir Asyraaf | **Independent human reviewer:** none

**Decision: SELECTED, candidate B, TF-IDF + LinearSVC, for the V1 academic prototype only.** B passes every mandatory criterion and has the highest macro-F1. It is not approved for a real help desk.

Claims are marked where it matters. *Observed* was measured in this project. *Inferred risk* is reasoned but not measured. *N.V.* means not verified. *Not Tested* means no run was made. Evidence IDs (E1 to E11) are listed in Section 3.

## 1. Decision context and traceability

TicketIQ suggests one category for a support ticket, and a human agent reviews the suggestion. The model must read the ticket text and return one of eight categories.

| Field | Evidence |
|---|---|
| Requirements | FR1 (ticket text), FR3 and FR4 (two classical models), FR6 (one predefined category), NFR1 (quality), NFR4 (latency), NFR5 (no paid API), RAI1 (privacy), RAI2 (no later fields), RAI4 (no duplicate leakage). See [week2_requirements.md](week2_requirements.md) |
| Architecture | ADR 1 and ADR 2 choose TF-IDF with MultinomialNB and LinearSVC. ADR 3 requires shared test conditions. ADR 4 requires local execution. See [week2_architecture_decisions.md](week2_architecture_decisions.md) |
| Topic 3 output | `data/processed/prepared_table.csv`, 47,837 rows, SHA-256 `c027d4fb…6958d232`, kept locally. It matches [week3_manifest.json](../data/week3_manifest.json) |
| Topic 4 gate | **GO WITH CONDITIONS.** See [week4_data_quality_report.md](week4_data_quality_report.md) |
| Permitted scope | Local training, comparison and selection for the V1 prototype. No claim about real help-desk performance |

**The dataset changed since version 2.1.** The old dataset had labels with no detectable link to the ticket text, so no model could be selected. The evidence is in [dataset_validity_report.md](dataset_validity_report.md). The project now uses the IT Service Ticket Classification Dataset by Adison Goh on Kaggle, Version 1. Its licence is CC0: Public Domain, as declared by the uploader on Kaggle, checked on 23 December 2026.

**The gate came before the run, but its report came after.** The data checks gave a GO before the evaluation. The full Topic 4 report was written afterwards. It did not use any result from the ten tickets or from candidate C.

## 2. Build, buy, adopt or adapt

The least complex path that meets the requirements is preferred, so each path was judged separately.

| Path | Judgement |
|---|---|
| Build | **Chosen.** B trains locally in 3.7 seconds with an open-source library and passes every criterion |
| Buy | **Excluded.** A paid API conflicts with NFR5, and sending tickets to a provider adds privacy risk under RAI1 |
| Adopt | **Evaluated, rejected.** Candidate C runs locally without training, but fails three criteria |
| Adapt | **Not needed.** Fine-tuning is outside V1 scope, and B already meets the criteria |

## 3. Candidate evidence

| | A | B | C |
|---|---|---|---|
| Model | TF-IDF + MultinomialNB | TF-IDF + LinearSVC | `MoritzLaurer/deberta-v3-base-zeroshot-v2.0-c` |
| Version | scikit-learn 1.6.1 | scikit-learn 1.6.1 | revision `bddf8c5411c34ac3565e16e04384fd68b2618dda` |
| Developer | scikit-learn developers | scikit-learn developers | Moritz Laurer; base model by Microsoft |
| Task | Supervised text classification | Supervised text classification | Zero-shot text classification |
| Access | Local CPU | Local CPU | Local CPU, after download |
| Licence | BSD 3-Clause | BSD 3-Clause | MIT |
| Source | E1, E3 | E2, E3 | E4 |
| Status | Tested | Tested | Tested |

| ID | Evidence, all checked on 23 December 2026 |
|---|---|
| E1 | [scikit-learn 1.6: MultinomialNB](https://scikit-learn.org/1.6/modules/generated/sklearn.naive_bayes.MultinomialNB.html) |
| E2 | [scikit-learn 1.6: LinearSVC](https://scikit-learn.org/1.6/modules/generated/sklearn.svm.LinearSVC.html) |
| E3 | [scikit-learn 1.6.1 package page, licence](https://pypi.org/project/scikit-learn/1.6.1/) |
| E4 | [Model card, licence and files for candidate C](https://huggingface.co/MoritzLaurer/deberta-v3-base-zeroshot-v2.0-c). The downloaded weights match the published SHA-256 |
| E5 | [week5_protocol.json](../evaluation/week5_protocol.json): definitions, thresholds and settings, frozen before the run |
| E6 | [week5_private_eval.json](../evaluation/week5_private_eval.json): the ten tickets |
| E7 | [week5_evaluation_results.csv](../evaluation/week5_evaluation_results.csv): every output on the ten tickets |
| E8 | [week5_summary.json](../evaluation/week5_summary.json): held-out metrics, latency and environment |
| E9 | [week5_model_selection.ipynb](../notebooks/week5_model_selection.ipynb): the executed runner |
| E10 | [requirements.txt](../requirements.txt), [requirements-week5.txt](../requirements-week5.txt) and [src/ticketiq/](../src/ticketiq/): dependencies and code |
| E11 | [model_comparison.json](../evaluation/model_comparison.json): A and B on the full test set, label signal and reply check |

## 4. Seven-axis comparison

| Axis | A | B | C |
|---|---|---|---|
| Data privacy | Local; no ticket leaves the machine (E9) | Same as A (E9) | Local after download (E9) |
| Lineage and licence | Trained here on S02; BSD (E3, E8) | Same as A | Public card names its training data; MIT (E4) |
| Performance | 7/10 synthetic; 73.0% held-out (E7, E8) | 9/10; 84.0% (E7, E8) | 5/10; 15.0% (E7, E8) |
| Functionality | One label (E1) | One label; no native probabilities (E2) | One label with scores; categories set at run time (E4) |
| Control | Full control of training (E10) | Same as A | Fixed weights; wording of labels can change (E4) |
| Cost | US$0 API; trained in 1.2 s (E8) | US$0 API; trained in 3.7 s (E8) | US$0 API; 369 MB of weights (E4) |
| Effort | Low: core libraries only (E10) | Same as A | Higher: adds PyTorch and Transformers (E10) |

**Total cost of ownership is N.V.** Electricity, hardware and staff time were not measured. The next action is to record them when B is integrated.

## 5. Selection criteria and hard-filter results

Hard constraints must pass. H1 to H3 were checked before the evaluation, and H4 to H6 were measured during it.

| ID | Constraint and source | A | B | C |
|---|---|---|---|---|
| H1 | Runs locally with no paid API (NFR5, ADR 4) | Pass | Pass | Pass |
| H2 | Ticket text in, one predefined category out (FR1, FR6) | Pass | Pass | Pass |
| H3 | No identifier field or later field as input; licence permits use (RAI1, RAI2) | Pass | Pass | Pass |
| H4 | At least 7 of 10 synthetic tickets correct (FR6) | Pass (7) | Pass (9) | **Fail** (5) |
| H5 | p90 latency of at most 1 second on the shared records (NFR4) | Pass | Pass | **Fail** (1.34 s) |
| H6 | Beats the majority class on the shared records, one-sided binomial p < 0.05 (NFR1) | Pass (p < 0.001) | Pass (p < 0.001) | **Fail** (p = 1.00) |
| | **All mandatory criteria** | **Pass** | **Pass** | **Fail** |

**H3 passes at field level, with a residual risk.** The file has no identifier column and no resolution column. A few names remain inside the text, and some texts look like email replies.

**The soft priorities then decide between A and B.** The protocol ranks passing models by macro-F1 on the shared records, then by p90 latency. B scores 0.821 and A scores 0.638, so B is selected.

**The thresholds were not set blind.** The held-out accuracy of A and B was already known from the data checks when the protocol was frozen. H6 was therefore expected to pass for both. All results on the ten tickets, and every result for C on this dataset, were unknown.

## 6. Private mini evaluation

**The ten tickets are synthetic.** Every category has one ticket, and HR Support and Hardware have a second. Six are ordinary, two are ambiguous and two are edge cases. If a ticket fits two categories, the label is the action the user asks for now. **Evidence for any single category is weak**, because it rests on one or two tickets.

**An AI assistant drafted the tickets and labels.** They were **checked against the frozen category definitions by a second AI assistant after the run; not reviewed by a human**. The frozen files still say "not yet reviewed", because they are not edited after the freeze. The specification (version 2.0, SHA-256 `307e22ab…f5ad708e`) was frozen at 05:16 on 23 December 2026, before any model ran on it, and has not changed.

**The tickets use natural text, but the dataset does not.** The dataset text has no capital letters, no digits and many missing words. Every candidate received the same natural text for each ticket.

**All candidates ran under the same conditions.** Each received one ticket per call on an Intel Core i5-11400H CPU with Python 3.9.1. C used one configuration: the template from its model card and the plain category names. Latency covers raw text to label. It excludes training, model loading and a warm-up call.

| Ten synthetic tickets (Observed) | A | B | C |
|---|---:|---:|---:|
| Attempted / completed / scored / errors | 10 / 10 / 10 / 0 | 10 / 10 / 10 / 0 | 10 / 10 / 10 / 0 |
| **Correct, out of 10 planned** | **7** | **9** | **5** |
| Ordinary / ambiguous / edge | 4/6, 1/2, 2/2 | 5/6, 2/2, 2/2 | 4/6, 0/2, 1/2 |
| Median latency | 0.7 ms | 0.5 ms | 993 ms |
| External API cost | US$0 | US$0 | US$0 |

**C was scored on a sample.** Its predicted time for the full test set was 168 minutes, above the 60-minute limit in the protocol. All candidates were therefore scored on the same 400 stratified test tickets (seed 42), and A and B were also scored on all 9,190.

| Held-out tickets (Observed) | Majority, 400 | A, 400 | B, 400 | C, 400 | A, 9,190 | B, 9,190 |
|---|---:|---:|---:|---:|---:|---:|
| **Accuracy** | **30.0%** | **73.0%** | **84.0%** | **15.0%** | **73.3%** | **84.8%** |
| Macro-F1 | 0.058 | 0.638 | 0.821 | 0.166 | 0.654 | 0.844 |
| F1: Access | 0.000 | 0.800 | 0.876 | 0.241 | 0.791 | 0.890 |
| F1: Administrative rights | 0.000 | 0.133 | 0.667 | 0.047 | 0.189 | 0.769 |
| F1: HR Support | 0.000 | 0.766 | 0.842 | 0.000 | 0.753 | 0.851 |
| F1: Hardware | 0.462 | 0.747 | 0.833 | 0.241 | 0.753 | 0.840 |
| F1: Internal Project | 0.000 | 0.435 | 0.811 | 0.056 | 0.520 | 0.846 |
| F1: Miscellaneous | 0.000 | 0.673 | 0.850 | 0.125 | 0.704 | 0.817 |
| F1: Purchase | 0.000 | 0.800 | 0.818 | 0.250 | 0.809 | 0.856 |
| F1: Storage | 0.000 | 0.750 | 0.875 | 0.372 | 0.710 | 0.881 |
| p90 latency | N/A | 0.8 ms | 0.9 ms | 1,345 ms | 1.2 ms | 0.9 ms |

No candidate had an error on any held-out ticket. The majority baseline on all 9,190 tickets is 30.1% accuracy and 0.058 macro-F1.

**The held-out split prevents known leakage.** It is stratified, uses seed 42 and keeps near-duplicate tickets on one side. TF-IDF was fitted on the 38,647 training tickets only.

**Two checks support the result for B (E11).**

- With shuffled labels, B's cross-validation accuracy falls from 84.8% to 23.6%. The score therefore depends on a real link between text and label.
- B scores 85.4% on test tickets that look like email replies and 84.4% on the others. Reply content does not appear to inflate the score. This check was added after the results were known and was not a selection criterion.

**B's one error on the ten tickets matches a wider weakness.** E02 asks for local administrator rights to install software, and B answered `Hardware`. On the full test set, B also sent 68 of 325 Administrative rights tickets to Hardware and found 71.7% of that class.

**C did not fit this task as configured.** It labelled no HR Support ticket correctly among 89 held-out examples. Short category names and preprocessed text are likely causes (Inferred risk). Other wordings were Not Tested.

**The evaluation has clear limits.** For 9 of 10, the approximate 95% interval is 60% to 98%. The held-out labels come from the uploader and were not checked independently. The ten tickets are clean English written by one AI assistant, so real tickets may be harder.

## 7. Selected model and trade-offs

**B is selected because it passes H1 to H6 and ranks first by the frozen rule.** It gives up A's slightly shorter training time and C's ability to accept new categories without training. In return it is more accurate than both, answers in under one millisecond at the median, and needs only scikit-learn.

| Trade-off accepted | Consequence and control |
|---|---|
| B learns from supplied labels | It may repeat labelling errors. A sample of labels should be checked independently |
| B gives no native probability | The interface must not show a confidence percentage. Every result is a suggestion for review (RAI5) |
| Weaker recall for Administrative rights | Agents should look for this category among tickets suggested as Hardware |
| Training accuracy is 94.2%, against 84.8% on test tickets | Some overfitting exists (E11). Tuning must use training data only |

**The approved design does not change.** FR3 and ADR 1 keep MultinomialNB as the baseline. FR4 and ADR 2 already name LinearSVC as the advanced model, and ADR 4 is met because it runs locally.

**The selection has a narrow scope.** B may be used in the V1 academic prototype. Real help-desk use needs a test on real, independently labelled tickets and a confirmed privacy basis.

## 8. Adaptation and intervention decision

No adaptation is needed now, because the simplest suitable model already meets every criterion.

| Option | Decision |
|---|---|
| Human review of the ten tickets and a sample of labels | **Next step.** It tests the evidence before any more modelling |
| Tuning B | **Deferred to Week 9.** It must use cross-validation on training data, not the test set or the ten tickets |
| Label wording for C | **Not planned.** B already passes, and C would still need to meet the latency limit |
| RAG | **Not applicable.** The task needs no external knowledge |
| Fine-tuning, PEFT or LoRA | **Not needed.** It is outside V1 scope |

## 9. Revisit and swap triggers

| Trigger | Action |
|---|---|
| The owner or a reviewer disagrees with a ticket label | Record it, freeze a new version of the tickets and rerun all candidates |
| Independent checks find many wrong labels in the dataset | Move the decision back to HOLD and correct the labels first |
| B falls below 7 of 10 on a new ticket set, or p90 exceeds 1 second | Stop integration and compare A and B again |
| Categories change, or a new category is needed | Retrain and repeat this evaluation |
| The source file, model version or licence changes | Verify the source again and issue a new version |
| Anyone proposes real help-desk use | Refuse until the conditions in Section 7 are met |

## 10. Decision version

| Version | Date | Change |
|---|---|---|
| 0.1 and 1.0 (drafts, not published) | 23 December 2026 | HOLD on the old dataset. Tested A and B; `facebook/bart-large-mnli` was listed as C but not tested |
| 2.0 | 23 December 2026 | HOLD. C changed to DeBERTa. All three candidates were tested on ten synthetic tickets and on held-out data |
| 2.1 | 23 December 2026 | HOLD. Recorded the cleaned public branch history. Available in Git history at commit `f8eeec2` |
| **3.0** | 23 December 2026 | **B selected for the V1 prototype.** New dataset with eight categories, ten new tickets, a new Topic 4 gate and a full rerun. The thresholds of H4, H5 and H6 are the same as in version 2.1 |

**Tested versions:** scikit-learn 1.6.1, PyTorch 2.8.0 (CPU), Transformers 4.57.6, and C at revision `bddf8c54`. **AI assistance:** an AI assistant drafted the tickets, labels, code and this record. **Review:** no human review (Section 6).
