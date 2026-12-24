#!/usr/bin/env python3
"""
pq_3xL.py -- funcao geradora racional exata de N(R x L) a partir da matriz de transferencia por coluna
(matriz_transf.c): sequencia exata em inteiros, Berlekamp-Massey sobre Q (Fraction), P/Q com
coeficientes inteiros, fatoracao de Q e raizes. Feito para R = 3 (matriz pequena).

Uso: PYTHONPATH=<pasta com sympy> python pq_3xL.py matriz_3.txt saidas_exp18_dir > pq_3xL.json
"""
import cmath
import glob
import json
import math
import os
import sys
from fractions import Fraction

import sympy as sp

arq, exp18 = sys.argv[1], sys.argv[2]
lin = open(arq).read().split("\n")
n, ini, fim, nnz = map(int, lin[0].split())
arestas = [tuple(map(int, l.split())) for l in lin[1:1 + nnz]]

M = 2 * n + 200
v = [0] * n
v[ini] = 1
a = []
for L in range(M + 1):
    a.append(v[fim])
    w = [0] * n
    for i, j, p in arestas:
        if v[i]:
            w[j] += v[i] * p
    v = w


def bm(s):
    C, B = [Fraction(1)], [Fraction(1)]
    Lg, m, b = 0, 1, Fraction(1)
    for k in range(len(s)):
        d = s[k] + sum(C[i] * s[k - i] for i in range(1, Lg + 1))
        if d == 0:
            m += 1
            continue
        T = C[:]
        coef = d / b
        C = C + [Fraction(0)] * max(0, len(B) + m - len(C))
        for i in range(len(B)):
            C[i + m] -= coef * B[i]
        if 2 * Lg <= k:
            Lg, B, b, m = k + 1 - Lg, T, d, 1
        else:
            m += 1
    return C[:Lg + 1], Lg


C, d = bm(a)
den = math.lcm(*[c.denominator for c in C])
Qc = [int(c * den) for c in C]
g = math.gcd(*Qc)
Qc = [c // g for c in Qc]
# P = (Q * A) mod x^d
Pc = [sum(Qc[i] * a[k - i] for i in range(0, min(k, d) + 1)) for k in range(d)]
# confere: Q*A tem coeficientes nulos de d ate M
ok = all(sum(Qc[i] * a[k - i] for i in range(d + 1)) == 0 for k in range(d, M + 1))
while Pc and Pc[-1] == 0:
    Pc.pop()

x = sp.symbols("x")
Q = sum(c * x**i for i, c in enumerate(Qc))
P = sum(c * x**i for i, c in enumerate(Pc))
G = sp.gcd(P, Q)
fat = sp.factor_list(Q)
# autovalores = inversos das raizes de Q = raizes do reciproco x^d Q(1/x)
rec = sp.Poly(sp.expand(x**d * Q.subs(x, 1 / x)), x)
raizes = [complex(r) for r in sp.Poly(rec, x).nroots(n=30, maxsteps=200)]
raizes.sort(key=lambda z: -abs(z))

# conferencia contra exp. 18 (3xL) e A070030 (3x10 = 16, 3x12 = 176)
conf = {}
for f in glob.glob(os.path.join(exp18, "saida_3x*.txt")):
    L = int(os.path.basename(f)[len("saida_3x"):-len(".txt")])
    N = [int(l.split()[1]) for l in open(f) if l.startswith("N ")][0]
    conf[L] = (N == a[L])

saida = {
    "n_estados_vivos": n, "arestas": nnz, "termos_usados": M + 1,
    "grau_Q": d, "Q_confere_ate_M": ok, "Q_coef": Qc, "P_coef": Pc, "gcd_P_Q": str(G),
    "Q_fatorado": [[str(f), e] for f, e in fat[1]], "Q_fator_constante": str(fat[0]),
    "autovalores_por_coluna": [{"re": z.real, "im": z.imag, "mod": abs(z), "arg_graus": math.degrees(cmath.phase(z))}
                               for z in raizes],
    "N_primeiros": {L: str(a[L]) for L in range(0, 41)},
    "confere_exp18": conf,
}
print(json.dumps(saida, indent=1))
