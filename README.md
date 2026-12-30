# AI Language Map

An open, regularly updated world map of language-model research by language.

For every country the map shows how many research papers since 2020 study its state language with language models — training or evaluating a model on that language, or building a dataset or benchmark for it. Clicking a country lists the papers by publication date, broken down by category, with a month-by-month trend.

> Status: stages 1–4 done. 156,815 papers since 2020: 76,993 from the ACL Anthology and 79,822 arXiv `cs.CL` preprints with no Anthology version (32,625 preprints matched to Anthology papers are counted once). A gold set of 100 papers was labelled from full text, and a pilot tagged 500 papers from their abstracts ([provisional results](gold/pilot_eval.md)). Abstracts are precise but often leave out the languages of multilingual papers; a second pass over full-text excerpts raised language recall from 0.48 to 0.96.

## Why

NLP research is concentrated on a handful of languages. Earlier work measured this once ([Joshi et al., 2020](https://arxiv.org/abs/2004.09095)), regionally (e.g. African, European or Sino-Tibetan surveys), or as a composite readiness index ([EQUATE, 2026](https://www.equate-index.ai/)). There is no global, paper-level map that links each language to the actual papers and is refreshed over time. This project builds one, together with a language-tagging method whose accuracy is measured on a hand-checked sample.

## What counts

- **Papers:** ACL Anthology and arXiv `cs.CL`, from 2020 on (OpenAlex later). A preprint that has an Anthology version counts once, as the Anthology paper.
- **A paper counts for a language** if a language model (any pretrained LM, from BERT to GPT-style LLMs) is trained, fine-tuned or evaluated on that language, or the paper creates a dataset or benchmark for it. A passing mention does not count. Multilingual papers count for each of their languages. The site will offer a "generative LLMs only" filter.
- **Categories:** pre-training & adaptation · task fine-tuning · model evaluation · dataset or benchmark · analysis · survey & other. Counts are kept per language and per category.
- **Country → language:** one state language per country, the one with most speakers when there are several; English only where there is no other (e.g. Kazakhstan → Kazakh, India → Hindi). Varieties roll up to their macrolanguage on the map (Egyptian, Moroccan Arabic → Arabic). See [`data/reference/country_main_language.csv`](data/reference/country_main_language.csv).
- **Dates:** every paper has a `pub_date` and a `date_type` saying where the date came from (see [methodology](docs/methodology.md#dates)).

## How it works

1. **Collect** paper metadata (title, abstract, date, link) into DuckDB.
2. **Pre-tag** with a dictionary of language names and alternative names (Glottolog, LinguaMeta).
3. **Tag** the remaining cases with Claude, in batches of abstracts written to `batches/` and answered as JSONL (no API pipeline).
4. **Validate** against a gold set of 100 papers (20 checked by hand) and a public benchmark ([Gagnier & Kirubakaran, EACL 2026 SRW](https://aclanthology.org/2026.eacl-srw.26.pdf)).
5. **Publish** a static site (Observable Framework + MapLibre) on GitHub Pages.

## Plan

| Stage | Work | Output |
| --- | --- | --- |
| 0 ✓ | Repository skeleton, licences, plan | This README |
| 1 ✓ | Load ACL Anthology, reference data (LinguaMeta, Glottolog), country → state language table, star schema | `dim_paper`, `dim_language`, `dim_country`, `dim_category`, `dim_date` |
| 2 ✓ | arXiv `cs.CL`, preprint ↔ Anthology matching, dates from paper text and event dates, dictionary tagging | `paper_language_candidate`, draft counts |
| 3 ✓ | Gold set of 100 papers (20 checked by the owner) | `gold/` |
| 4 ✓ | Pilot tagging of 500 papers, accuracy report | [`gold/pilot_eval.md`](gold/pilot_eval.md) |
| 5 | Tag the full corpus: abstract pass, then a full-text pass for papers whose abstract doesn't name the languages | `fact_paper_language` |
| 6 (skeleton) | Site: country heatmap with hover details, country page with papers and monthly trend ([spec](docs/site.md)) | MVP on GitHub Pages |
| 7 | Write-up | README, method page |
| 8+ | OpenAlex, time slider, monthly refresh, dataset release | Full version |

## Data model

A small star schema in DuckDB (`pipeline/build_model.py`):

- `fact_paper_language` — one row per paper × language × category, with `role` (studied / mentioned) and `label_source` (dictionary / claude / manual)
- `dim_paper` — title, venue, link, `pub_date`, `date_type` (committed as `data/processed/dim_paper.parquet`, without abstracts)
- `dim_language` — ISO 639-3, Glottocode, names, speakers, coordinates, `map_language` (macrolanguage used on the map)
- `dim_country` — one state language per country (the bridge from country to language)
- `dim_category` — the six categories
- `dim_date` — one row per month, so months without papers show as zero

Rebuild everything with `pipeline/run_all.sh` (needs `git`, `curl`, `pdftotext`, Python with `duckdb` and `wordfreq`).

## Background

The idea grew out of [mmPISA-bench](https://github.com/ysapenov/mmPisa-bench), a multilingual reasoning benchmark built from OECD PISA questions in 43 languages that asks whether LLMs reason equally well across languages. This map asks the related question for research itself: how evenly do studies of language models cover the world's languages?

## Data sources and reuse

- ACL Anthology metadata (materials from 2016 on under CC BY 4.0); arXiv metadata (CC0). The site links to papers and never redistributes PDFs.
- Language reference data: [Glottolog](https://glottolog.org/) (CC BY 4.0), [LinguaMeta](https://github.com/google-research/url-nlp/tree/main/linguameta) (CC BY 4.0, with per-source terms), [Unicode CLDR](https://cldr.unicode.org/).

## Licence

- Code: [MIT](LICENSE)
- Data produced by this project (language tags, categories, counts): [CC BY 4.0](LICENSE-DATA.md)
