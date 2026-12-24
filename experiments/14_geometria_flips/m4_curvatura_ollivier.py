#!/usr/bin/env python3
"""
m4_curvatura_ollivier.py
========================
Medicao 4 (EXATA por padrao: todas as arestas; --amostra K para amostrar): curvatura de Ollivier-Ricci no grafo de flips (4+6),
caminhada preguicosa alpha = 1/2:
    m_x = 1/2 delta_x + 1/(2 deg x) * sum_{y~x} delta_y
    kappa(x,y) = 1 - W1(m_x, m_y),   W1 com a distancia do grafo de flips.
W1 resolvido exatamente por programacao linear (scipy linprog / HiGHS).
Por padrao todas as 67.784 arestas; com --amostra K, K arestas uniformes (semente fixa).
Tambem: as mesmas medidas restritas as arestas de losango e de hexagono, e a
relacao de kappa com o numero de triangulos/quadrados da aresta.

Requer dados/dist_flips_6x6_int8.npy (gerado por m1_hamming_vs_flips.py).
Saida: dados/m4_curvatura_ollivier.json
"""
from __future__ import annotations

import json
import time

import numpy as np
from scipy.optimize import linprog

from grafo_flips import AQUI, carrega, csr

import sys
NAMOSTRA = int(sys.argv[sys.argv.index('--amostra') + 1]) if '--amostra' in sys.argv else None
SEMENTE = 20261224


def medida(x, indptr, ind):
    nb = ind[indptr[x]:indptr[x + 1]]
    sup = np.concatenate([[x], nb])
    w = np.concatenate([[0.5], np.full(len(nb), 0.5 / len(nb))])
    return sup, w


def w1(sa, wa, sb, wb, D):
    C = D[np.ix_(sa, sb)].astype(float)
    na, nbb = C.shape
    Aeq = np.zeros((na + nbb, na * nbb))
    for i in range(na):
        Aeq[i, i * nbb:(i + 1) * nbb] = 1
    for j in range(nbb):
        Aeq[na + j, j::nbb] = 1
    r = linprog(C.ravel(), A_eq=Aeq, b_eq=np.concatenate([wa, wb]),
                bounds=(0, None), method="highs")
    assert r.status == 0
    return r.fun


def main():
    t0 = time.time()
    G = carrega()
    D = np.load(AQUI / "dados" / "dist_flips_6x6_int8.npy", mmap_mode="r")
    indptr, ind, _ = csr(G, (4, 6))
    ea, eb, ec = G["ea"], G["eb"], G["ec"]
    rng = np.random.default_rng(SEMENTE)
    amostra = (np.arange(len(ea)) if NAMOSTRA is None else
               rng.choice(len(ea), size=NAMOSTRA, replace=False))
    viz = [set(ind[indptr[i]:indptr[i + 1]].tolist()) for i in range(G["n"])]
    kap, tri, tipo, graus = [], [], [], []
    for e in amostra:
        x, y = int(ea[e]), int(eb[e])
        sa, wa = medida(x, indptr, ind); sb, wb = medida(y, indptr, ind)
        k = 1 - w1(sa, wa, sb, wb, D)
        kap.append(k); tri.append(len(viz[x] & viz[y]))
        tipo.append(int(G["ctam"][ec[e]])); graus.append((len(viz[x]), len(viz[y])))
    kap = np.array(kap); tri = np.array(tri); tipo = np.array(tipo)

    def resumo(v):
        return {"n": int(len(v)), "media": float(v.mean()), "dp": float(v.std()),
                "min": float(v.min()), "q10": float(np.quantile(v, .1)),
                "mediana": float(np.median(v)), "q90": float(np.quantile(v, .9)),
                "max": float(v.max()),
                "fracao_negativa": float((v < -1e-9).mean()),
                "fracao_zero": float((abs(v) <= 1e-9).mean()),
                "fracao_positiva": float((v > 1e-9).mean())}
    bins = np.arange(-0.75, 0.30, 0.05)
    hist, _ = np.histogram(kap, bins=bins)
    res = {"amostra_arestas": int(len(amostra)), "total_arestas": int(len(ea)), "semente": SEMENTE,
           "alpha": 0.5, "todas": resumo(kap),
           "losangos": resumo(kap[tipo == 4]), "hexagonos": resumo(kap[tipo == 6]),
           "histograma": {"bordas": [round(float(b), 3) for b in bins], "contagens": hist.tolist()},
           "triangulos_por_aresta_medio": float(tri.mean()),
           "corr_kappa_triangulos": float(np.corrcoef(kap, tri)[0, 1]),
           "kappa_medio_sem_triangulo": float(kap[tri == 0].mean()) if (tri == 0).any() else None,
           "kappa_medio_com_triangulo": float(kap[tri > 0].mean()) if (tri > 0).any() else None,
           "fracao_arestas_sem_triangulo": float((tri == 0).mean()),
           "aresta_mais_negativa": [int(ea[amostra[np.argmin(kap)]]), int(eb[amostra[np.argmin(kap)]])],
           "graus_da_aresta_mais_negativa": list(graus[int(np.argmin(kap))]),
           "corr_kappa_grau_medio_extremos": float(np.corrcoef(kap, [a + b for a, b in graus])[0, 1]),
           "tempo_s": time.time() - t0}
    print(json.dumps(res, indent=1))
    if NAMOSTRA is None:
        np.save(AQUI / "dados" / "kappa_por_aresta.npy", kap.astype(np.float32))
    with open(AQUI / "dados" / "m4_curvatura_ollivier.json", "w") as f:
        json.dump(res, f, indent=1)


if __name__ == "__main__":
    main()
