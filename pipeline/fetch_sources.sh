#!/usr/bin/env bash
# Fetch the source data into data/raw/ (ignored by git). Run from the repository root.
set -euo pipefail
RAW="$(pwd)/data/raw"
mkdir -p "$RAW/glottolog"

# ACL Anthology metadata (XML only), sparse shallow clone
if [ ! -d "$RAW/acl-anthology" ]; then
  git clone --depth 1 --filter=blob:none --sparse https://github.com/acl-org/acl-anthology "$RAW/acl-anthology"
  git -C "$RAW/acl-anthology" sparse-checkout set data/xml
else
  git -C "$RAW/acl-anthology" pull --depth 1
fi

# LinguaMeta (Google Research), sparse shallow clone
if [ ! -d "$RAW/url-nlp" ]; then
  git clone --depth 1 --filter=blob:none --sparse https://github.com/google-research/url-nlp "$RAW/url-nlp"
  git -C "$RAW/url-nlp" sparse-checkout set linguameta
fi

# Glottolog CLDF languages table
curl -sSfL -o "$RAW/glottolog/languages.csv" https://raw.githubusercontent.com/glottolog/glottolog-cldf/master/cldf/languages.csv
