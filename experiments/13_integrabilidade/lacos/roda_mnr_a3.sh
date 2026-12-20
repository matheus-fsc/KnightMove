#!/bin/bash
cd "$(dirname "$0")"
PY=~/Dev/KnightMove/venv/bin/python
for n in 0.001 0.5 1 1.4142135623730951; do
  echo "=== MNR L=14 n=$n $(date +%T)"
  systemd-run --user --scope -q -p MemoryMax=6500M $PY -I espectro_mnr.py 14 $n --max_dim 6000 >> C_mnr_L14.log
done
for n in 0.001 0.5 1.4142135623730951; do
  echo "=== A3 cavalo h=5 n=$n $(date +%T)"
  systemd-run --user --scope -q -p MemoryMax=6500M $PY -I a3_cavalo.py cl5 $n 3 >> A3_cavalo_h5.log
done
echo "=== fim $(date +%T)"
