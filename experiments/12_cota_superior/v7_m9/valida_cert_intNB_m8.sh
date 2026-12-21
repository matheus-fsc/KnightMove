#!/bin/bash
# m=8 (Θ das linhas m=7,8 da nota): w de cotasup_omp 8 60 Θ 1e-7; cert_intNB (NB=10) e cert_dbl nos alvos λ_cert, λ(1+1e-6), λ(1+1e-3).
S=${S:-/tmp}
WOUT=$S/w8.f32 ./cotasup_omp 8 60 0.640625 0.6875 0.640625 1e-7 2>/dev/null > $S/cot8.log; tail -1 $S/cot8.log
L=$(grep -o 'lam_cert=[0-9.]*' $S/cot8.log | cut -d= -f2)
./cert_dbl 8 41 44 41 $L $S/w8.f32 | grep -v "passo linha"
for e in 0 1e-6 1e-3; do
  a=$(python3 -c "from decimal import Decimal as D; print((D('$L')*(1+D('$e'))).quantize(D('1e-9')))")
  echo "== cert_intNB alvo $a (λ·(1+$e))"; ./cert_intNB 8 41 44 41 $a $S/w8.f32 | grep -v "passo linha"
done
echo "== cert_int64 (K=30) alvo λ·(1+1e-3), para comparação"; a=$(python3 -c "from decimal import Decimal as D; print((D('$L')*(1+D('1e-3'))).quantize(D('1e-9')))"); ./cert_int64 8 41 44 41 $a $S/w8.f32 | grep -v "passo linha"
