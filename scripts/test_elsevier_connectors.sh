#!/usr/bin/env bash
set -euo pipefail
reviewflow-elsevier check-config
reviewflow-elsevier scopus-search \
  --query 'TITLE-ABS-KEY("all-solid-state battery" AND interface AND machine learning)' \
  --count 5 \
  --out runs/connectors/scopus_test.csv \
  --raw-json runs/connectors/scopus_test_raw.json
