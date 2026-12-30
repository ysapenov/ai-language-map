# AI Language Map

An open, regularly updated world map of language-model research by language.

For every country the map shows how many research papers since 2020 study its state language with language models — training or evaluating a model on that language, or building a dataset or benchmark for it. Clicking a country lists the papers by publication date, broken down by category, with a trend over time.

> Status: early setup (stage 0 of the plan below). Nothing is published yet.

## Why

NLP research is concentrated on a handful of languages. Earlier work measured this once ([Joshi et al., 2020](https://arxiv.org/abs/2004.09095)), regionally (e.g. African, European or Sino-Tibetan surveys), or as a composite readiness index ([EQUATE, 2026](https://www.equate-index.ai/)). There is no global, paper-level map that links each language to the actual papers and is refreshed over time. This project builds one, together with a language-tagging method whose accuracy is measured on a hand-checked sample.

## What counts

- **Papers:** ACL Anthology and arXiv `cs.CL`, from 2020 on (OpenAlex later).
- **A paper counts for a language** if a language model is trained, fine-tuned or evaluated on that language, or the paper creates a dataset or benchmark for it. A passing mention does not count. Multilingual papers count for each of their languages.
- **Categories:** training & adaptation · model evaluation · dataset or benchmark · analysis · other. Counts are kept per language and per category.
- **Country → language:** one main language per country — its state language; English only where there is no other state language (e.g. Kazakhstan → Kazakh, India → Hindi). See `data/reference/country_main_language.csv` (coming in stage 1).

## How it works

1. **Collect** paper metadata (title, abstract, date, link) into DuckDB.
2. **Pre-tag** with a dictionary of language names and alternative names (Glottolog, LinguaMeta).
3. **Tag** the remaining cases with Claude, in batches of abstracts written to `batches/` and answered as JSONL (no API pipeline).
4. **Validate** against a gold set of 200 papers (50 checked by hand) and a public benchmark ([Gagnier & Kirubakaran, EACL 2026 SRW](https://aclanthology.org/2026.eacl-srw.26.pdf)).
5. **Publish** a static site (Observable Framework + MapLibre) on GitHub Pages.

## Plan

| Stage | Work | Output |
| --- | --- | --- |
| 0 | Repository skeleton, licences, plan | This README |
| 1 | Load ACL Anthology, reference data (LinguaMeta, Glottolog), country → main language table | `papers`, `languages`, `country_main_language.csv` |
| 2 | arXiv `cs.CL`, filter, dictionary tagging | First counts per language |
| 3 | Gold set of 200 papers | `gold/` |
| 4 | Pilot tagging of 500 papers, accuracy report | Accuracy table |
| 5 | Tag the full corpus | `paper_language` |
| 6 | Site: country heatmap, country page with papers and trend | MVP on GitHub Pages |
| 7 | Write-up | README, method page |
| 8+ | OpenAlex, time slider, monthly refresh, dataset release | Full version |

## Data sources and reuse

- ACL Anthology metadata (materials from 2016 on under CC BY 4.0); arXiv metadata (CC0). The site links to papers and never redistributes PDFs.
- Language reference data: [Glottolog](https://glottolog.org/) (CC BY 4.0), [LinguaMeta](https://github.com/google-research/url-nlp/tree/main/linguameta) (CC BY 4.0, with per-source terms), [Unicode CLDR](https://cldr.unicode.org/).

## Licence

- Code: [MIT](LICENSE)
- Data produced by this project (language tags, categories, counts): [CC BY 4.0](LICENSE-DATA.md)
