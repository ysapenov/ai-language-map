# Pilot evaluation (provisional)

Abstract-only tags vs full-text gold labels, 100 papers. Provisional until the owner check of 20 gold papers is done.

- **In scope:** 95/100 agree (95%).
- **Studied languages, ISO 639-3:** precision 0.99, recall 0.48, F1 0.65; exact set match 51/84.
- **Studied languages, map language:** precision 0.99, recall 0.49, F1 0.65; exact set match 52/84.
- **Categories:** precision 0.95, recall 0.83, F1 0.89; exact set match 56/84.

| category | precision | recall | F1 | gold count |
|---|---|---|---|---|
| dataset_benchmark | 1.00 | 0.90 | 0.95 | 49 |
| evaluation | 0.91 | 0.87 | 0.89 | 45 |
| task_finetuning | 0.96 | 0.73 | 0.83 | 37 |
| analysis | 0.87 | 0.91 | 0.89 | 22 |
| pretraining_adaptation | 1.00 | 0.64 | 0.78 | 14 |
| survey_other | 1.00 | 0.80 | 0.89 | 5 |

- **Generative LLM flag:** 81/84 agree.
- **Language not stated in abstract:** 14/84 in-scope papers (the full text was needed to find the language).

## Disagreements on scope
- 2022.computel-1.14: gold True, abstract False (Using Speech and NLP Resources to build an iCALL platform for a minority languag)
- 2022.findings-emnlp.211: gold False, abstract True (Mitigating Covertly Unsafe Text within Natural Language Systems)
- 2024.findings-eacl.116: gold True, abstract False (CMA-R: Causal Mediation Analysis for Explaining Rumour Detection)
- 2109.06736: gold True, abstract False (Sequential Modelling with Applications to Music Recommendation, Fact-Checking, a)
- 2612.42043: gold False, abstract True (Hy3DUniverse: Benchmarking Coding Agents for 3D Creation)
