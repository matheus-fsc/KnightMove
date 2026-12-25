#!/bin/bash
# curva K x cota (medida) local: uma rodada por vez, MemoryMax 4G
cd /tmp/claude-1000/s/148765434146/scratchpad
PY=/home/math/Dev/KnightMove/venv/bin/python
roda(){ R=$1; Q=$2; I=$3; K=$4; M=$5; d=c${R}_$K; mkdir -p $d
  systemd-run --user --scope -q -p MemoryMax=4G $PY mede.py $d/lbx.log ./lbx $R $Q $I $K $M $d/x 2> $d/mede.txt
  echo "$(cat $d/mede.txt) | $(tail -1 $d/lbx.log)"; }
roda 8 20 10 100000 450000
roda 7 20 10 100000 450000
roda 7 20 10 300000 1350000
roda 8 20 10 300000 1350000
roda 7 20 10 1000000 4500000
roda 8 20 8 1000000 4500000
