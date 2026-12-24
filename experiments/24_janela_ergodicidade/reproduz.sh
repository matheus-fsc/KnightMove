#!/bin/bash
# reproduz.sh -- refaz B1, B2 e B3 do zero. Uso: ./reproduz.sh dir_de_trabalho
# Os binarios e os passeios ficam no dir_de_trabalho (nao versionados; sao regeneraveis com as sementes abaixo).
set -e
AQUI=$(cd "$(dirname "$0")" && pwd); W=$1; mkdir -p "$W/b" "$W/b3"; PY=${PY:-$AQUI/../../venv/bin/python}
cd "$W"
gcc -O3 -march=native -o gdnc "$AQUI/gerador_dnc.c"
gcc -O3 -march=native -o wd "$AQUI/warnsdorff.c"
gcc -O3 -march=native -o jan "$AQUI/janela.c"
gcc -O3 -march=native -o colar "$AQUI/colar.c"
gcc -O3 -march=native -o rec "$AQUI/recozimento.c" -lm
gcc -O3 -march=native -o amostrador "$AQUI/../15_amostrador_exato/amostrador.c" -lm

# um passeio DnC por semente: roda ate K = 10 tours distintos e guarda o ultimo
dnc() { n=$1; q=$2; s0=$3; out=$4; rm -f "$out"; t=$(mktemp)
  for ((i=0;i<q;i++)); do rm -f "$t"; TOURS_SAIDA=$t ./gdnc $n 10 $((s0+i)) 20 dnc >/dev/null; tail -1 "$t" >> "$out"; done; rm -f "$t"; }

# controles e passeios pequenos
./wd 5 6 8 1 w_5x6.txt; ./wd 6 6 20 1 w_6x6.txt; ./wd 8 8 20 1 w_8x8.txt
./jan 6 6 0 0 6 6 w_6x6.txt 1      # tem de dar 9862 estados, 1 componente
./jan 5 6 0 0 5 6 w_5x6.txt 1      # tem de dar 8 estados, 2 componentes

# B1 + B2: 300 bordas por caso (150 DnC + 150 Warnsdorff)
for n in 12 16; do dnc $n 150 1000 b/dnc_$n.txt; ./wd $n $n 150 5000 b/wd_$n.txt; cat b/dnc_$n.txt b/wd_$n.txt > b/b1_$n.txt; done
$PY "$AQUI/roda_janelas.py" "$W" "$W/b" "$W/b/janelas.json"
$PY "$AQUI/exporta_casos.py" "$W" "$W/b" 1 "$W/b/casos_t1.json"

# B3: tres origens sem flips
cd b3
dnc 8 1000 20000 dnc_8.txt; dnc 10 667 30000 dnc_10.txt; dnc 12 167 40000 dnc_12.txt; dnc 14 167 50000 dnc_14.txt
../wd 8 8 1000 60000 wd_8.txt; ../wd 10 10 667 70000 wd_10.txt; ../wd 12 12 167 80000 wd_12.txt; ../wd 14 14 167 90000 wd_14.txt
../wd 8 8 2 999999 T0w_8.txt; ../wd 10 10 2 999999 T0w_10.txt
$PY "$AQUI/gera_colagem.py" ../amostrador 10 5,5 666 10 col_10.txt
$PY "$AQUI/gera_colagem.py" ../amostrador 12 6,6 166 12 col_12.txt
$PY "$AQUI/gera_colagem.py" ../amostrador 14 3,5,6 166 14 col_14.txt
$PY "$AQUI/alvo_L.py" 12 ../w_6x6.txt alvoL12.txt; $PY "$AQUI/alvo_L.py" 14 ../w_8x8.txt alvoL14.txt
cp ../w_5x6.txt .
$PY "$AQUI/roda_b3.py" "$W" . b3.json
