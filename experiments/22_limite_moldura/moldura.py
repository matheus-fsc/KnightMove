"""Utilitarios: faixas de pecas e grafo de fusoes por arestas de canto (a construcao esta em construcao.py).

Tabuleiro n x n, coordenadas (linha, coluna), retangulos semiabertos (r0, r1, c0, c1).
Toda peca e um retangulo com os dois lados >= 5 e nao ambos impares (tem passeio
fechado, Schwenk 1991); as 8 arestas de canto estao em TODO passeio da peca.
Fusao = losango entre uma aresta de canto de uma peca e uma de outra (Lema da nota).
"""
import itertools
from collections import defaultdict, deque

KV = [(1, 2), (2, 1), (-1, 2), (-2, 1), (1, -2), (2, -1), (-1, -2), (-2, -1)]


def faixa_h(r0, r1, c0, c1, bnd):
    """Faixa horizontal [r0,r1) cortada nas colunas c0+bnd."""
    return [(r0, r1, c0 + bnd[i], c0 + bnd[i + 1]) for i in range(len(bnd) - 1)]


def faixa_v(r0, r1, c0, c1, bnd):
    return [(r0 + bnd[i], r0 + bnd[i + 1], c0, c1) for i in range(len(bnd) - 1)]


def arestas_canto(rect):
    r0, r1, c0, c1 = rect
    out = []
    for (rc, cc, dr, dc) in [(r0, c0, 1, 1), (r0, c1 - 1, 1, -1), (r1 - 1, c0, -1, 1), (r1 - 1, c1 - 1, -1, -1)]:
        out.append(((rc, cc), (rc + dr, cc + 2 * dc)))
        out.append(((rc, cc), (rc + 2 * dr, cc + dc)))
    return out


def norm(e):
    return tuple(sorted(e))


def valida_tiling(n, R):
    g = [[-1] * n for _ in range(n)]
    for i, (r0, r1, c0, c1) in enumerate(R):
        hh, ww = r1 - r0, c1 - c0
        if min(hh, ww) < 5 or (hh % 2 and ww % 2):
            return False, f'peca {i} {R[i]} sem passeio garantido'
        for r in range(r0, r1):
            for c in range(c0, c1):
                if g[r][c] != -1:
                    return False, f'sobreposicao em {(r, c)}'
                g[r][c] = i
    for r in range(n):
        for c in range(n):
            if g[r][c] == -1:
                return False, f'buraco em {(r, c)}'
    return True, g


def fusoes(R):
    """Lista de fusoes (i, j, ei, ej, b1, b2) com ei=(a1,a2) aresta de canto de i,
    ej=(b1,b2) aresta de canto de j, a1b1 e a2b2 movimentos de cavalo."""
    dono = {}
    for i, rect in enumerate(R):
        for e in arestas_canto(rect):
            ne = norm(e)
            assert ne not in dono or dono[ne] == i
            dono[ne] = i
    F = []
    vistos = set()
    for ne, i in dono.items():
        a1, a2 = ne
        d = (a2[0] - a1[0], a2[1] - a1[1])
        for v in KV:
            if v == d or v == (-d[0], -d[1]):
                continue
            b1 = (a1[0] + v[0], a1[1] + v[1])
            b2 = (a2[0] + v[0], a2[1] + v[1])
            nb = norm((b1, b2))
            j = dono.get(nb)
            if j is None or j == i:
                continue
            chave = (min(ne, nb), max(ne, nb))
            if chave in vistos:
                continue
            vistos.add(chave)
            F.append((i, j, ne, nb, a1, a2, b1, b2))
    return F


def arvore(nR, F, raiz=0):
    """BFS; devolve lista ordenada de fusoes (pai, filho) e se conexo, e checa portas distintas."""
    adj = defaultdict(list)
    for f in F:
        adj[f[0]].append((f[1], f))
        adj[f[1]].append((f[0], f))
    vis = [False] * nR
    vis[raiz] = True
    ordem = []
    q = deque([raiz])
    while q:
        x = q.popleft()
        for y, f in adj[x]:
            if not vis[y]:
                vis[y] = True
                ordem.append((x, y, f))
                q.append(y)
    conexo = all(vis)
    usadas = [f[2] for _, _, f in ordem] + [f[3] for _, _, f in ordem]
    distintas = len(usadas) == len(set(usadas))
    return ordem, conexo, distintas, [i for i in range(nR) if not vis[i]]


def unicidade(F):
    """Cada aresta de canto participa de no maximo uma fusao potencial?"""
    cnt = defaultdict(int)
    for f in F:
        cnt[f[2]] += 1
        cnt[f[3]] += 1
    return max(cnt.values()) if cnt else 0
