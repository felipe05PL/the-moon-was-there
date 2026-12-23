#!/bin/bash
# Convert a researcher's batch, compute its dates and draw the review sheet (same steps as post_neon.sh, for one batch).
cd "$(dirname "$0")/.."; b=$1; P=.venv/bin/python
$P -m agentes.convertir "$b" 2>&1 | cut -c1-330
I=$(grep -l "\"source_batch\": \"$b\"" casos/borradores/*.json | xargs -n1 basename | sed 's/.json//')
for i in $I; do $P -m motor.fechar $i 2>&1 | cut -c1-300 & done; wait
$P -m agentes.hoja_revision "agentes/neon/hojas/$b.jpg" $I 2>&1 | tail -1
