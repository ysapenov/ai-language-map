# Pilot evaluation (provisional)

Provisional until the owner has checked 20 gold papers (gold/owner_check.md). Gold labels come from full texts.

## Abstract pass only

Claude tags vs full-text gold labels, 100 papers.

- **In scope:** 96/100 agree (96%).
- **Studied languages, ISO 639-3:** precision 0.99, recall 0.49, F1 0.65; exact set match 54/88.
- **Studied languages, map language:** precision 0.99, recall 0.49, F1 0.65; exact set match 55/88.
- **Categories:** precision 0.95, recall 0.84, F1 0.89; exact set match 60/88.

| category | precision | recall | F1 | gold count |
|---|---|---|---|---|
| dataset_benchmark | 1.00 | 0.90 | 0.95 | 50 |
| evaluation | 0.91 | 0.87 | 0.89 | 46 |
| task_finetuning | 0.97 | 0.75 | 0.85 | 40 |
| analysis | 0.87 | 0.91 | 0.89 | 22 |
| pretraining_adaptation | 1.00 | 0.64 | 0.78 | 14 |
| survey_other | 1.00 | 0.83 | 0.91 | 6 |

- **Generative LLM flag:** 84/88 agree.
- **Language still not stated:** 14/88 in-scope papers.

Disagreements on scope:
- 2022.findings-emnlp.211: gold False, abstract True (Mitigating Covertly Unsafe Text within Natural Language Systems)
- 2024.findings-eacl.116: gold True, abstract False (CMA-R: Causal Mediation Analysis for Explaining Rumour Detection)
- 2109.06736: gold True, abstract False (Sequential Modelling with Applications to Music Recommendation, Fact-Checking, a)
- 2612.42043: gold False, abstract True (Hy3DUniverse: Benchmarking Coding Agents for 3D Creation)

## Abstract pass + full-text second pass (papers whose abstract doesn't list languages)

Claude tags vs full-text gold labels, 100 papers.

- **In scope:** 96/100 agree (96%).
- **Studied languages, ISO 639-3:** precision 1.00, recall 0.95, F1 0.97; exact set match 77/88.
- **Studied languages, map language:** precision 1.00, recall 0.95, F1 0.97; exact set match 79/88.
- **Categories:** precision 0.94, recall 0.85, F1 0.90; exact set match 60/88.

| category | precision | recall | F1 | gold count |
|---|---|---|---|---|
| dataset_benchmark | 0.98 | 0.92 | 0.95 | 50 |
| evaluation | 0.91 | 0.87 | 0.89 | 46 |
| task_finetuning | 0.97 | 0.80 | 0.88 | 40 |
| analysis | 0.87 | 0.91 | 0.89 | 22 |
| pretraining_adaptation | 1.00 | 0.64 | 0.78 | 14 |
| survey_other | 1.00 | 0.83 | 0.91 | 6 |

- **Generative LLM flag:** 84/88 agree.
- **Language still not stated:** 1/88 in-scope papers.

Disagreements on scope:
- 2022.findings-emnlp.211: gold False, abstract True (Mitigating Covertly Unsafe Text within Natural Language Systems)
- 2024.findings-eacl.116: gold True, abstract False (CMA-R: Causal Mediation Analysis for Explaining Rumour Detection)
- 2109.06736: gold True, abstract False (Sequential Modelling with Applications to Music Recommendation, Fact-Checking, a)
- 2612.42043: gold False, abstract True (Hy3DUniverse: Benchmarking Coding Agents for 3D Creation)
