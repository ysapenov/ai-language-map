# Methodology (draft)

## Inclusion rule

A paper published in 2020 or later counts for a language if it

- trains, fine-tunes or adapts a language model on that language, or
- evaluates a language model on that language, or
- creates a dataset or benchmark for that language.

A language that is only mentioned (related work, examples, future work) does not count. Papers that study many languages count for each of them; the site also offers a "5 languages or fewer" view so that massively multilingual benchmarks do not dominate small languages.

Papers that name no language are recorded as "language not stated" rather than assigned to English.

## Categories

| Category | Includes |
| --- | --- |
| `training` | Pre-training, fine-tuning, adaptation of a model to the language |
| `evaluation` | Evaluating existing models on the language |
| `dataset` | New corpus, annotated set or benchmark |
| `analysis` | Tokenisation, bias, interpretability, how models represent the language |
| `other` | Anything else where the language is studied |

A paper can have more than one category. Counts are kept per language and per category.

## Country → main language

One language per country: its state language. Where a country has several, the one with the most speakers is used; English is used only where there is no other state language. Choices for countries with several co-official languages are listed with a reason in `data/reference/country_main_language.csv`.

## Tagging

1. Dictionary pass over title and abstract: language names, alternative names and endonyms from Glottolog and LinguaMeta, with word boundaries; ambiguous names only together with the word "language".
2. Claude pass over the remaining and ambiguous papers, done in Claude sessions on JSONL batches in `batches/` (no API pipeline). Output per paper: ISO 639-3 codes, role (studied / mentioned), categories.
3. Normalisation to ISO 639-3 and Glottocode.

## Validation

- Gold set of 200 papers, stratified by resource level; 50 checked by hand by the project owner.
- Public benchmark: 431 papers, 62 languages (Gagnier & Kirubakaran, EACL 2026 SRW).
- Metrics: exact match, Jaccard, micro/macro F1, also by resource class (Joshi et al., 2020).
