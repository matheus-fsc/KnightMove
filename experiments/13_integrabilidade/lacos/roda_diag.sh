#!/bin/bash
# item 2: espera a rodada MNR/A3 acabar (uma coisa por vez) e roda o MNR diagonal L=14
cd "$(dirname "$0")"
until grep -q "=== fim" roda_mnr_a3.log; do sleep 30; done
for n in 0.001 0.5 1 1.4142135623730951; do
  echo "=== MNR diagonal L=14 n=$n $(date +%T)"
  systemd-run --user --scope -q -p MemoryMax=6500M ~/Dev/KnightMove/venv/bin/python -I espectro_mnr_diag.py 14 $n --max_dim 11000 >> C_mnr_diag_L14.log
done
echo "=== fim $(date +%T)"
