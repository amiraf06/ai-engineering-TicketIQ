
# TicketIQ: Comparative Machine-Learning Models for Support Ticket Classification

**Project Domain:** IT Support / IT Service Management (ITSM)  
**Project Type:** AI Engineering Prototype  
**Status:** Weeks 1 to 6 complete. Selected model: **TF-IDF + LinearSVC**, integrated as a local service for the V1 academic prototype only

## 1. Project Overview

TicketIQ is a machine-learning prototype that classifies incoming support tickets into predefined categories using the ticket text.

The project develops two classification models using the same input data and target categories: a baseline model and an advanced model. Their performance is then evaluated and compared using standard classification metrics.

TicketIQ is designed as a decision-support prototype. It provides predicted ticket categories for human review; it does not automatically close tickets, execute troubleshooting actions, or modify production systems.

## 2. Problem Statement

Support teams receive tickets containing descriptions of technical issues or service requests. Staff may need to read each ticket and assign it to the appropriate category before it can be routed or handled.

Manual categorisation can be time-consuming and may be inconsistent, particularly when ticket volumes are high or category definitions overlap.

Machine-learning text classification provides a practical approach to this problem. However, model performance depends on dataset quality, text quality, category definitions, class distribution, and evaluation methods.

TicketIQ will implement two models under the same experimental conditions and compare their results rather than assume that a more advanced model will always perform better.

The project uses a public ticket dataset whose data quality, label suitability and reuse conditions have been audited. It does not claim a measured reduction in operational workload because it is evaluated as an academic prototype.

## 3. Project Objectives

- **O1 – Baseline Model:** To develop a baseline machine-learning model to classify support tickets into predefined categories using the ticket text.
- **O2 – Advanced Model:** To develop an advanced machine-learning model to classify support tickets into the same predefined categories using the same input data.
- **O3 – Model Comparison:** To compare the performance of the baseline and advanced machine-learning models using standard classification evaluation metrics.

## 4. Proposed Models

| Objective | Proposed Model | Purpose |
|---|---|---|
| O1 | TF-IDF + Multinomial Naive Bayes | Establish a simple baseline for text classification. |
| O2 | TF-IDF + Linear Support Vector Classifier (LinearSVC) | Evaluate a stronger classical machine-learning classifier on the same task. |
| O3 | Comparative Evaluation | Compare both models using the same held-out test data and metrics. |

Both models will use the same selected text fields, target labels, preprocessing approach, and train/test split.

The proposed models are available through scikit-learn. They can be trained locally and do not require a paid AI API or GPU.

The model choice follows from experimental results, shown below.

### Topic 5 model selection: LinearSVC selected

Candidate B, TF-IDF + LinearSVC, passed every mandatory check and had the highest macro-F1. A local zero-shot model, DeBERTa, was tested as candidate C and failed three checks. Always guessing the largest category gives 30.0% on the same held-out tickets.

| Candidate | Synthetic tickets (need 7/10) | Held-out accuracy (400 shared) | Macro-F1 | p90 latency (limit 1 s) | Result |
|---|---:|---:|---:|---:|---|
| A: TF-IDF + MultinomialNB | 7/10 | 73.0% | 0.638 | 0.8 ms | Pass |
| **B: TF-IDF + LinearSVC** | **9/10** | **84.0%** | **0.821** | **0.9 ms** | **Selected** |
| C: `deberta-v3-base-zeroshot-v2.0-c` | 5/10 | 15.0% | 0.166 | 1,345 ms | Fail |

On the full test set of 9,190 tickets, A reaches 73.3% and B reaches 84.8%. These are results on one public dataset. They do not prove performance in a real help desk.

- **Decision record:** [Markdown](docs/week5_model_selection_decision_record.md) and [PDF](docs/week5_model_selection_decision_record.pdf)
- **Evidence:** [ten tickets](evaluation/week5_private_eval.json), [protocol](evaluation/week5_protocol.json), [results](evaluation/week5_evaluation_results.csv), [summary](evaluation/week5_summary.json), [A and B comparison](evaluation/model_comparison.json) and [notebook](notebooks/week5_model_selection.ipynb)

**Unresolved actions:**

1. Get a human review of the ten synthetic tickets. An AI assistant drafted them and their labels. They were checked against the frozen category definitions by a second AI assistant after the run; not reviewed by a human.
2. Get independent labels for a sample of dataset tickets.
3. Ask GitHub Support to remove cached copies of old commits. The old raw file and student matric numbers were removed from the public branch history on 23 December 2026, but existing clones, and commits cached by GitHub, may still hold them.

### Topic 6: AI integration

The selected model now runs inside a reusable service that checks the input, redacts contact details, validates the output and flags doubtful suggestions.

- **Model and configuration:** TF-IDF + LinearSVC with `v2_flag_low_margin`. The category is always shown, and it is flagged if the two best scores are close
- **Service:** [src/ai_service.py](src/ai_service.py), built and tested in the [notebook](notebooks/week6_ai_integration.ipynb)
- **Report:** [Markdown](docs/week6_integration_report.md)
- **Evidence:** [three configurations](evaluation/week6_configuration_comparison.csv), [security tests](evaluation/week6_security_tests.csv), [integrated results](evaluation/week6_integration_results.csv), [held-out check](evaluation/week6_held_out_check.json) and [version bundle](config/integration_bundle_v1.json)
- **Status:** 9 of 10 Topic 5 tickets correct, the same as before integration. These tickets are now development evidence, because they were used to rule out one configuration. 9 of 10 security cases passed
- **Limitations:** adding keywords from another category can change the suggestion without a flag. This was shown for purchase (case S08), access and storage words. The flag finds only 40.8% of wrong suggestions on held-out tickets. Names are not redacted. Tickets in other languages are handled inconsistently: some go to review and others get an unflagged suggestion
- **AI assistance:** Claude Code (Anthropic, model Claude Opus 5.6, high effort) was the primary AI tool. It drafted the work, chose the configuration and threshold, and ran the experiments, following Amir Asyraaf's instructions. ChatGPT (OpenAI, model GPT-6) was used only for prompting and advice. Section 8 of the report gives the full details
- **Next milestone:** a simple local screen that calls the service and shows the category, flag, warnings and review notice

## Preparing the Data

Tested with Python 3.9.1 on Windows.

1. Install the dependencies: `pip install -r requirements.txt`
2. Download `all_tickets_processed_improved_v3.csv` (Version 1) from the public [Kaggle dataset](https://www.kaggle.com/datasets/adisongoh/it-service-ticket-classification-dataset) and save it unmodified in `data/raw/`. It is not tracked in Git. The preparation step checks its SHA-256.
3. Make the package visible. PowerShell: `$env:PYTHONPATH = "src"`. Bash: `export PYTHONPATH=src`

| Task | Command |
|---|---|
| Prepare the data | `python -m ticketiq.prepare` |
| Verify data and hashes | `python -m ticketiq.prepare --check` |
| Run the tests | `python -m unittest discover tests` |
| Train and compare A and B | `python -m ticketiq.evaluate` |
| Run the Topic 6 integration (about 1 minute; needs the trained models) | `pip install -r requirements-week6.txt`, then `python -m nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=-1 notebooks/week6_ai_integration.ipynb` |
| Run the Topic 5 evaluation (about 10 minutes on a CPU) | `pip install -r requirements-week5.txt`, then `python -m nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=-1 notebooks/week5_model_selection.ipynb` |

## 5. Proposed V1 Workflow

1. Load the selected support-ticket dataset.
2. Audit missing values, duplicate records, text quality, category labels, class distribution, and reuse conditions.
3. Select the ticket text (`Document`) as model input.
4. Select the category field (`Topic_group`) as the classification target, subject to the dataset audit.
5. Clean the ticket text.
6. Remove or resolve duplicate records before creating the data split.
7. Split the dataset into training and held-out test sets using stratified sampling where possible.
8. Train O1 using TF-IDF and Multinomial Naive Bayes.
9. Train O2 using TF-IDF and LinearSVC.
10. Evaluate both models on the same held-out test set.
11. Compare accuracy, precision, recall, macro-F1, and confusion matrices.
12. Discuss the results, class-level weaknesses, limitations, and the most suitable model.

## 6. Evaluation Plan

The main comparison metrics are:

- **Accuracy:** Overall proportion of correctly classified test tickets.
- **Precision:** Proportion of predicted instances of a category that are correct.
- **Recall:** Proportion of actual instances of a category that the model correctly identifies.
- **Macro-F1:** Unweighted average of F1 scores across categories.
- **Confusion Matrix:** Shows which categories are frequently confused.

Macro-F1 and per-class precision/recall are important because a dataset may contain imbalanced categories.

Both models must be evaluated on exactly the same held-out test records. No test data may be used to fit TF-IDF vocabulary, tune model settings, or make model-selection decisions.

No performance result is assumed in advance. O2 is called the advanced model because of the selected modelling approach, not because it is guaranteed to outperform O1.

## 7. Scope Boundaries

### Included in V1

- Text-based multi-class support-ticket classification.
- Two machine-learning models for the same classification task.
- Shared dataset, target categories, and experimental split.
- Quantitative evaluation and comparison.
- Error analysis using classification reports and confusion matrices.

### Excluded from V1

- Similar-ticket retrieval or historical case search.
- Retrieval of past resolutions or troubleshooting instructions.
- Generative AI responses or chatbot functionality.
- Automatic ticket routing, closure, prioritisation, or production-system actions.
- A separate priority-prediction task.
- Deep-learning or large-language-model fine-tuning.

## 8. Dataset

**IT Service Ticket Classification Dataset, Kaggle (Adison Goh, Version 1)**

https://www.kaggle.com/datasets/adisongoh/it-service-ticket-classification-dataset

The source contains 47,837 tickets in eight categories: Access, Administrative rights, HR Support, Hardware, Internal Project, Miscellaneous, Purchase and Storage. No record had to be removed, because the file has no missing values, exact duplicates or conflicting labels. The licence is CC0: Public Domain, as declared by the uploader on Kaggle; it was checked on 23 December 2026.

`Document` (ticket text) is the model input and `Topic_group` is the target. The source has no separate subject field.

The project accepts four limitations:

- The uploader does not document where the tickets came from or how they were labelled.
- The text was already preprocessed: it has no capital letters or digits, and many common words are missing.
- The categories are uneven, from 28.5% (Hardware) to 3.7% (Administrative rights).
- A few personal names remain in the text, so neither the raw file nor the prepared table is tracked in Git.

See the [data inventory](docs/week3_data_inventory.md) and the [data quality report](docs/week4_data_quality_report.md).

**Earlier dataset.** The project first used the Customer Support Ticket Dataset. It was replaced on 23 December 2026, because its labels showed no detectable association with the ticket text. The [dataset validity report](docs/dataset_validity_report.md) gives the evidence. That file held customer name and email columns, and it was removed from the public branch history on the same date. Existing clones, and commits cached by GitHub, may still hold it.

## 9. Responsible AI and Data Integrity

- **Privacy:** Exclude personal identifiers such as names, email addresses, and phone numbers from model inputs and published examples.
- **Data Leakage:** Use only fields available when the ticket is first submitted. Do not use resolution text, closing notes, or other post-resolution information as input.
- **Duplicate Leakage:** Remove exact duplicates before splitting, and keep near-duplicates on the same side of the split.
- **Class Imbalance:** Report macro-F1 and per-class metrics rather than relying on accuracy alone.
- **Human Oversight:** Treat predictions as suggestions for review, not guaranteed correct category assignments.
- **Limitations:** Document noisy labels, ambiguous categories, missing data, and classes that cannot be evaluated reliably.

## 10. References

[1] F. Al-Hawari and H. Barham, “A machine learning based help desk system for IT service management,” Journal of King Saud University – Computer and Information Sciences, 2021. https://doi.org/10.1016/j.jksuci.2019.04.001

[2] Microsoft / Endava proof-of-concept repository, “ITSM ticket classification.” https://github.com/pourabkarchaudhuri/itsm-ticket-classification

[3] A. Goh, “IT Service Ticket Classification Dataset,” Kaggle, Version 1, 2024. https://www.kaggle.com/datasets/adisongoh/it-service-ticket-classification-dataset

[4] Suraj, “Customer Support Ticket Dataset,” Kaggle (used until 23 December 2026). https://www.kaggle.com/datasets/suraj520/customer-support-ticket-dataset

## 11. Weekly Progress

| Week | Planned Work | Expected Output | Status |
|---|---|---|---|
| W1 | Define the problem, review existing work, and identify candidate datasets. | Initial project scope and README. | Completed |
| W2 | Finalise objectives, requirements, evaluation criteria, and conceptual architecture. | Updated Week 2 specifications. | Completed |
| W3 | Download and inspect the candidate dataset; verify fields and reuse conditions. | Dataset audit notes, manifest, and preparation workflow. | Completed |
| W4 | Clean data, inspect labels and class distribution, and check duplicates and leakage risks. | Prepared dataset and cleaning decisions. | Completed; repeated on 23 December 2026 for the new dataset |
| W5 | Implement the baseline TF-IDF + Multinomial Naive Bayes pipeline. | O1 baseline experiment and model selection record. | Completed; LinearSVC selected for V1 |
| W6 | Implement the TF-IDF + LinearSVC pipeline using the same experiment setup. | O2 advanced-model experiment. | Experiment completed in W5; Topic 6 integration service completed on 26 December 2026 |
| W7 | Conduct initial evaluation and review the proposal based on feedback. | Initial model results and proposal updates. | Planned |
| W8 | Semester break; organise code, notes, and backlog. | Updated task list if needed. | Semester break |
| W9 | Tune permitted model settings using training/validation data and finalise evaluation setup. | Finalised experiment configuration. | Planned |
| W10 | Evaluate both models on the held-out test set and compare metrics. | Comparative results and confusion matrices. | Planned |
| W11 | Analyse errors, class-level performance, and limitations; run repeatability checks. | Error analysis and test records. | Planned |
| W12 | Integrate the selected model or both model outputs into a simple demonstrable prototype. | Locally runnable prototype. | Planned |
| W13 | Improve input validation, documentation, and basic logging. | Refined prototype and documentation. | Planned |
| W14 | Review privacy, data leakage, class imbalance, and human oversight safeguards. | Responsible AI review. | Planned |
| W15 | Demonstrate TicketIQ and explain the models, comparison, results, and limitations. | Final showcase and project report. | Planned |
