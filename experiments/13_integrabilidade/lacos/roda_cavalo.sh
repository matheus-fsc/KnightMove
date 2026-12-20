#!/bin/bash
# Teste C/A3 do cavalo, h=5, setor k=0 reflexão par, n ∈ {0,001; 0,5; 1; √2}, uma rodada por vez, MemoryMax 6,5G
cd "$(dirname "$0")"
for n in 0.001 0.5 1 1.4142135623730951; do
  echo "=== cavalo h=5 n=$n $(date +%T)"
  systemd-run --user --scope -q -p MemoryMax=6500M ~/Dev/KnightMove/venv/bin/python -I espectro_lacos.py cl5 $n --max_dim 13000
done
echo "=== fim $(date +%T)"
