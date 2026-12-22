# TicketIQ: Model Selection Decision Record (MSDR)

**Version:** 2.1 | **Date:** 23 December 2026 | **Owner:** Amir Asyraaf | **Independent reviewer:** none

**Decision: HOLD.** No model is accepted. Candidate C, a DeBERTa zero-shot classifier, is the lead for further investigation. It scored 8 of 10 on the synthetic tickets, but no candidate beat the majority-class baseline on held-out data.

Claims are marked where it matters. *Observed* was measured in this project. *Inferred risk* is reasoned but not measured. *N.V.* means not verified. *Not Tested* means no run was made. Evidence IDs (E1 to E10) are listed in Section 3.

## 1. Decision context and traceability

TicketIQ suggests one category for a support ticket, and a human agent reviews the suggestion. The model must read a ticket subject and description and return one of five labels.

| Field | Evidence |
|---|---|
| Requirements | FR1 (text input), FR3 and FR4 (two classical models), FR6 (one predefined category), NFR1 (quality), NFR4 (latency), NFR5 (no paid API), RAI1 (privacy), RAI2 (no later fields), RAI4 (no duplicate leakage). See [week2_requirements.md](week2_requirements.md) |
| Architecture | ADR 1 and ADR 2 choose TF-IDF with MultinomialNB and LinearSVC. ADR 3 requires shared test conditions. ADR 4 requires local execution. See [week2_architecture_decisions.md](week2_architecture_decisions.md) |
| Topic 3 output | `data/processed/prepared_table.csv`, 8,240 rows, SHA-256 `fabf31c4…b68261a`, kept locally. It matches [week3_manifest.json](../data/week3_manifest.json) |
| Topic 4 gate | **GO WITH CONDITIONS.** See [week4_data_quality_report.md](week4_data_quality_report.md) |
| Permitted scope | Local evaluation only. Results must not be used to claim help-desk performance |

**The privacy condition is met for the public branch, with a residual risk.** The raw CSV has name and email columns. It was removed from tracking and from every commit on the public branch on 23 December 2026, and a fresh clone confirmed this. Existing clones, and commits cached by GitHub, may still hold the old data. On the same date, an old commit still opened by direct link (Observed). The next action is a removal request to GitHub Support. The evaluation used only the prepared table, which has no name or email column.

**The dataset condition is closed with a limitation.** The owner keeps the dataset although its labels show no detectable association with the ticket subject. See [dataset_validity_report.md](dataset_validity_report.md).

**Two hashes exist for the prepared table.** The original notebook wrote a file with hash `45c80b20…`, which was reproduced exactly. The current file has the same 8,240 rows and labels. It differs because it has no byte-order mark, and because it redacts only phone-like numbers of 8 to 15 digits, which changes 103 descriptions.

## 2. Build, buy, adopt or adapt

The least complex path that meets the requirements is preferred, so capability, hosting and adaptation were judged separately.

| Path | Judgement |
|---|---|
| Build | **Evaluated, not accepted.** Candidates A and B train locally in under one second, but learn from unreliable labels |
| Buy | **Excluded.** A paid API conflicts with NFR5, and sending tickets to a provider adds privacy risk under RAI1 |
| Adopt | **Evaluated, on hold.** Candidate C runs locally with unchanged weights and needs no training labels |
| Adapt | **Deferred.** Fine-tuning is outside V1 scope and would learn from the same unreliable labels |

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
| E8 | [week5_summary.json](../evaluation/week5_summary.json): held-out metrics, latency, environment and label checks |
| E9 | [week5_model_selection.ipynb](../notebooks/week5_model_selection.ipynb): the executed runner |
| E10 | [requirements.txt](../requirements.txt), [requirements-week5.txt](../requirements-week5.txt) and [src/ticketiq/](../src/ticketiq/): dependencies and code |

## 4. Seven-axis comparison

| Axis | A | B | C |
|---|---|---|---|
| Data privacy | Local; no ticket leaves the machine (E9) | Same as A (E9) | Local after download (E9) |
| Lineage and licence | Trained here on S01; BSD (E3, E8) | Same as A | Public card names its training data; MIT (E4) |
| Performance | 1/10 synthetic; 19.6% held-out (E7, E8) | 1/10; 18.9% (E7, E8) | 8/10; 19.9% (E7, E8) |
| Functionality | One label (E1) | One label; no native probabilities (E2) | One label with scores; categories set at run time (E4) |
| Control | Full control of training (E10) | Same as A | Fixed weights; wording of labels can change (E4) |
| Cost | US$0 API; trained in 0.2 s (E8) | US$0 API; trained in 0.6 s (E8) | US$0 API; 369 MB of weights (E4) |
| Effort | Low: core libraries only (E10) | Same as A | Higher: adds PyTorch and Transformers (E10) |

**Total cost of ownership is N.V.** Electricity, hardware and staff time were not measured. The next action is to record them if a model moves to integration.

**The public benchmark is only background evidence.** The model card reports a mean macro-F1 of 0.619 for C and 0.497 for `facebook/bart-large-mnli` over 28 tasks (E4). None of those tasks is this dataset, so the figures did not decide the result.

## 5. Selection criteria and hard-filter results

Hard constraints must pass. H1 to H3 were checked before the evaluation, and H4 to H6 were measured during it.

| ID | Constraint and source | A | B | C |
|---|---|---|---|---|
| H1 | Runs locally with no paid API (NFR5, ADR 4) | Pass | Pass | Pass |
| H2 | Ticket text in, one predefined category out (FR1, FR6) | Pass | Pass | Pass |
| H3 | No identifier or later field as input; licence permits use (RAI1, RAI2) | Pass | Pass | Pass |
| | **Eligible for evaluation** | **Yes** | **Yes** | **Yes** |
| H4 | At least 7 of 10 synthetic tickets correct (FR6) | **Fail** (1) | **Fail** (1) | Pass (8) |
| H5 | p90 latency of at most 1 second (NFR4) | Pass | Pass | Pass (0.83 s) |
| H6 | Beats the majority class on held-out data, one-sided binomial p < 0.05 (NFR1) | **Fail** (p = 0.83) | **Fail** (p = 0.96) | **Fail** (p = 0.76) |
| | **Accepted after evaluation** | **No** | **No** | **No** |

The soft priorities are higher macro-F1 (S1, NFR1) and lower latency with less engineering effort (S2, NFR4). They rank only candidates that pass every hard constraint, so they were not used.

**The thresholds were not set blind.** The held-out results of A and B from an earlier draft were already known when the thresholds were fixed. The result of C and all results on the ten tickets were not known.

## 6. Private mini evaluation

**The ten tickets are synthetic.** There are two for each category: five ordinary, three ambiguous and two edge cases. Each label follows a written definition and one tie rule: label the action the customer asks for now. The score is 1 for an identical label and 0 otherwise.

**The tickets and labels were drafted by an AI assistant.** They were reviewed by the project owner after the run, not independently reviewed. The owner read all ten tickets and agreed with every label. The specification (version 1.0, SHA-256 `8e6eec68…3748fa`) was frozen before any model ran, and it was not changed afterwards.

**All candidates ran under the same conditions.** Each received the same text, one ticket per call, on an Intel Core i5-11400H CPU with Python 3.9.1. C used one configuration: the template from its model card and the plain category names. No alternative wording was tried. Latency covers raw text to label and excludes training, model loading and a warm-up call.

| Ten synthetic tickets (Observed) | A | B | C |
|---|---:|---:|---:|
| Attempted / completed / scored / errors | 10 / 10 / 10 / 0 | 10 / 10 / 10 / 0 | 10 / 10 / 10 / 0 |
| **Correct, out of 10 planned** | **1** | **1** | **8** |
| Ordinary / ambiguous / edge | 1/5, 0/3, 0/2 | 1/5, 0/3, 0/2 | 5/5, 1/3, 2/2 |
| Median latency | 0.5 ms | 0.5 ms | 644 ms |
| External API cost | US$0 | US$0 | US$0 |

| 1,655 held-out tickets (Observed) | Majority | A | B | C |
|---|---:|---:|---:|---:|
| Completed / errors | 1,655 / 0 | 1,655 / 0 | 1,655 / 0 | 1,655 / 0 |
| **Accuracy** | **20.5%** | **19.6%** | **18.9%** | **19.9%** |
| Macro-F1 | 0.068 | 0.180 | 0.188 | 0.134 |
| F1: Billing | 0.000 | 0.107 | 0.153 | 0.104 |
| F1: Cancellation | 0.000 | 0.085 | 0.155 | 0.082 |
| F1: Product | 0.000 | 0.233 | 0.231 | 0.080 |
| F1: Refund | 0.341 | 0.226 | 0.199 | 0.090 |
| F1: Technical | 0.000 | 0.250 | 0.200 | 0.315 |
| Median / p90 latency | N/A | 0.7 / 0.9 ms | 0.6 / 0.9 ms | 781 / 829 ms |

**The held-out split prevents known leakage.** It is stratified, uses seed 42 and keeps near-duplicate tickets on one side. TF-IDF was fitted on the 6,585 training tickets only. The higher macro-F1 of the candidates is not an improvement, because the baseline predicts one class and even guessing gives about 0.20.

**The supplied labels behave as if they were independent of the text.** Three checks agree:

- Subject and label show no detectable association (chi-squared 41.0, 60 degrees of freedom, p = 0.97).
- In cross-validation, B reached 19.4% accuracy with the real labels and 20.8% with shuffled labels.
- Among 113 held-out tickets with the subject "Refund request", 17.7% carry that label, while C predicted it for 93.8% of them.

These checks do not prove that the labels are random. They show that no useful signal was found.

**C made two errors, and both have the same cause.** E04 reports crashes but asks for the plan to end, and E08 reports a dead laptop but asks for money back. C answered `Technical issue` both times, so it followed the background instead of the request.

**Most of A and B's failure is inferred to be a label problem.** They learned from labels that do not follow the text, so a stronger classifier would meet the same limit.

**One run failed during export.** The first run finished every model call, but a coding error in the last cell stopped the export and lost its held-out results. The error was fixed and the notebook was run again with the same frozen files. All 30 ticket outputs were identical in both runs.

**The evaluation has clear limits.** Ten tickets are few: 8 of 10 has an approximate 95% interval of 49% to 94%. The tickets are short, clean English written by one AI assistant, so real tickets may be harder. The held-out labels cannot confirm or reject what C can do.

## 7. Selected model and trade-offs

**The decision is HOLD because every candidate fails a mandatory criterion.** A and B fail H4 and H6. C fails H6. No model is approved for integration or for users.

**C is the lead candidate, not the selected model.** It read the synthetic tickets much better than A and B. It is also about 1,200 times slower per ticket, needs two large extra libraries, and is close to the latency limit: its p90 was 0.83 s and its slowest ticket took 1.50 s.

**H6 stays in force although the labels are weak.** Removing a criterion after seeing the results would make the decision unreliable. The right next step is better labels, not a softer rule.

**Choosing C later would change the design.** The effects would be:

| Item | Effect if C is chosen later |
|---|---|
| FR2 | C does not use TF-IDF, so the text-representation wording needs a revision |
| FR3 and ADR 1 | MultinomialNB stays as the baseline for comparison |
| FR4 and ADR 2 | These name LinearSVC, so C needs an approved change to both. LinearSVC would become a comparison model |
| ADR 4 | Still met, because C runs locally |
| V1 scope | Fine-tuning is excluded. C is used without fine-tuning, but the owner should confirm this reading |

## 8. Adaptation and intervention decision

The smallest useful intervention is to fix the evaluation data before changing any model.

| Option | Decision |
|---|---|
| Independent labels | **Next step.** Two people label a sample of held-out tickets without seeing the supplied labels. Then A, B and C are scored again |
| Label wording for C | **Deferred.** It may help with E04 and E08, but it must be tested on new tickets, not on these ten |
| Tuning A and B | **Not done.** There is no signal to tune towards, and repeated attempts could hide the problem |
| RAG | **Not applicable.** The task needs no external knowledge |
| Fine-tuning, PEFT or LoRA | **Deferred.** It needs trusted labels first |

## 9. Revisit and swap triggers

| Trigger | Action |
|---|---|
| Independently checked labels become available | Rerun all candidates and review H4 and H6 |
| C passes H4, H5 and H6 on checked labels | Propose changes to FR2, FR4 and ADR 2 for approval, then select |
| p90 latency of C exceeds 1 second on the target machine | Test a smaller model or a faster runtime |
| The prepared table, model revision or licence changes | Stop, verify the source again and issue a new version |
| GitHub confirms that cached copies of the old commits are removed | Update the residual risk in this record |
| Anyone proposes real help-desk use | Refuse until a model passes on genuine, checked tickets |

## 10. Decision version

| Version | Date | Change |
|---|---|---|
| 0.1 and 1.0 (drafts, not published) | 23 December 2026 | Decision HOLD. Tested A and B on ten dataset tickets. Listed `facebook/bart-large-mnli` as candidate C but did not test it |
| **2.0** | 23 December 2026 | Decision remains HOLD. Candidate C changed from bart-large-mnli to DeBERTa, which has a smaller download and a higher score on its model card. Ten synthetic tickets replaced the dataset tickets. All three candidates were tested on both sets |
| **2.1** | 23 December 2026 | Records the cleaned public branch history and the residual risk. No result, threshold or decision changed |

**Tested versions:** scikit-learn 1.6.1, PyTorch 2.8.0 (CPU), Transformers 4.57.6, and C at revision `bddf8c54`. **AI assistance:** an AI assistant drafted the tickets, labels, code and this record. **Review:** the ten tickets and labels were reviewed by the project owner after the run, not independently reviewed.
