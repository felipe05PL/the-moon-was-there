#!/bin/bash
# One polite queue: about 8 images a minute in total, lists in order of need.
cd "$(dirname "$0")/.."; for l in "savoy 1280" "r 1280" "ampl 330"; do set -- $l; .venv/bin/python catalogo/commons_lento.py datos/raw/commons_$1.tsv $2 > datos/raw/commons_$1.log 2>&1; done
