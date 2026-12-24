#!/usr/bin/env python3
"""
autovalores.py -- autovalores de maior modulo da matriz de transferencia por coluna (estados vivos,
matriz_transf.c), em ponto flutuante (ARPACK, scipy.sparse.linalg.eigs).

Ressalva: sao autovalores de T, nao necessariamente raizes do Q minimo (um autovalor de T pode
sumir de P/Q por cancelamento, se o vetor ini ou fim nao o "enxerga"). O dominante, se simples e
visto pela sequencia, e a constante de crescimento por coluna.

Uso: python autovalores.py matriz.txt K > saida.json
"""
import cmath
import json
import math
import sys

import numpy as np
from scipy.sparse import csr_matrix
from scipy.sparse.linalg import eigs

arq, K = sys.argv[1], int(sys.argv[2])
with open(arq) as f:
    n, ini, fim, nnz = map(int, f.readline().split())
    D = np.loadtxt(f, dtype=np.int64).reshape(-1, 3)
T = csr_matrix((D[:, 2].astype(float), (D[:, 1], D[:, 0])), shape=(n, n))   # T[j, i]: de i para j
vals = eigs(T, k=K, which="LM", return_eigenvectors=False, tol=1e-12, maxiter=20000, ncv=max(2 * K + 1, 60))
vals = sorted(vals, key=lambda z: -abs(z))
print(json.dumps({"n": n, "nnz": nnz, "K": K, "autovalores": [
    {"re": z.real, "im": z.imag, "mod": abs(z), "arg_graus": math.degrees(cmath.phase(z))} for z in vals]}, indent=1))
