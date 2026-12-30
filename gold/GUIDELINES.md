# Annotation guidelines (gold set and Claude pass)

For each paper, decide from its text:

1. **in_scope** — `true` if, since it is a paper from 2020 or later, it does at least one of:
   pre-trains, adapts or fine-tunes a language model (any pretrained LM: BERT, mT5, XLM-R, GPT-style LLMs…) on data
   in some language; evaluates such a model on some language; creates a dataset, corpus or benchmark for some language.
   Otherwise `false` (e.g. pure linguistics, speech-only without an LM, theory, non-language data).
2. **languages** — every natural language the paper *studies*: used to train, fine-tune or evaluate the model, or
   the language of the dataset it creates. Use ISO 639-3 codes; use the macrolanguage code when the paper does
   (Arabic `ara`, Chinese `zho`, Persian `fas`, Malay `msa`, Swahili `swa`, Quechua `que`); use a specific code
   when the paper names a specific variety (Egyptian Arabic `arz`, Cantonese `yue`). English is `eng`.
   Give each language a role: `studied` (counts) or `mentioned` (named but not used; does not count).
   Programming languages and sign languages: sign languages count (use their ISO code); programming languages do not.
   For papers with very many languages (e.g. 100+), list them if the paper lists them; otherwise list what can be
   read off tables and set `many_languages: true`.
3. **language_not_stated** — `true` when the paper is in scope but never says which language its data is in.
   (Do not assume English. If English is clear from the data, e.g. a known English benchmark, record `eng` as studied.)
4. **categories** (one or more, only when in scope):
   - `pretraining_adaptation` — training from scratch or continued pre-training on the language, tokenizer extension
   - `task_finetuning` — instruction tuning or fine-tuning on a task in the language
   - `evaluation` — evaluating existing models on the language without creating a new dataset
   - `dataset_benchmark` — creating a corpus, annotated set or test set for the language
   - `analysis` — tokenisation, bias, interpretability, cross-lingual transfer analysis
   - `survey_other` — surveys, tools, position papers
5. **generative_llm** — `true` if a generative LLM (GPT, LLaMA, Mistral, Qwen, Gemma, Claude, T5-style text-to-text
   used generatively, etc.) is trained, fine-tuned or evaluated; `false` if only encoder models (BERT family) or none.
6. **evidence** — at most 40 words: where the decision comes from (section, table, dataset names).
7. **confidence** — `high`, `medium` or `low`.

Output: one JSON object per line:
`{"paper_id": "...", "in_scope": true, "languages": [{"code": "kaz", "name": "Kazakh", "role": "studied"}],
"language_not_stated": false, "many_languages": false, "categories": ["dataset_benchmark", "evaluation"],
"generative_llm": true, "evidence": "...", "confidence": "high"}`
