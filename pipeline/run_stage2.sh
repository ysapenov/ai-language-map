#!/usr/bin/env bash
# Stage 2 (dictionary pass). Run after run_stage1.sh, from the repository root.
set -euo pipefail
DB=data/raw/ai_language_map.duckdb
python pipeline/dictionary_tag.py "$DB" data/raw/url-nlp/linguameta .
