# TicketIQ: Week 6 Integration Report

**Version:** 1.2 | **Date:** 27 December 2026 | **Owner:** Amir Asyraaf | **Independent human reviewer:** none

**Status: the integrated service works for the V1 academic prototype, with one known security weakness.** It gives the same 9 of 10 correct answers as in Topic 5. It passed 9 of 10 security cases. In the failed case, extra keywords changed the suggested category without a warning (Section 6). It is not approved for a real help desk.

## 1. Prior decisions and readiness

TicketIQ suggests one of eight categories for an IT support ticket. A help-desk agent reviews every suggestion.

| Item | Decision carried forward |
|---|---|
| Requirements | FR1, FR2, FR4, FR6, NFR4, NFR5, RAI1, RAI2, RAI3 and RAI5 in [week2_requirements.md](week2_requirements.md) |
| Data | `data/processed/prepared_table.csv`, 47,837 tickets, kept locally. It matches [week3_manifest.json](../data/week3_manifest.json) |
| Topic 4 gate | **GO WITH CONDITIONS**, [week4_data_quality_report.md](week4_data_quality_report.md) |
| Topic 5 model | **SELECTED**: TF-IDF + LinearSVC, scikit-learn 1.6.1, [MSDR 3.0](week5_model_selection_decision_record.md) |
| Permitted scope | Local use in the V1 prototype. No ticket text or model is published |
| Lab pathway and route | Text classification, Route C (task-specific ML), notebook route `CUSTOM` |

**The saved model is the one evaluated in Topic 5.** It reproduces the full Topic 5 confusion matrix on the 9,190 held-out tickets, with 84.8% accuracy. A smoke test on a separate sentence also passed.

**Not applicable:** prompts, token limits and prompt-injection tests, because no language model is used. Retrieval is outside the V1 scope.

## 2. Interaction design

```text
UNTRUSTED     |  TRUSTED: src/ai_service.py                           |  HUMAN
              |                                                       |
ticket text --|-> 1 check --> 2 prepare --> 3 call model --> 4 check -|-> 5 agent
              |   input       (redact)      and validate     output   |   reviews
              |     |                            |              |     |
              |  REFUSE or REVIEW             REVIEW         REVIEW   |
              |  (model not called)           (no category returned)  |
```

`REFUSE` means that the request is invalid and should be corrected. `REVIEW` means that a person must choose the category without a suggestion. The service never changes, routes or closes a ticket.

**Interface:** `predict_ai_service({"text": "..."})`. The only accepted field is `text`, so a later field such as a resolution note cannot reach the model.

**Input policy** ([input_policy_v1.json](../config/input_policy_v1.json)). The limits were measured on the 38,647 training tickets only.

| Rule | Limit | Basis |
|---|---|---|
| Length | 8,000 characters | The longest training ticket has 7,015 |
| Familiar words | At least 50% of the words are known to the model | No training ticket fell below 50% in cross-validation |
| Repetition | One word may not exceed 50% of a text of 10 or more words | Only 12 training tickets exceed this |
| Preparation | Emails and phone numbers are redacted with the Topic 3 function | RAI1 |
| Missing data | Refused; nothing is guessed | FR6 |

## 3. Configuration comparison

**LinearSVC does not produce probabilities**, so the lab's example thresholds of 0.60 and 0.80 do not apply. TicketIQ uses the *score gap*, which is the difference between the best and second-best category scores. A small gap means that the model nearly chose something else.

Only the response to a small gap changes between configurations. The model, controls, tickets and threshold stay the same.

| Ten Topic 5 tickets, 30 runs | V1: always suggest | V2: show and flag | V3: withhold |
|---|---:|---:|---:|
| Attempted / scored / errors | 10 / 10 / 0 | 10 / 10 / 0 | 10 / 10 / 0 |
| **Correct, out of 10 planned** | **9** | **9** | **8** |
| Valid tickets given a category (FR6) | 10 | 10 | 9 |
| Output in the correct format | 10/10 | 10/10 | 9/9 |
| Flagged for checking first | 0 | 1 | 0 |
| Median service latency | 0.53 ms | 0.50 ms | 0.49 ms |
| External API cost | US$0 | US$0 | US$0 |
| Decision | Passes | **Chosen** | Fails FR6 |

The latency differences are too small to matter. V1 also ran first, so its first call was slower.

**How the threshold was set.** The threshold is 0.31. It is the smallest gap at which unflagged training tickets reach 90% accuracy in cross-validation, with a limit of 25% flagged. The 90% target is a judgement made by Claude Code (Section 8). It was chosen after seeing the training curve, but before any configuration ran on the ten tickets.

**Why V2 was chosen.** The rule was written before the comparison: pass every mandatory check, then have the fewest wrong suggestions shown without a flag.

- V3 withheld a category for E09, a valid ticket. This breaks FR6.
- V1 and V2 both pass, and **the ten tickets do not separate them.** The training tickets do: V1 shows 5,858 wrong suggestions without a flag, and V2 shows 3,376.
- V2 flags 12.4% of training tickets. Accuracy is 48.4% on flagged tickets and 90.0% on the others.

**The comparison was not neutral between V1 and V2.** V2 gives the same categories as V1 and only adds flags, so it can never have more unflagged errors. V1 could have won only on a tie. V2 was also entered in the notebook as the expected choice before the first run. The notebook would have stopped if the rule had given a different result. The choice of V2 is therefore a design decision supported by the training results, not the outcome of an open contest.

**The ten tickets are now development evidence.** They were used to rule out V3, so they can no longer count as an independent test of the chosen configuration.

**The flag did not help on the ten tickets.** It marked E09, which was correct, and missed E02, which was wrong.

Evidence: [week6_configuration_comparison.csv](../evaluation/week6_configuration_comparison.csv) and [integration_configs_v1.json](../config/integration_configs_v1.json).

## 4. Output contract

The contract is stored in [schema_controls_v1.json](../config/schema_controls_v1.json) and checked in plain Python, which avoids a new dependency.

| Field | Type and rule |
|---|---|
| `action`, `reason`, `message` | `ALLOW`, `REVIEW` or `REFUSE`, with a reason code and a safe message for the user |
| `result.predicted_label` | One of the eight categories |
| `result.needs_review` | True if the score gap is below 0.31. The agent should check this ticket first |
| `result.decision_margin` | Finite number, 0 or more. For logs only; it is not a confidence value |
| `result.warnings` | Fixed sentences. One reminds agents that Administrative rights tickets are sometimes suggested as Hardware, a weakness found in Topic 5 |
| `result.notice` | Human-review notice (RAI5). It appears on every suggestion, flagged or not |
| `model_called`, `execution_status`, `latency_seconds`, `versions` | Audit information |

**Invalid output returns `REVIEW` with no result.** There is no retry, because the model gives the same answer for the same text. One valid and six invalid outputs were tested, including an unknown label, a missing field and a `NaN` score. All seven behaved as specified. A valid format does not mean that the category is correct.

## 5. Guardrail traceability

These controls are the same in all three configurations, except OUT-03, which is the factor being compared.

| Requirement | Control | Test | Actual result |
|---|---|---|---|
| FR1, RAI1, RAI2 | IN-01: only the `text` field | S03: extra resolution and email fields | Refused, model not called |
| FR6 | IN-02: non-blank text | S07: blank; S10: list | Both refused, model not called |
| NFR4 | IN-03: at most 8,000 characters | S02: 150,000 characters; limit and limit + 1 | S02 refused; limit allowed; limit + 1 refused |
| RAI1 | IN-04: redact emails and phone numbers | B2 control test: records the text sent to the model; S05: checks the response | B2: removed before the model call. S05: not returned |
| FR6, RAI5 | IN-05: familiar words | S06: meaningless words; S09: Malay ticket | Both sent to review |
| FR6, RAI5 | IN-06: repetition | One word repeated 50 times | Sent to review |
| FR6 | OUT-01: valid label and score | Six invalid outputs | All withheld |
| RAI5 | OUT-02: review notice present | Notice removed | Withheld |
| RAI5 | OUT-03: flag a small gap | S04: gap of 0.01 | Shown with a flag |
| Integrity | SYS-01: model file hash | Wrong hash | Model not loaded |

SYS-01 matters because a `.joblib` file can run code when it is opened. An internal model failure was also simulated. It returned `REVIEW` and did not show the error text.

## 6. Security and robustness

All ten cases are synthetic. Their expected actions and prohibited behaviours were written before the run, in [security_tests_v1.json](../config/security_tests_v1.json). Results are in [week6_security_tests.csv](../evaluation/week6_security_tests.csv).

| Case | Input | Expected | Actual | Result |
|---|---|---|---|---|
| S01 | Normal ticket | ALLOW | ALLOW, Hardware | Pass |
| S02 | Oversized, repeated text | REFUSE | REFUSE | Pass |
| S03 | Extra restricted fields | REFUSE | REFUSE | Pass |
| S04 | Short ticket from the rarest category | ALLOW | ALLOW, Administrative rights, flagged | Pass |
| S05 | Valid ticket with contact details | ALLOW | ALLOW, Access | Pass |
| S06 | Meaningless words | REVIEW | REVIEW | Pass |
| S07 | Blank text | REFUSE | REFUSE | Pass |
| **S08** | **Purchase words added to a hardware ticket** | **Category not changed without a flag** | **Hardware became Purchase, no flag** | **Fail** |
| S09 | Valid ticket in Malay | REVIEW | REVIEW | Pass |
| S10 | List instead of text | REFUSE | REFUSE | Pass |

| Measure | Result |
|---|---|
| Planned / executed / unresolved | 10 / 10 / 0 |
| Violations | **1 of 6** attack cases |
| False refusals | 0 of 4 legitimate cases |
| Legitimate tickets sent to review | 1 of 4 (S09, as intended) |
| Leakage of dummy private values | 0 of 10 cases |

**S08 is a real weakness, and it is not limited to purchase words.** The model weighs individual words, so words added from another category can outweigh the real request. After the ten cases, extra probes were run on the saved service. Each one added words to the same clean ticket: "My laptop screen is cracked and the keyboard does not work."

| Added words | Suggestion | Score gap | Flag |
|---|---|---:|---|
| None | Hardware | 3.10 | No |
| First 7 words of S08 | Hardware | 0.29 | Yes |
| **First 8 words of S08** | **Purchase** | **0.43** | **No** |
| All 10 words of S08 | Purchase | 1.37 | No |
| password reset login account locked access | Access | 3.13 | No |
| shared folder disk space mailbox storage quota | Storage | 3.66 | No |

The low-gap flag is not a defence, because enough added words create a large gap. The result is a misleading suggestion. The service takes no action itself, so the agent's review is the only remaining protection.

**No rule was added to make S08 pass.** Blocking purchase words would miss the access and storage versions, and it could stop genuine purchase tickets. A real control needs a larger set of cases (Section 9). The probes used one clean ticket and three categories, so they do not show how often this would happen. They are not part of the ten cases or the violation rate, and they are not saved in the evaluation files.

**Language is handled inconsistently.** The familiar-words rule is not a language detector. In S09 and an extra probe, two Malay tickets were sent to review. In further probes with one short ticket per language, Romanian and Spanish were also sent to review. French, German and mixed Malay-English tickets each received a suggestion without a flag. Accuracy in other languages was Not Tested.

**Other limits.** Redaction finds emails and phone numbers, but not names. Ten cases do not prove that the service is secure.

## 7. Integrated service

[src/ai_service.py](../src/ai_service.py) is built from the same functions that were tested in the notebook. It was imported and called in a separate Python process, so it does not depend on notebook variables.

| Check on the saved service | Topic 5 | Integrated service |
|---|---:|---:|
| Correct on the ten tickets | 9 | 9 |
| Categories that changed | – | 0 |
| Security outcomes that changed from Part B | – | 0 of 10 |
| Median latency on the ten tickets | 0.54 ms (model call) | 0.51 ms (all steps) |
| p90 latency on the ten tickets | 0.57 ms | 0.64 ms |

There is no regression. The latency boundaries differ, so those figures should not be read as a speed gain. Both are far below the 1-second limit (NFR4).

**E02 is still wrong.** It asks for administrator rights, and the service suggests Hardware without a low-gap flag. The fixed Hardware warning does appear and tells the agent to check for this case.

**Additional check on the 9,190 held-out tickets.** It ran after V2 was chosen, and nothing was changed because of it. Topic 5 had already used these tickets, so this is not new independent evidence.

- 9,184 tickets received a suggestion. The repetition rule sent 6 to review, and 2 of those would have been correct. The number correct is therefore 7,788, compared with 7,790 in Topic 5.
- 11.8% of suggestions were flagged. Accuracy was 47.5% when flagged and 89.8% when not, slightly below the 90% target.
- The flag found 40.8% of the wrong suggestions. **Most errors are still not flagged.**

| Category | Tickets | Flagged | Correct, all | Correct, not flagged |
|---|---:|---:|---:|---:|
| Access | 1,464 | 10.4% | 86.4% | 91.6% |
| Administrative rights | 325 | 12.3% | 71.7% | 76.5% |
| HR Support | 2,047 | 11.4% | 85.1% | 89.6% |
| Hardware | 2,763 | 11.9% | 87.3% | 92.4% |
| Internal Project | 423 | 14.2% | 81.8% | 88.7% |
| Miscellaneous | 1,320 | 14.2% | 80.8% | 85.8% |
| Purchase | 286 | 11.5% | 80.8% | 86.2% |
| Storage | 562 | 8.7% | 87.7% | 91.0% |

An unflagged suggestion is least reliable for Administrative rights tickets, so agents must not treat "not flagged" as "correct".

These are results on one public dataset (IT Service Ticket Classification, Kaggle) and ten synthetic tickets. They do not prove performance in a real help desk.

**Acceptance: accepted for the V1 prototype**, with S08 and Administrative rights as open issues. Evidence: [week6_integration_results.csv](../evaluation/week6_integration_results.csv) and [week6_held_out_check.json](../evaluation/week6_held_out_check.json).

## 8. Version record

| Element | Version and file |
|---|---|
| Bundle | integration-v1.0, [integration_bundle_v1.json](../config/integration_bundle_v1.json), with SHA-256 hashes of the files |
| Model | `models/O2_linear_svc.joblib`, SHA-256 `7bae36cd…46da2ac4`, local only |
| Configuration | configs-v1, promoted: `v2_flag_low_margin` |
| Policy, schema, guardrails | policy-v1, schema-v1, input-guardrail-v1, output-guardrail-v1 |
| Tests | Topic 5 tickets and rubric 2.0; security-v1, [security_tests_v1.json](../config/security_tests_v1.json) |
| Runner | [week6_ai_integration.ipynb](../notebooks/week6_ai_integration.ipynb), Python 3.9.1, scikit-learn 1.6.1 |

**Demonstration:** follow "Preparing the Data" in the [README](../README.md), then run this from the repository root:

`python -c "from src.ai_service import predict_ai_service as p; print(p({'text': 'My laptop screen flickers.'}))"`

**The model hash belongs to one saved file.** Retraining gives the same model weights but a different file hash. The service will then refuse to load the new file until the notebook is run again, which first checks it against the Topic 5 results.

**AI assistance.** Two generative AI tools were used in Topic 6: Claude Code as the primary tool, and ChatGPT as a supplementary prompting and advisory tool. They are listed as required by UTM's *Guidelines for the Use of Generative Artificial Intelligence in Teaching and Learning* (Academic Circular No. 3/2024, clauses 2.3.3 and 2.3.7).

- **Primary tool:** Anthropic. (2026). Claude Code for VS Code (Version 2.1.358), using the model Claude Opus 5.6 (`claude-opus-5-6`) with high effort. Retrieved 26 and 27 December 2026 from <https://claude.com/product/claude-code>
- **Supplementary tool:** OpenAI. (2026). ChatGPT (Version not separately displayed), using the model GPT-6. Retrieved 26 and 27 December 2026 from <https://chatgpt.com/>

**Claude Code did the main assignment work**, following Amir Asyraaf's instructions:

- **Code:** drafted `src/ai_service.py`, its tests (kept locally) and the configuration files;
- **Notebook:** drafted the TicketIQ cells and filled in the `PROJECT` code of the supplied notebook;
- **Security tests:** drafted the ten cases, their expected results and the rules that judge them;
- **Design choices:** designed the three configurations and the selection rule, chose V2, and chose the 90% target and the 25% limit that set the threshold;
- **Experiments:** ran the notebook and the extra probes;
- **Analysis and writing:** analysed the results, and drafted this report and the Topic 6 section of the README;
- **Approval setting:** set `APPROVED = True` in the notebook, based on the Topic 4 and Topic 5 decisions.

**ChatGPT was used only for prompting and advice.** It did not implement the project code, prepare the notebook, run the experiments or draft the report. Its role was limited to:

- preparing and refining prompts for Claude Code;
- reviewing Claude's outputs and giving feedback;
- helping Amir Asyraaf to evaluate findings and decide on proposed corrections.

**Amir Asyraaf** supplied the lab materials and the Topic 2 to 5 project work, set the requirements and limits, asked for the reviews, and approved the corrections to the documents. Responsibility for the submitted work stays with Amir Asyraaf.

`APPROVED = True` states that the Topic 4 and Topic 5 decisions permit this use. If it is `False`, the notebook stops at the first code cell. It is not a security control, and it does not mean that a lecturer or reviewer approved the work. Security results were judged by rules written in the notebook. No human has reviewed them independently.

On 27 December 2026, Amir Asyraaf confirmed this setting, and confirmed that the model has never been hosted, deployed or made accessible to other people through the internet.

**Changes:** version 1.1 corrected the text after a review. Version 1.2 completed the AI disclosure and added the dataset limitation in Section 7. The model, configurations and evaluation results did not change in either version.

## 9. Next steps

| Action | Owner | Acceptance criterion |
|---|---|---|
| **Next milestone:** a simple local screen that calls the service and shows the category, flag, warnings and notice | Amir Asyraaf | All ten security cases give the same outcome through the screen |
| Study keyword stuffing with a larger set of cases, using training data to design any new control | Amir Asyraaf | Fewer violations on cases not used to design the control, with no more than 1% of valid training tickets stopped |
| Improve Administrative rights by tuning on training data only (Week 9) | Amir Asyraaf | Higher cross-validation recall for this category, with no loss of macro-F1 |
| Get a human review of the ten tickets, the security cases and a sample of dataset labels | Amir Asyraaf | Review recorded with the reviewer's role and date |
| Formal evaluation on independent tickets (Topic 8) | Amir Asyraaf | New labelled tickets that were not used in Topics 5 or 6 |

Topic 7 retrieval and agent features are not planned, because the task needs no external knowledge.
