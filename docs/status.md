# Status and next steps

Updated: 2026-12-30 (stage 5, second pass on the pilot)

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
  - Dates: 497 year-only Anthology papers dated from their first page, 5 from the volume title, 114 from STIL event dates; 126 remained year-only (journals that print no date); on Dec 30 these got a month too: 83 from OpenAlex publication dates, 43 TAL papers estimated from their issue number (`pipeline/fill_journal_dates.py`).
  - Dictionary pass over all titles and abstracts: 43,918 language candidates in 26,989 papers, 377 languages; 21,143 of these papers also have a language-model or dataset keyword.
  - Hong Kong and Macao set to Chinese (owner's choice).
  - Known limits: English is under-counted (most English-only papers never name the language); a few alternative names can still be false hits. The Claude pass will settle both.

- Stage 3:
  - Gold set: 100 papers (`gold/gold.jsonl`), stratified (high resource 30, low resource 30, multilingual 15, no language found 15, likely out of scope 10), labelled from full text with evidence per paper. 87 in scope.
  - `gold/owner_check.md`: 20 of them for the owner to check (all 4 low-confidence, 8 medium, 8 high).
  - Label format and rules: `gold/GUIDELINES.md`. Batch writer: `pipeline/make_batches.py`.

- Stage 4 (pilot):
  - 500 papers in 10 batches of 50 (the 100 gold papers plus 400 random in-scope ones), tagged from title and abstract by 5 Claude sessions in about 3–4 minutes each (100 papers per session).
  - `pipeline/load_answers.py` validates answers and loads them into `fact_paper_language` (564 rows). `pipeline/evaluate.py` writes `gold/pilot_eval.md`.
  - Results (provisional until the owner check): scope 95%, language precision 0.99, recall 0.48, category F1 0.89. Recall is low because abstracts of multilingual papers don't list their languages; 222 of 416 in-scope pilot papers had no stated language or many languages.
  - Historical languages (Latin, Ancient Greek, Gothic, Old Church Slavonic, Classical Armenian, Classical Chinese) are not in LinguaMeta and were skipped on load; add them from Glottolog in stage 5.

- Stage 5, second pass on the pilot:
  - Papers go to a second pass when the abstract pass marks `language_not_stated` or `many_languages`, or the abstract says "multilingual", "cross-lingual" or "languages": 287 of 416 in-scope pilot papers. That wider rule was chosen on the gold set; the flags alone would have capped language recall at about 0.83.
  - `pipeline/make_pass2.py` builds excerpts (first 10,000 characters plus up to 8,000 characters of later lines that name a language) from PDFs; texts and excerpts stay in `data/raw/` (not in git). 285 texts fetched; 2 arXiv PDFs returned 404.
  - 5 Claude sessions labelled them, about 58 papers each in about 4–5 minutes (about 5,000 tokens per paper, against about 2,000 per abstract). Answers in `batches/answers/pass2_*.jsonl`; a second-pass label replaces the abstract label on load (2,144 rows in `fact_paper_language`).
  - Results against the gold set (provisional): language recall from 0.48 to 0.96, precision 1.00, exact language set 74 of 84 papers; categories F1 0.89; scope 95%. The gold labels and the second pass were both made by Claude from the same paper text, so these numbers are likely optimistic until the owner check.
  - Still missing from `dim_language`: Latin, Ancient Greek, Gothic, Old Church Slavonic, Classical Armenian, Classical Chinese, Old Spanish, Middle French.

- Stage 6, site skeleton (on draft data): see `docs/site.md`. Checked by running both pages in jsdom (239 country shapes, tooltip, filters, Kazakhstan and US country pages); not yet looked at in a real browser.

- Stage 5, full run part 1 (non-English first, owner's choice): 16,423 papers whose dictionary hit names a non-English language, tagged from abstracts in 329 batches (`batches/answers/nonen_*.jsonl`): 14,740 in scope, 14,442 with a studied language. `fact_paper_language` now holds 46,378 rows, and the site shows these labels with categories. Second pass over full text: 664 papers with `language_not_stated` or `many_languages`; the wider rule from the pilot would add about 6,400 more.

## Next
- Turn on GitHub Pages (Settings → Pages → Source: GitHub Actions) to publish the site.
- Waits for the owner: check of 20 gold papers and an answer on the three edge cases, then the full run.
- Full run estimate: about 122,000 keyword-flagged papers; about 70% would need the second pass. That is roughly 250M tokens for abstracts and 400M for excerpts, so about 2,000 Claude sessions. Options: tag everything, or start with papers from 2024 on, or with papers where the dictionary found a non-English language.
- Add historical languages to `dim_language` from Glottolog.

- Owner check of 20 gold papers: 20 of 20 agree (Dec 30).
- Site: country table sorted by name, every column sortable.

## Waiting on the owner
- Edge cases (see methodology, Validation): speech-only models, dataset papers without an LM, languages in a pre-training mix.
- Full-run scope (see Next).
- Dec 30, 2026: arXiv cs.LG and cs.AI added (`pipeline/fetch_arxiv.py` with a category query, `pipeline/load_arxiv_extra.py`): 320,993 papers 2020–2026 not cross-listed in cs.CL; 57,526 pass the owner's pre-filter (language models / NLP terms, or a language name with language/text/speech/corpus/data); 54,043 added, the rest were already in the collection. The 843 whose dictionary hit names a non-English language were tagged from abstracts (`batches/answers/lgai_*.jsonl`), 581 in scope. Collection: 234,571 papers. Method page lists every source and what is taken from it; Limitations section added.
