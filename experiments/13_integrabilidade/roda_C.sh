#!/usr/bin/env bash
# Teste C: mesma rotina (espectro.py) para controles e cavalo, um de cada vez.
cd "$(dirname "$0")"; PY=~/Dev/KnightMove/venv/bin/python
for a in "q14.bin 14 1 1" "q16.bin 16 1 1" "t9.bin 9 1 1" "t10.bin 10 1 1" "c5.bin 5 2 1" "c5.bin 5 2 2"; do
  echo "=== $a $(date '+%T')"; $PY -I espectro.py $a
done
echo "=== fim $(date '+%T')"
