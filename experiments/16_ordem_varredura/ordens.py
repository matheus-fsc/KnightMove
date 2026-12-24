"""Ordens de varredura para o contador de fronteira (fronteira.c) no grafo do cavalo h x L.

Cada ordem e uma lista de arestas (u, v), vertice v = c*h + r (linha r, coluna c).
A maior parte vem de uma ordem de vertices pi: as arestas sao decididas na ordem
(pos(vertice mais tardio), pos(vertice mais cedo)) -- "ordem por vertice", cada vertice
novo decide todas as suas arestas para tras.
"""
import random

MOV = [(1, 2), (2, 1), (-1, 2), (-2, 1), (1, -2), (2, -1), (-1, -2), (-2, -1)]


def vid(h, r, c):
    return c * h + r


def arestas(h, L):
    E = set()
    for c in range(L):
        for r in range(h):
            for dr, dc in MOV:
                rr, cc = r + dr, c + dc
                if 0 <= rr < h and 0 <= cc < L:
                    a, b = vid(h, r, c), vid(h, rr, cc)
                    E.add((min(a, b), max(a, b)))
    return sorted(E)


def por_vertice(h, L, ordem_v):
    """Arestas ordenadas por (pos do vertice mais tardio, pos do mais cedo)."""
    pos = {v: i for i, v in enumerate(ordem_v)}
    E = arestas(h, L)
    return sorted(E, key=lambda e: (max(pos[e[0]], pos[e[1]]), min(pos[e[0]], pos[e[1]])))


def por_vertice_frente(h, L, ordem_v):
    """Arestas ordenadas por (pos do mais cedo, pos do mais tardio): cada vertice decide as arestas para a frente."""
    pos = {v: i for i, v in enumerate(ordem_v)}
    E = arestas(h, L)
    return sorted(E, key=lambda e: (min(pos[e[0]], pos[e[1]]), max(pos[e[0]], pos[e[1]])))


def ordem_tmE(h, L):
    """Exatamente a ordem do tmE.c: coluna a coluna; na coluna c, primeiro as arestas (c-2,rr)-(c,r) com
    |r-rr|=1 em ordem (rr, r), depois as (c-1,rr)-(c,r) com |r-rr|=2 em ordem (r, rr)."""
    E = []
    for c in range(L):
        if c >= 2:
            for rr in range(h):
                for r in range(h):
                    if abs(r - rr) == 1:
                        E.append((vid(h, rr, c - 2), vid(h, r, c)))
        if c >= 1:
            for r in range(h):
                for rr in range(h):
                    if abs(r - rr) == 2:
                        E.append((vid(h, rr, c - 1), vid(h, r, c)))
    return E


def v_colunas(h, L):
    return [vid(h, r, c) for c in range(L) for r in range(h)]


def v_colunas_meio(h, L):
    """Coluna a coluna, linhas do meio para fora."""
    rs = sorted(range(h), key=lambda r: (abs(2 * r - (h - 1)), r))
    return [vid(h, r, c) for c in range(L) for r in rs]


def v_colunas_par_impar(h, L):
    """Coluna a coluna, linhas pares e depois impares (as arestas |dr|=2 ligam linhas de mesma paridade)."""
    rs = list(range(0, h, 2)) + list(range(1, h, 2))
    return [vid(h, r, c) for c in range(L) for r in rs]


def v_serpentina(h, L):
    return [vid(h, r if c % 2 == 0 else h - 1 - r, c) for c in range(L) for r in range(h)]


def v_linhas(h, L):
    """Linha a linha ao longo do lado longo (L)."""
    return [vid(h, r, c) for r in range(h) for c in range(L)]


def v_chave(h, L, f):
    return sorted((vid(h, r, c) for c in range(L) for r in range(h)),
                  key=lambda v: f(v % h, v // h) + (v,))


def v_periodica(h, L, s, p):
    """Vertice (r, c) com chave (c + s[r], p[r]): degrau s e posto p de cada linha (ver periodica.py)."""
    vs = [(c + s[r], p[r], vid(h, r, c)) for c in range(L) for r in range(h)]
    return [v for _, _, v in sorted(vs)]


# melhores receitas periodicas achadas por busca_real.py (contagem real de estados)
MELHOR = {5: ((0,) * 5, (0, 3, 2, 4, 1), 'frente'),
          6: ((0,) * 6, (0, 5, 4, 2, 3, 1), 'frente'),
          7: ((0,) * 7, (2, 6, 3, 4, 0, 5, 1), 'frente'),
          8: ((0, 1, 0, 0, 0, 0, 0, 0), (2, 3, 4, 7, 6, 5, 1, 0), 'frente')}


def ordem_melhor(h, L):
    s, p, regra = MELHOR[h]
    o = v_periodica(h, L, s, p)
    return por_vertice(h, L, o) if regra == 'tras' else por_vertice_frente(h, L, o)


def ordens_base(h, L):
    """dicionario nome -> lista de arestas"""
    O = {}
    O['tmE (coluna, por casa antiga)'] = ordem_tmE(h, L)
    O['coluna, por vertice'] = por_vertice(h, L, v_colunas(h, L))
    O['coluna, para a frente'] = por_vertice_frente(h, L, v_colunas(h, L))
    O['coluna, meio->fora'] = por_vertice(h, L, v_colunas_meio(h, L))
    O['coluna, pares/impares'] = por_vertice(h, L, v_colunas_par_impar(h, L))
    O['serpentina'] = por_vertice(h, L, v_serpentina(h, L))
    O['linha (lado longo)'] = por_vertice(h, L, v_linhas(h, L))
    O['antidiagonal r+c'] = por_vertice(h, L, v_chave(h, L, lambda r, c: (r + c, r)))
    O['cavalo 2c+r'] = por_vertice(h, L, v_chave(h, L, lambda r, c: (2 * c + r, r)))
    O['cavalo c+2r'] = por_vertice(h, L, v_chave(h, L, lambda r, c: (c + 2 * r, r)))
    O['cavalo 3c+r'] = por_vertice(h, L, v_chave(h, L, lambda r, c: (3 * c + r, r)))
    if h in MELHOR:
        O['periodica otima (busca_real)'] = ordem_melhor(h, L)
    if L in MELHOR:   # tabuleiro "deitado": a mesma receita varrendo ao longo de h
        Lt = transposta(h, L, ordem_melhor(L, h))
        O['periodica otima, transposta'] = Lt
    return O


def transposta(h, L, E_LxH):
    """Converte arestas do tabuleiro L x h (altura L) para o h x L (troca linha e coluna)."""
    def t(v):
        r, c = v % L, v // L   # no L x h: linha r < L, coluna c < h
        return vid(h, c, r)
    return [(t(a), t(b)) for a, b in E_LxH]


# ---------- largura de fronteira de vertices (barata) ----------

def perfil(E, N):
    first, last = [-1] * N, [-1] * N
    for t, (a, b) in enumerate(E):
        for v in (a, b):
            if first[v] < 0:
                first[v] = t
            last[v] = t
    M = len(E)
    d = [0] * (M + 1)
    for v in range(N):
        d[first[v]] += 1
        d[last[v]] -= 1   # sai depois do passo last
    w, out = 0, []
    for t in range(M):
        w += d[t]
        out.append(w)    # largura durante o passo t (inclui os que saem nele)
    return out


def custo_vertices(ordem_v, h, L, E=None):
    """(largura maxima, soma de 2^largura) da ordem por vertice."""
    p = perfil(por_vertice(h, L, ordem_v), h * L)
    return max(p), sum(2.0 ** x for x in p)


def busca_local(h, L, inicio, iters=4000, semente=0, temp=0.3):
    """Recozimento simulado com movimentos de insercao sobre ordens de vertices.
    Custo lexicografico (max largura, soma 2^largura)."""
    rng = random.Random(semente)
    cur = list(inicio)
    cc = custo_vertices(cur, h, L)
    best, bc = list(cur), cc
    n = len(cur)
    for it in range(iters):
        i, j = rng.randrange(n), rng.randrange(n)
        if i == j:
            continue
        nv = list(cur)
        x = nv.pop(i)
        nv.insert(j, x)
        c2 = custo_vertices(nv, h, L)
        T = temp * (1 - it / iters) + 1e-9
        # escalar: max domina
        s_cur = cc[0] * 1e6 + cc[1] / max(1.0, 2.0 ** cc[0])
        s_new = c2[0] * 1e6 + c2[1] / max(1.0, 2.0 ** cc[0])
        if s_new <= s_cur or rng.random() < pow(2.718, -(s_new - s_cur) / (T * 1e6)):
            cur, cc = nv, c2
            if (cc[0], cc[1]) < (bc[0], bc[1]):
                best, bc = list(cur), cc
    return best, bc


def sifting(h, L, inicio, passes=2):
    """Sifting (Rudell 1993) sobre ordens de vertices: cada vertice vai para a melhor posicao."""
    cur = list(inicio)
    cc = custo_vertices(cur, h, L)
    for _ in range(passes):
        melhorou = False
        for v in list(cur):
            base = [x for x in cur if x != v]
            melhor, mc = cur, cc
            for j in range(len(base) + 1):
                nv = base[:j] + [v] + base[j:]
                c2 = custo_vertices(nv, h, L)
                if c2 < mc:
                    melhor, mc = nv, c2
            if mc < cc:
                cur, cc, melhorou = melhor, mc, True
        if not melhorou:
            break
    return cur, cc
