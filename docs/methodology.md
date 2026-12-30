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

| `date_type` | Source | `pub_date` | Papers |
| --- | --- | --- | --- |
| `proceedings_month` | Month of the proceedings or journal issue (Anthology metadata or the volume title) | First day of that month | 76,118 |
| `anthology_publication` | Date the volume was published in the Anthology (same year) | That date | 138 |
| `paper_text` | Date printed on the paper's first page, e.g. TACL "Published 1/2024" | First day of that month | 497 |
| `event` | Dates of the conference, from [`event_dates.csv`](../data/reference/event_dates.csv) with sources (STIL 2023, 2024) | First day of the event | 114 |
| `arxiv_submission` | arXiv preprints with no Anthology version: first submission date (v1) | That date | 79,822 |
| `journal_publication` | Journal papers listed with a year only: publication date from OpenAlex (by DOI or exact title), when it names a real month | first of that month | 83 |
| `issue_estimate` | Estimate for TAL issues, which carry no month in the Anthology, OpenAlex or Semantic Scholar: issue n of N that year → month 12·n/N (April, August, December for 3 issues) | first of that month | 43 |

Charts are by month, and every paper has a month (owner's rule). `issue_estimate` is the only estimated type; the site can show it as such.

## Sources and de-duplication

- ACL Anthology metadata from the Anthology's GitHub XML; first pages of year-only papers from aclanthology.org (only the date line is used; PDFs are not kept).
- arXiv `cs.CL` metadata (CC0) through the arXiv query API, month by month. A preprint whose normalised title equals an Anthology paper's title (Anthology paper not more than a year older) is the same paper: 32,625 matches. It is counted once, as the Anthology paper; the match table is `data/processed/arxiv_acl_match.parquet`.

## Tagging

1. Dictionary pass over title and abstract: language names, alternative names and endonyms from Glottolog and LinguaMeta, with word boundaries; ambiguous names only together with the word "language".
2. Claude pass over the remaining and ambiguous papers, done in Claude sessions on JSONL batches in `batches/` (no API pipeline). Output per paper: ISO 639-3 codes, role (studied / mentioned), categories.
3. Normalisation to ISO 639-3 and Glottocode.

## Validation

- Gold set of 100 papers, stratified by resource level, labelled from full text; 20 checked by hand by the project owner, who agreed with all 20 (Dec 30, 2026). With 100 papers the accuracy estimate is rough (about ±0.1).
- Public benchmark: 431 papers, 62 languages (Gagnier & Kirubakaran, EACL 2026 SRW).
- Metrics: exact match, Jaccard, micro/macro F1, also by resource class (Joshi et al., 2020).
- Pilot (stage 4, provisional until the owner check): abstract-only tags against the full-text gold set agree on scope for 95 of 100 papers. Studied languages have precision 0.99 but recall 0.48, because abstracts of multilingual papers say "N languages" without listing them and English is often left implicit. Categories reach F1 0.89. So the full run tags abstracts first and sends papers marked `language_not_stated` or `many_languages`, or whose abstract says "multilingual", "cross-lingual" or "languages" (69% of in-scope pilot papers), to a second pass over an excerpt of the full text. With that pass, language recall on the gold set rose to 0.96 at precision 1.00 (gold and second pass were both made by Claude from the same text; the owner's check of 20 gold papers found no errors).
- Edge cases: speech-only papers count (owner's decision, Dec 30, 2026) on the same terms as text papers, see `gold/GUIDELINES.md`; dataset papers without a pretrained LM are in scope; all languages in a pre-training mix count as studied; Arabic and Chinese varieties fold into one map language. 10 pilot papers and 3 gold papers were relabelled for the speech rule (field `relabel`).

## Data model

See the README. Fact table `fact_paper_language` at paper × language × category grain; dimensions `dim_paper`, `dim_language`, `dim_country`, `dim_category`, `dim_date` (monthly).


## Papers per million speakers

The map's second view divides a country's paper count by the estimated number of speakers of its state language worldwide (LinguaMeta `estimated_number_of_speakers`, in millions). It measures research relative to the size of the language community. Languages with very few speakers would get high values from one or two papers (Manx: 2 papers, 1,176 per million), so the rate is shown only for languages with at least 10 papers (owner's rule, Dec 30, 2026); the others are grey in this view and blank in the CSV. Languages without a speaker estimate are shown grey in this view.

## Resources without a model (owner's rule, Dec 30, 2026)

A paper that builds a resource but trains or evaluates no language model counts only if the resource is made for processing text or speech by computers (corpus, dataset, benchmark, lexicon, treebank, speech dataset for NLP or speech technology). Databases for linguistic or historical study, brain, eye-tracking or other physiological recordings, psycholinguistic norms and teaching materials do not count. All 2,474 in-scope papers whose only categories were dataset, analysis or survey and that use no generative LLM were re-checked from their abstracts against this rule (`batches/review/`); 136 were removed (3 by the owner, 133 by the check), listed in `batches/exclusions/resource_rule.jsonl`. Sign-language papers stay off the map; how to show them is an open question.

The same change fixed a bug: papers that Claude had judged out of scope still reached the map through the keyword dictionary. Every paper Claude has judged is now kept off the dictionary fallback (table `claude_tagged`).
