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

## Next (stage 2)
- arXiv `cs.CL` metadata from 2020 (check that export.arxiv.org is reachable; otherwise ask the owner to allow it).
- Match arXiv preprints to Anthology papers by title to avoid double counting.
- Dictionary tagging over titles and abstracts; first draft counts per language.
- Try to fill `paper_text` dates for `year_only` journal papers.

- Site spec written: `docs/site.md` (hover tooltip with country, language, paper count, categories, latest month).

## Waiting on the owner
- Check of 20 gold papers after stage 3 (~30–40 min).
