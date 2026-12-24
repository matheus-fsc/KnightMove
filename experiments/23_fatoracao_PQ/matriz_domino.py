"""Matriz de transferencia por coluna dos ladrilhamentos por domino da faixa m x L (controle positivo).

Estado = mascara de m bits das casas da coluna atual ja cobertas por dominos horizontais vindos da
coluna anterior. N(m x L) = (T^L)[0, 0]. Grava no formato lido por bm_mod.c:
  "n ini fim nnz" e depois nnz linhas "i j w" (de i para j em uma coluna).
Uso: python matriz_domino.py m saida.txt
"""
import sys

m = int(sys.argv[1])
saida = sys.argv[2]


def transicoes(s):
    """Preenche a coluna com mascara s ja ocupada; devolve as mascaras da proxima coluna."""
    res = []

    def rec(i, s, prox):
        if i == m:
            res.append(prox)
            return
        if s >> i & 1:
            rec(i + 1, s, prox)
            return
        rec(i + 1, s, prox | (1 << i))                      # horizontal
        if i + 1 < m and not (s >> (i + 1) & 1):
            rec(i + 2, s, prox)                             # vertical
    rec(0, s, 0)
    return res


# estados alcancaveis a partir de 0
alc, fila, adj = {0: 0}, [0], {}
while fila:
    s = fila.pop()
    adj[s] = transicoes(s)
    for t in adj[s]:
        if t not in alc:
            alc[t] = len(alc)
            fila.append(t)
# vivos: tambem chegam a 0
inv = {}
for s, ts in adj.items():
    for t in ts:
        inv.setdefault(t, []).append(s)
vivo, fila = {0}, [0]
while fila:
    t = fila.pop()
    for s in inv.get(t, []):
        if s not in vivo:
            vivo.add(s)
            fila.append(s)
idx = {s: k for k, s in enumerate(sorted(vivo))}
arestas = {}
for s in vivo:
    for t in adj[s]:
        if t in vivo:
            arestas[(idx[s], idx[t])] = arestas.get((idx[s], idx[t]), 0) + 1
with open(saida, "w") as f:
    f.write(f"{len(idx)} {idx[0]} {idx[0]} {len(arestas)}\n")
    for (i, j), w in arestas.items():
        f.write(f"{i} {j} {w}\n")
print(f"m={m}: alcancaveis {len(alc)}, vivos {len(idx)}, arestas {len(arestas)}", file=sys.stderr)
