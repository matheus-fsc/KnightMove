"""Alvo do B3 para 12x12 e 14x14: F = T_L - {q} + {ax, by}, com T_L do Lema 5 (certificado_L.json).

Um passeio T do n x n contem F  <=>  T = g(t) para algum passeio t de A = [0,m)^2  (ver README, B0).
Confere tambem: para um passeio t de A (lido de arquivo), g(t) e ciclo hamiltoniano e contem F.

Uso: python alvo_L.py n passeios_de_A.txt saida_alvo.txt
"""
import os, sys
RAIZ = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(RAIZ, "..", "06_invariante_Q", "tightness_inducao"))
import json
from verifica_L import des, monta  # noqa: E402

n = int(sys.argv[1]); m = n - 6
C = des(json.load(open(os.path.join(RAIZ, "..", "06_invariante_Q", "tightness_inducao", "certificado_L.json"))))
TL, q = monta(m, C)
E = lambda u, v: frozenset((u, v))
a, b, x, y = (0, m - 1), (2, m - 2), (1, m + 1), (3, m)
assert q == E(y, x) and q in TL
F = (TL - {q}) | {E(a, x), E(b, y)}
# conferencia com um passeio t de A
seq = list(map(int, open(sys.argv[2]).readline().split()))
assert len(seq) == m * m
t = {E(divmod(seq[i], m), divmod(seq[(i + 1) % len(seq)], m)) for i in range(len(seq))}
assert E(a, b) in t
g = (t ^ TL) ^ {E(a, b), q, E(a, x), E(b, y)}
nb = {}
for e in g:
    u, v = tuple(e); nb.setdefault(u, []).append(v); nb.setdefault(v, []).append(u)
assert len(nb) == n * n and all(len(z) == 2 for z in nb.values())
c, prev, k = (0, 0), None, 0
while True:
    nx = nb[c][0] if nb[c][0] != prev else nb[c][1]; prev, c, k = c, nx, k + 1
    if c == (0, 0): break
assert k == n * n and F <= g
with open(sys.argv[3], "w") as f:
    f.write(f"{len(F)}\n")
    for e in sorted(tuple(sorted(e)) for e in F):
        (r1, c1), (r2, c2) = e; f.write(f"{r1 * n + c1} {r2 * n + c2}\n")
print(f"n={n}: |T_L|={len(TL)}, |F|={len(F)}, g(t) conferido (hamiltoniano, contem F)", file=sys.stderr)
