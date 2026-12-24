"""Terceira origem de passeios para o B3: faixas sorteadas pelo sorteador EXATO do exp. 15, coladas por 2-troca.

O 8x8 e o 10x10 inteiros nao cabem no sorteador exato (exp. 15: 8x8 estimado, nao rodado). Faixas de
altura <= 6 cabem. O n x n e cortado em faixas horizontais de alturas h_1 + ... + h_k = n (cada faixa
h x n tem passeio uniforme exato) e as faixas sao coladas de cima para baixo por 2-troca: escolhe-se ao
acaso, entre TODAS as quadras (ab na faixa de cima, xy na de baixo, a~x, b~y), uma para trocar.
O resultado e passeio fechado do n x n, obtido sem flips. NAO e uniforme no n x n (so as faixas sao).

Uso: python gera_colagem.py amostrador n alturas(ex: 5,5) quantos semente saida.txt
"""
import os, random, subprocess, sys, tempfile

AM, n, alturas, Q, sem, saida = sys.argv[1], int(sys.argv[2]), list(map(int, sys.argv[3].split(","))), int(sys.argv[4]), int(sys.argv[5]), sys.argv[6]
assert sum(alturas) == n
rng = random.Random(sem)
MV = [(1, 2), (2, 1), (-1, 2), (-2, 1), (1, -2), (2, -1), (-1, -2), (-2, -1)]
adj = lambda a, b: (a[0] - b[0], a[1] - b[1]) in MV


def sorteia(h, qtd, s):
    d = tempfile.mkdtemp()
    a, e = os.path.join(d, "a.txt"), os.path.join(d, "e.txt")
    subprocess.run([AM, str(h), str(n), str(qtd), str(s), a, "-", e], check=True, capture_output=True)
    tab = {}
    for x in open(e):
        i, r1, c1, r2, c2 = map(int, x.split()); tab[i] = ((r1, c1), (r2, c2))
    out = []
    for x in open(a):
        m = int(x, 16); T = set()
        while m:
            b = m & -m; T.add(frozenset(tab[b.bit_length() - 1])); m ^= b
        out.append(T)
    return out


faixas = []
for j, h in enumerate(alturas):
    faixas.append(sorteia(h, Q, sem * 100 + j + 1))


def para_seq(T):
    nb = {}
    for e in T:
        a, b = tuple(e); nb.setdefault(a, []).append(b); nb.setdefault(b, []).append(a)
    assert len(nb) == n * n and all(len(v) == 2 for v in nb.values())
    s = [(0, 0)]; prev = None
    while True:
        c = s[-1]; nx = nb[c][0] if nb[c][0] != prev else nb[c][1]
        if nx == (0, 0): break
        prev = c; s.append(nx)
    assert len(s) == n * n, "nao e ciclo unico"
    return [r * n + c for r, c in s]


with open(saida, "w") as f:
    for i in range(Q):
        T = set(faixas[0][i]); topo = alturas[0]
        for j in range(1, len(alturas)):
            U = {frozenset((r + topo, c) for (r, c) in e) for e in faixas[j][i]}
            cima = [tuple(e) for e in T if max(v[0] for v in e) >= topo - 3]
            baixo = [tuple(e) for e in U if min(v[0] for v in e) <= topo + 2]
            quadras = []
            for (a, b) in cima:
                for (x, y) in baixo:
                    for (p, q) in ((a, b), (b, a)):
                        if adj(p, x) and adj(q, y):
                            quadras.append((p, q, x, y))
            p, q, x, y = rng.choice(quadras)
            T = (T | U) - {frozenset((p, q)), frozenset((x, y))} | {frozenset((p, x)), frozenset((q, y))}
            topo += alturas[j]
        f.write(" ".join(map(str, para_seq(T))) + "\n")
print(f"{n}x{n} faixas {alturas}: {Q} passeios", file=sys.stderr)
