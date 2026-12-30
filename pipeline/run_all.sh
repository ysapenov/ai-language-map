#!/usr/bin/env bash
# Rebuild everything from the sources. Run from the repository root.
# Needs git, curl, pdftotext and Python with duckdb and wordfreq. Network: github.com,
# raw.githubusercontent.com, export.arxiv.org, aclanthology.org, api.openalex.org.
set -euo pipefail
DB=data/raw/ai_language_map.duckdb
./pipeline/fetch_sources.sh                                   # ACL XML, LinguaMeta, Glottolog
python pipeline/fetch_arxiv.py data/raw/arxiv 2020 "$(date +%Y)"  # arXiv cs.CL, resumable
python pipeline/load_acl.py data/raw/acl-anthology "$DB"
python pipeline/load_arxiv.py data/raw/arxiv "$DB"
python pipeline/fetch_arxiv.py data/raw/arxiv_lg 2020 "$(date +%Y)" 'cat:cs.LG+ANDNOT+cat:cs.CL'
python pipeline/fetch_arxiv.py data/raw/arxiv_ai 2020 "$(date +%Y)" 'cat:cs.AI+ANDNOT+cat:cs.CL'
python pipeline/load_arxiv_extra.py "$DB" data/raw/arxiv_lg data/raw/arxiv_ai   # pre-filtered cs.LG / cs.AI
python pipeline/fetch_openalex.py data/raw/openalex             # Interspeech + ICASSP from OpenAlex
python pipeline/load_openalex.py data/raw/openalex "$DB"
python pipeline/fill_paper_text_dates.py "$DB" data/raw/pdf_text
python pipeline/fill_issue_event_dates.py "$DB" data/reference/event_dates.csv
python pipeline/fill_journal_dates.py
python pipeline/build_reference.py data/raw/url-nlp/linguameta data/raw/glottolog/languages.csv "$DB" data/reference
python pipeline/build_model.py "$DB" .
python pipeline/dictionary_tag.py "$DB" data/raw/url-nlp/linguameta .
python pipeline/load_answers.py                               # Claude's labels from batches/answers
python pipeline/export_site.py                                # site/data: map, tables, KPIs
python pipeline/export_csv.py                                 # CSV downloads in site/data/csv
python pipeline/export_pipeline_stats.py                      # site/data/pipeline.json for the Method page
python pipeline/stamp_site.py                                 # new ?v= so browsers skip cached files
