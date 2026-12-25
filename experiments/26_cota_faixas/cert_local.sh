#!/bin/bash
# certifica as rodadas locais (uma por vez, MemoryMax 4G), reaproveitando o x ja medido
cd /tmp/claude-1000/s/148765434146/scratchpad
PY=/home/math/Dev/KnightMove/venv/bin/python
for d in c7_100000 c7_300000 c7_1000000 c8_100000 c8_300000 c8_1000000 d6c d6; do
  [ -d $d ] || continue
  R=${d:1:1}; [ $d = d6c ] || [ $d = d6 ] && R=6
  pre=$(ls $d/*_x.bin | sed 's/_x.bin$//'); rot=$(basename $pre)
  mkdir -p $d/out; cp $d/*lbx*.log $d/out/${rot}_lbx.txt 2>/dev/null || cp $d/lbx.log $d/out/${rot}_lbx.txt
  Q=$(awk '/quente/{print $2}' ${pre}_meta.txt); I=$(( ($(awk '/n_final/{print $2}' ${pre}_meta.txt) - Q)/2 ))
  K=$(awk '$1=="K"{print $2}' ${pre}_meta.txt); M=$(awk '$1=="M"{print $2}' ${pre}_meta.txt)
  GUARDA_CERT=0 systemd-run --user --scope -q -p MemoryMax=4G $PY src_t/pipeline.py src_t $d $d/out $R $Q $I $K $M $rot > $d/out/pipeline_stdout.txt 2>&1
  echo "$d: $(grep -h 'certificado:' $d/out/*_pipeline.txt | tail -1) | $(grep -h RESULT $d/out/${rot}_alcanca.txt $d/out/${rot}_confere_passeio.txt 2>/dev/null | tr '\n' ' ')"
done
