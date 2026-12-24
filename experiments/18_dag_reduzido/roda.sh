#!/bin/sh
# roda.sh R L [passo] -- roda dag.c em pedacos (cada pedaco ~1 min no maximo para R = 6)
# binario e pontos de verificacao no scratchpad; saida CAM/N em $S/saida_RxL.txt
set -e
S=${S:-/tmp/claude-1000/s/148765434146/scratchpad/dag}
R=$1; L=$2; P=${3:-8}
D=$S/d${R}x${L}; mkdir -p $D
OUT=$S/saida_${R}x${L}.txt; : > $OUT
j=0; while [ $j -lt $L ]; do k=$((j + P)); [ $k -gt $L ] && k=$L
  $S/dag $R $L frente $D $j $k 2>>$S/log_${R}x${L}.txt; j=$k; done
j=$L; while [ $j -gt 0 ]; do k=$((j - P)); [ $k -lt 0 ] && k=0
  $S/dag $R $L tras $D $j $k >>$OUT 2>>$S/log_${R}x${L}.txt; j=$k; done
rm -rf $D
grep '^N' $OUT
