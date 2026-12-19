# Taxa de crescimento das faixas 6×n sem portas, a partir da saída de `./tmE 6 100`
# (colunas: h, n, ln N(6×n), N mod 2^64, estados). Evidência numérica, não teorema.
# uso: python3 -I lambda6.py lambda6_tmE_6_100.txt
import sys, math
rows = [l.split() for l in open(sys.argv[1]) if l.strip()]
lnN = {int(r[1]): float(r[2]) for r in rows if r[2] != '-inf'}
nmax = max(lnN)
for n in [20, 40, 60, 80, 90, nmax]:
    if n in lnN and n - 10 in lnN:
        s = (lnN[n] - lnN[n - 10]) / 10          # ln λ6 estimado por diferença de 10 colunas
        print(f"n={n:3d}: ln lambda6 ≈ {s:.9f}   lambda6^(1/6) ≈ {math.exp(s / 6):.6f}")
s = lnN[nmax] - lnN[nmax - 1]
print(f"diferença de 1 coluna em n={nmax}: lambda6^(1/6) ≈ {math.exp(s / 6):.6f}")
