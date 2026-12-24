#!/usr/bin/env python3
"""
grafo_flips.py
==============
Monta (e guarda em cache) o grafo de flips do 6x6 sobre os 9862 tours.

Vertices: os 9862 tours fechados, como vetores em {0,1}^80.
Arestas : T -- T xor C, com C um ciclo simples de 4 ou 6 arestas do grafo do
          cavalo (todos: 52 losangos + 616 hexagonos = 668, o mesmo conjunto
          da cadeia de flips em KnightMove-cadeia/experiments/10_cadeia_flips).

Como a lista de 9862 tours e' completa, "T xor C e' tour" equivale a
"T xor C esta' no dicionario de tours": o teste e' exato, sem busca.

Uso como modulo:  from grafo_flips import carrega
    G = carrega()   # dict com mascaras, ciclos, lista de arestas rotuladas
"""
from __future__ import annotations

import time
from pathlib import Path

import numpy as np

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
TOURS_NPY = RAIZ / "experiments/08_heuristicas/complex_orbit/data/tours_closed_6x6.npy"
CACHE = AQUI / "dados"
CACHE_NPZ = CACHE / "grafo_flips_6x6.npz"

N = 6
MOVES = [(1, 2), (2, 1), (-1, 2), (-2, 1), (1, -2), (2, -1), (-1, -2), (-2, -1)]


def tabuleiro(n=N):
    adj = [[] for _ in range(n * n)]
    edges = []
    for r in range(n):
        for c in range(n):
            i = r * n + c
            for dr, dc in MOVES:
                rr, cc = r + dr, c + dc
                if 0 <= rr < n and 0 <= cc < n:
                    j = rr * n + cc
                    adj[i].append(j)
                    if i < j:
                        edges.append((i, j))
    edges.sort()
    eidx = {e: k for k, e in enumerate(edges)}
    return adj, edges, eidx


def ciclos_simples(adj, L):
    """Todos os ciclos simples de comprimento L (cada um uma vez)."""
    out = []
    V = len(adj)
    for v0 in range(V):
        path = [v0]
        seen = {v0}

        def rec():
            cur = path[-1]
            if len(path) == L:
                if v0 in adj[cur] and path[1] < path[-1]:
                    out.append(tuple(path))
                return
            for u in adj[cur]:
                if u <= v0 or u in seen:
                    continue
                path.append(u); seen.add(u)
                rec()
                seen.discard(u); path.pop()
        rec()
    return out


def mascara_ciclo(cyc, eidx):
    x = 0
    for a, b in zip(cyc, cyc[1:] + cyc[:1]):
        x |= 1 << eidx[(min(a, b), max(a, b))]
    return x


def construir():
    t0 = time.time()
    adj, edges, eidx = tabuleiro()
    E = len(edges)
    seqs = np.load(TOURS_NPY)
    masks = []
    for s in seqs:
        s = [int(v) for v in s]
        x = 0
        for a, b in zip(s, s[1:] + s[:1]):
            k = eidx[(min(a, b), max(a, b))]
            assert not (x >> k) & 1
            x |= 1 << k
        masks.append(x)
    idx = {m: i for i, m in enumerate(masks)}
    assert len(idx) == len(masks) == 9862, "regressao: 6x6 tem 9862 tours"

    c4 = ciclos_simples(adj, 4)
    c6 = ciclos_simples(adj, 6)
    ciclos = c4 + c6
    cm = [mascara_ciclo(c, eidx) for c in ciclos]
    tam = np.array([4] * len(c4) + [6] * len(c6), dtype=np.int8)

    ea, eb, ec = [], [], []
    for i, m in enumerate(masks):
        for k, c in enumerate(cm):
            j = idx.get(m ^ c)
            if j is not None and i < j:
                ea.append(i); eb.append(j); ec.append(k)
    # vertices de cada ciclo como bitmask de 36 bits
    cv = np.array([sum(1 << v for v in c) for c in ciclos], dtype=np.int64)
    lo = np.array([m & ((1 << 64) - 1) for m in masks], dtype=np.uint64)
    hi = np.array([m >> 64 for m in masks], dtype=np.uint64)
    clo = np.array([m & ((1 << 64) - 1) for m in cm], dtype=np.uint64)
    chi = np.array([m >> 64 for m in cm], dtype=np.uint64)
    np.savez_compressed(
        CACHE_NPZ, lo=lo, hi=hi, clo=clo, chi=chi, ctam=tam, cvert=cv,
        ea=np.array(ea, np.int32), eb=np.array(eb, np.int32),
        ec=np.array(ec, np.int32), n_arestas_tabuleiro=E)
    print(f"[grafo_flips] {len(masks)} tours, E={E}, {len(c4)} losangos, "
          f"{len(c6)} hexagonos, {len(ea)} arestas de flip, {time.time()-t0:.1f}s")


def carrega():
    if not CACHE_NPZ.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        construir()
    z = np.load(CACHE_NPZ)
    G = {k: z[k] for k in z.files}
    G["n"] = len(G["lo"])
    G["masks"] = [(int(a) | (int(b) << 64)) for a, b in zip(G["lo"], G["hi"])]
    G["cmasks"] = [(int(a) | (int(b) << 64)) for a, b in zip(G["clo"], G["chi"])]
    return G


def csr(G, tamanhos=(4, 6)):
    """Listas de adjacencia CSR (indptr, ind, rotulo do ciclo) do subgrafo
    cujas arestas usam ciclos com tamanho em `tamanhos`."""
    sel = np.isin(G["ctam"][G["ec"]], tamanhos)
    a, b, c = G["ea"][sel], G["eb"][sel], G["ec"][sel]
    n = G["n"]
    src = np.concatenate([a, b]); dst = np.concatenate([b, a]); lab = np.concatenate([c, c])
    o = np.lexsort((dst, src))
    src, dst, lab = src[o], dst[o], lab[o]
    indptr = np.zeros(n + 1, np.int64)
    np.add.at(indptr, src + 1, 1)
    indptr = np.cumsum(indptr)
    return indptr, dst.astype(np.int32), lab.astype(np.int32)


if __name__ == "__main__":
    if CACHE_NPZ.exists():
        CACHE_NPZ.unlink()
    carrega()
