# Methodology

## Inclusion rule

A paper published in 2020 or later counts for a language if it

- pre-trains, adapts or fine-tunes a language model on that language, or
- evaluates a language model on that language, or
- creates a dataset or benchmark for that language.

"Language model" means any pretrained language model, from BERT and mT5 to GPT-style generative LLMs. The site will offer a "generative LLMs only" filter.

A language that is only mentioned (related work, examples, future work) does not count. Papers that study many languages count for each of them; the site also offers a "5 languages or fewer" view so that massively multilingual benchmarks do not dominate small languages. Papers that name no language are recorded as "language not stated" rather than assigned to English.

## Categories

| Code | Category | Includes |
| --- | --- | --- |
| `pretraining_adaptation` | Pre-training and adaptation | Training from scratch or continued pre-training on the language, extending the tokenizer |
| `task_finetuning` | Task fine-tuning | Instruction tuning, fine-tuning on a specific task in the language |
| `evaluation` | Model evaluation | Evaluating existing models on the language without a new dataset |
| `dataset_benchmark` | Dataset or benchmark | Creating a corpus, annotation or test set for the language |
| `analysis` | Analysis | Tokenisation, bias, interpretability, cross-lingual transfer |
| `survey_other` | Survey and other | Surveys, tools, position papers |

A paper can have more than one category. Counts are kept per language and per category. Tasks such as machine translation, QA or safety will become a separate tag later, so that categories (what the paper does with the language) are not mixed with topics.

## Country → state language

One language per country:

1. Its state (official) language; when there are several, the one with the most speakers in that country (LinguaMeta / Unicode CLDR figures).
2. English only where the country has no other official language.
3. Overrides where the constitution names a state language that differs from the result of rule 1, or the source data is incomplete: [`data/reference/country_overrides.csv`](../data/reference/country_overrides.csv) (e.g. Kazakhstan → Kazakh, Kyrgyzstan → Kyrgyz).
4. Varieties roll up to their macrolanguage on the map (Egyptian, Moroccan Arabic → Arabic; Mandarin → Chinese). Indonesian is kept separate from Malay.

`needs_review` in [`country_main_language.csv`](../data/reference/country_main_language.csv) marks countries with several official languages or more recorded English speakers than speakers of the chosen language. The project owner reviewed all 48 such countries on 29 December 2026 ([`country_reviews.csv`](../data/reference/country_reviews.csv)): 8 were changed (Bolivia → Quechua, Central African Republic → Sango, Algeria → Kabyle, Fiji → Fijian, Comoros → Comorian, Mauritius → Mauritian Creole, French Polynesia → Tahitian, Timor-Leste → Tetum) and 40 kept.

Comorian varieties (Ngazidja, Ndzwani, Maore, Mwali) have no ISO macrolanguage code and are grouped as one "Comorian" in [`language_groups.csv`](../data/reference/language_groups.csv).

## Dates

Every paper has a `pub_date` (never empty) and a `date_type` that says where it came from. Sources, in order of preference:

| `date_type` | Source | `pub_date` |
| --- | --- | --- |
| `proceedings_month` | Month of the proceedings or journal issue in the Anthology metadata | First day of that month |
| `anthology_publication` | Date the volume was published in the Anthology (same year) | That date |
| `paper_text` | Date stated in the paper itself (planned, for journals such as TACL) | That date |
| `event` | Dates of the conference (planned, where the Anthology records them) | First day of the event |
| `year_only` | Only the year is known | 1 January of that year |

Charts are by month. `year_only` papers are counted in yearly totals and listed on country pages, and the monthly chart shows how many of them it leaves out. At stage 1: 76,113 `proceedings_month`, 138 `anthology_publication`, 742 `year_only` (mostly TACL and other journals, whose volumes carry no month).

## Tagging

1. Dictionary pass over title and abstract: language names, alternative names and endonyms from Glottolog and LinguaMeta, with word boundaries; ambiguous names only together with the word "language".
2. Claude pass over the remaining and ambiguous papers, done in Claude sessions on JSONL batches in `batches/` (no API pipeline). Output per paper: ISO 639-3 codes, role (studied / mentioned), categories.
3. Normalisation to ISO 639-3 and Glottocode.

## Validation

- Gold set of 100 papers, stratified by resource level, labelled from full text; 20 checked by hand by the project owner. With 100 papers the accuracy estimate is rough (about ±0.1).
- Public benchmark: 431 papers, 62 languages (Gagnier & Kirubakaran, EACL 2026 SRW).
- Metrics: exact match, Jaccard, micro/macro F1, also by resource class (Joshi et al., 2020).

## Data model

See the README. Fact table `fact_paper_language` at paper × language × category grain; dimensions `dim_paper`, `dim_language`, `dim_country`, `dim_category`, `dim_date` (monthly).
