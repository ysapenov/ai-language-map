# Status and next steps

Updated: 2026-12-30

## Done
- Stage 0: repository skeleton, licences (MIT code, CC BY 4.0 data), README, methodology.
- Stage 1:
  - 76,993 ACL Anthology papers from 2020 to 2026 (72,521 with abstracts) loaded into DuckDB from the Anthology's GitHub XML (aclanthology.org itself was not reachable from the build environment).
  - Every paper has `pub_date` and `date_type`: 76,113 proceedings month, 138 Anthology publication date, 742 year only (mostly TACL and other journals).
  - 7,511 languages (LinguaMeta + Glottolog coordinates), 8,484 language–country pairs.
  - `data/reference/country_main_language.csv`: 251 countries and territories. The owner reviewed the 48 flagged countries (8 changed, 40 kept); 13 overrides in total.
  - Star schema: `fact_paper_language` (empty), `dim_paper`, `dim_language`, `dim_country`, `dim_category` (6), `dim_date` (monthly).

## Stage 2 (in progress)
- Dictionary pass over ACL titles and abstracts (`pipeline/dictionary_tag.py`): 27,642 language candidates in 16,950 papers, 333 languages. 12,991 of these papers also have a language-model or dataset keyword; 10,373 name a language other than English. Outputs: `data/processed/paper_language_candidate.parquet`, `paper_scope.parquet`, `draft_counts_by_language.csv`, `draft_counts_by_country.csv`.
- Known limits: English is under-counted (most English-only papers never name the language); a few alternative names can still be false hits. The Claude pass will settle both.
- arXiv: `export.arxiv.org` is blocked by the build environment's network settings (also `aclanthology.org`, `api.openalex.org`, `api.semanticscholar.org`). The owner needs to allow it for arXiv to be added.
- Hong Kong and Macao currently map to English/Portuguese because the source lists Chinese as official only in Taiwan; to check with the owner.

## Next
- When arXiv is reachable: `cs.CL` metadata from 2020, match preprints to Anthology papers by title, dictionary pass over arXiv.
- Try to fill `paper_text` dates for `year_only` journal papers (needs paper PDFs; aclanthology.org is blocked).
- Stage 3: gold set of 100 papers, stratified by language resource level, drawn from `paper_language_candidate` plus papers with no candidate.

- Site spec written: `docs/site.md` (hover tooltip with country, language, paper count, categories, latest month).

## Waiting on the owner
- Check of 20 gold papers after stage 3 (~30–40 min).
