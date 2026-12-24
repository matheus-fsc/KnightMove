#!/usr/bin/env python3
"""
m1_hamming_vs_flips.py
======================
Medicao 1: distancia de Hamming H(T,T') no hipercubo {0,1}^80 contra a
distancia d(T,T') no grafo de flips. EXATO: todos os 9862*9861/2 = 48.6M pares
(BFS de todas as fontes em Numba, matriz de distancias int8).

Tres grafos: losangos+hexagonos (o principal), so' hexagonos, so' losangos.
Para um grafo desconexo, conta componentes e mede so' pares na mesma
componente.

Saida: dados/m1_hamming_vs_flips.json
"""
from __future__ import annotations

import json
import os
import time

os.environ.setdefault("NUMBA_NUM_THREADS", "4")
import numba as nb
import numpy as np

from grafo_flips import AQUI, carrega, csr


@nb.njit(parallel=True, cache=True)
def apsp(indptr, ind, n):
    D = np.full((n, n), -1, np.int8)
    for s in nb.prange(n):
        q = np.empty(n, np.int32)
        q[0] = s; D[s, s] = 0
        h, t = 0, 1
        while h < t:
            u = q[h]; h += 1
            du = D[s, u]
            for k in range(indptr[u], indptr[u + 1]):
                v = ind[k]
                if D[s, v] < 0:
                    D[s, v] = du + 1
                    q[t] = v; t += 1
    return D


@nb.njit(cache=True)
def popc(x):
    c = 0
    while x:
        x &= x - np.uint64(1)
        c += 1
    return c


@nb.njit(parallel=True, cache=True)
def hist_conj(D, lo, hi, maxd):
    n = D.shape[0]
    nt = nb.get_num_threads()
    Hs = np.zeros((nt, 81, maxd + 2), np.int64)
    for i in nb.prange(n):
        tid = nb.np.ufunc.parallel._get_thread_id()
        for j in range(i + 1, n):
            d = D[i, j]
            h = popc(lo[i] ^ lo[j]) + popc(hi[i] ^ hi[j])
            if d < 0:
                Hs[tid, h, maxd + 1] += 1   # coluna extra: componentes distintas
            else:
                Hs[tid, h, d] += 1
    return Hs.sum(axis=0)


def rank_medio(contagens):
    """postos medios para valores com as contagens dadas (em ordem)."""
    c = np.asarray(contagens, float)
    acum = np.cumsum(c)
    return acum - (c - 1) / 2.0   # posto medio (1-based)


def estatisticas(J):
    """J[h, d] = numero de pares. Pearson e Spearman exatos a partir do
    histograma conjunto."""
    Hv = np.arange(J.shape[0], dtype=float)
    Dv = np.arange(J.shape[1], dtype=float)
    N = J.sum()
    def corr(xv, yv):
        mx = (J.sum(1) @ xv) / N; my = (J.sum(0) @ yv) / N
        cov = (xv[:, None] - mx) * (yv[None, :] - my)
        sx = np.sqrt((J.sum(1) @ (xv - mx) ** 2) / N)
        sy = np.sqrt((J.sum(0) @ (yv - my) ** 2) / N)
        return float((J * cov).sum() / N / (sx * sy))
    pearson = corr(Hv, Dv)
    rh = rank_medio(J.sum(1)); rd = rank_medio(J.sum(0))
    spearman = corr(rh, rd)
    # d dado H
    cond = {}
    for h in range(J.shape[0]):
        row = J[h]
        if row.sum() == 0:
            continue
        p = row / row.sum()
        md = float(p @ Dv)
        sd = float(np.sqrt(p @ (Dv - md) ** 2))
        nz = np.nonzero(row)[0]
        cond[int(h)] = {"pares": int(row.sum()), "d_medio": md, "d_dp": sd,
                        "d_min": int(nz[0]), "d_max": int(nz[-1]),
                        "hist_d": {int(k): int(row[k]) for k in nz}}
    # razao d/H (H>0 sempre para pares distintos)
    hh, dd = np.nonzero(J)
    w = J[hh, dd].astype(float)
    r = dd / hh
    rm = float((w * r).sum() / w.sum())
    rsd = float(np.sqrt((w * (r - rm) ** 2).sum() / w.sum()))
    # R^2 da melhor previsao de d por funcao arbitraria de H (= razao de correlacao)
    md_all = float((J.sum(0) @ Dv) / N)
    var_tot = float((J.sum(0) @ (Dv - md_all) ** 2) / N)
    var_res = sum(c["pares"] * c["d_dp"] ** 2 for c in cond.values()) / N
    # quantos pares atingem a cota d >= H/6 (cada flip muda <= 6 arestas)
    cota = np.ceil(hh / 6.0)
    justos = float(w[dd == cota].sum() / w.sum())
    # lacuna: d - ceil(H/6)
    gap = dd - cota
    return {"pares": int(N), "pearson": pearson, "spearman": spearman,
            "razao_d_sobre_H_media": rm, "razao_d_sobre_H_dp": rsd,
            "razao_d_sobre_H_cv": rsd / rm,
            "eta2_d_dado_H": 1 - var_res / var_tot,
            "fracao_pares_com_d_igual_ceil_H_6": justos,
            "folga_d_menos_ceil_H6_media": float((w * gap).sum() / w.sum()),
            "folga_d_menos_ceil_H6_max": int(gap.max()),
            "d_condicional_a_H": cond,
            "hist_H": {int(h): int(v) for h, v in enumerate(J.sum(1)) if v},
            "hist_d": {int(d): int(v) for d, v in enumerate(J.sum(0)) if v}}


def componentes(D):
    n = D.shape[0]
    rot = -np.ones(n, int); k = 0
    for i in range(n):
        if rot[i] < 0:
            rot[D[i] >= 0] = k; k += 1
    return k, np.bincount(rot)


def main():
    t0 = time.time()
    G = carrega()
    n = G["n"]
    res = {"n_tours": int(n), "n_ciclos": {"losangos": int((G["ctam"] == 4).sum()),
                                           "hexagonos": int((G["ctam"] == 6).sum())}}
    for nome, tam in [("losangos+hexagonos", (4, 6)), ("so_hexagonos", (6,)),
                      ("so_losangos", (4,))]:
        indptr, ind, _ = csr(G, tam)
        D = apsp(indptr, ind, n)
        ncomp, tamcomp = componentes(D)
        grau = np.diff(indptr)
        info = {"arestas_flip": int(len(ind) // 2),
                "grau_min": int(grau.min()), "grau_medio": float(grau.mean()),
                "grau_max": int(grau.max()), "componentes": int(ncomp),
                "maior_componente": int(tamcomp.max()),
                "isolados": int((grau == 0).sum())}
        if ncomp == 1:
            ecc = D.max(axis=1)
            info["diametro"] = int(ecc.max()); info["raio"] = int(ecc.min())
            info["d_medio"] = float(D.astype(np.float64).sum() / (n * (n - 1)))
        if ncomp <= 50 or nome != "so_losangos":
            maxd = int(D.max())
            J = hist_conj(D, G["lo"], G["hi"], maxd)
            info["pares_em_componentes_distintas"] = int(J[:, maxd + 1].sum())
            info.update(estatisticas(J[:, :maxd + 1]))
        else:
            info["hist_tamanho_componentes"] = {int(k): int(v) for k, v in
                                                zip(*np.unique(tamcomp, return_counts=True))}
        res[nome] = info
        print(f"[{nome}] comp={ncomp} diam={info.get('diametro')} "
              f"pearson={info.get('pearson')} spearman={info.get('spearman')} "
              f"t={time.time()-t0:.1f}s", flush=True)
        if nome == "losangos+hexagonos":
            np.save(AQUI / "dados" / "dist_flips_6x6_int8.npy", D)  # cache p/ m4 (nao versionar)
        del D
    res["tempo_s"] = time.time() - t0
    with open(AQUI / "dados" / "m1_hamming_vs_flips.json", "w") as f:
        json.dump(res, f, indent=1)


if __name__ == "__main__":
    main()
