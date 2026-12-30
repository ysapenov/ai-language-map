# Status and next steps

Updated: 2026-12-30 (stage 2)

## Done
- Stage 0: repository skeleton, licences (MIT code, CC BY 4.0 data), README, methodology.
- Stage 1:
  - 76,993 ACL Anthology papers from 2020 to 2026 (72,521 with abstracts) loaded into DuckDB from the Anthology's GitHub XML (aclanthology.org itself was not reachable from the build environment).
  - Every paper has `pub_date` and `date_type`: 76,113 proceedings month, 138 Anthology publication date, 742 year only (mostly TACL and other journals).
  - 7,511 languages (LinguaMeta + Glottolog coordinates), 8,484 language–country pairs.
  - `data/reference/country_main_language.csv`: 251 countries and territories. The owner reviewed the 48 flagged countries (8 changed, 40 kept); 13 overrides in total.
  - Star schema: `fact_paper_language` (empty), `dim_paper`, `dim_language`, `dim_country`, `dim_category` (6), `dim_date` (monthly).

- Stage 2:
  - arXiv `cs.CL` 2020–2026: 112,447 entries; 32,625 matched to Anthology papers by title, 79,822 added as arXiv-only papers. Total 156,815 papers.
  - Dates: 497 year-only Anthology papers dated from their first page, 5 from the volume title, 114 from STIL event dates; 126 remain year-only (journals that print no date).
  - Dictionary pass over all titles and abstracts: 43,918 language candidates in 26,989 papers, 377 languages; 21,143 of these papers also have a language-model or dataset keyword.
  - Hong Kong and Macao set to Chinese (owner's choice).
  - Known limits: English is under-counted (most English-only papers never name the language); a few alternative names can still be false hits. The Claude pass will settle both.

## Next (stage 3)
- Gold set of 100 papers, stratified by language resource level (Joshi classes) and by whether the dictionary found a language, labelled from full text: languages (ISO 639-3), role, categories. Store in `gold/gold.jsonl` with a short justification per label.
- Pick 20 of them for the owner to check.
- Write the batch format for the Claude pass (`batches/`), and a loader that validates answers into `fact_paper_language`.

## Waiting on the owner
- Check of 20 gold papers after stage 3 (~30–40 min).
