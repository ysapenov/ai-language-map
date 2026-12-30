#!/usr/bin/env bash
# Stage 1: papers, reference data and the star schema. Run from the repository root.
set -euo pipefail
DB=data/raw/ai_language_map.duckdb
./pipeline/fetch_sources.sh
python pipeline/load_acl.py data/raw/acl-anthology "$DB"
python pipeline/build_reference.py data/raw/url-nlp/linguameta data/raw/glottolog/languages.csv "$DB" data/reference
python pipeline/build_model.py "$DB" .
