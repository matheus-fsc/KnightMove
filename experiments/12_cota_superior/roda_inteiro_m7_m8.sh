#!/usr/bin/env bash
# Exporta o w do cotasup (cópia cotasup_exportw) e certifica em inteiros (verifica_inteiro), m=7 e m=8, um de cada vez.
cd "$(dirname "$0")"
for spec in "7 80 0.640625 0.6875 0.640625 1e-8|7 41 44 41" "8 60 0.640625 0.6875 0.640625 1e-7|8 41 44 41"; do
  a=${spec%%|*}; b=${spec##*|}; set -- $a; m=$1
  echo "=== cotasup_exportw $a ($(date '+%F %T'))"
  WOUT=wtmp/w_m$m.bin python3 -I medir.py ./cotasup_exportw $a 2> stderr_exportw_m$m.txt; grep -v '^col' stderr_exportw_m$m.txt | tail -2
  echo "=== verifica_inteiro $b E=36 ($(date '+%F %T'))"
  python3 -I medir.py ./verifica_inteiro $b wtmp/w_m$m.bin 36
done
echo "=== fim $(date '+%F %T')"
