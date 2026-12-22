#!/bin/bash
# Validação do cert_intNB (NB=10 e NB=9) em m=6,7: w de cotasup_omp m 60 Θ 1e-7; alvos λ_cert, λ(1+1e-6), λ(1+1e-3).
S=${S:-/tmp}
for c in '6 0.65625 0.671875 0.65625 42 43 42' '7 0.640625 0.6875 0.640625 41 44 41'; do
  set -- $c
  WOUT=$S/w$1.f32 ./cotasup_omp $1 60 $2 $3 $4 1e-7 2>/dev/null > $S/cot$1.log; tail -1 $S/cot$1.log
  L=$(grep -o 'lam_cert=[0-9.]*' $S/cot$1.log | cut -d= -f2)
  for e in 0 1e-6 1e-3; do
    a=$(python3 -c "from decimal import Decimal as D; print((D('$L')*(1+D('$e'))).quantize(D('1e-9')))")
    for b in cert_intNB cert_intNB9; do echo "== $b alvo $a (λ·(1+$e))"; ./$b $1 $5 $6 $7 $a $S/w$1.f32 | grep -v "passo linha"; done
  done
done
