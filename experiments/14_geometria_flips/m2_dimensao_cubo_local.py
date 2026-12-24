#!/usr/bin/env python3
"""
m2_dimensao_cubo_local.py
=========================
Medicao 2 (EXATA, todos os 9862 tours): dimensao do subcubo local.

Para cada tour T, F(T) = flips validos (grau no grafo de flips 4+6).
Dois flips C1, C2 de T sao *compativeis* quando
  (a) os ciclos nao compartilham vertices (logo, nem arestas), e
  (b) T xor C1 xor C2 tambem e' tour (T xor C1 e T xor C2 ja' sao).
Com (a), a ordem nao importa (XOR comuta), entao (b) e' "comutam".

  k_par(T)  = maior conjunto de flips dois a dois compativeis (clique maxima)
  k_cubo(T) = maior conjunto S em que TODO subconjunto A de S da' tour
              T xor (soma de A): um subcubo {0,1}^k de verdade dentro do
              conjunto de tours, com vertice em T.
k_cubo <= k_par; a diferenca mede quanto "comutar dois a dois" falha em
gerar cubo.

Variante (relaxada): so' (b) e disjuncao em arestas, permitindo vertice comum.

Saida: dados/m2_dimensao_cubo_local.json
"""
from __future__ import annotations

import json
import time
from collections import Counter

import numpy as np

from grafo_flips import AQUI, carrega, csr


def clique_max(nv, viz):
    """viz[i] = bitmask dos vizinhos de i. Bron-Kerbosch com pivo."""
    best = 0

    def bk(R, P, X):
        nonlocal best
        if P == 0 and X == 0:
            best = max(best, R)
            return
        if R + bin(P).count("1") <= best:
            return
        u = (P | X).bit_length() - 1
        cand = P & ~viz[u]
        while cand:
            b = cand & -cand; v = b.bit_length() - 1
            bk(R + 1, P & viz[v], X & viz[v])
            P &= ~b; X |= b; cand &= ~b

    bk(0, (1 << nv) - 1, 0)
    return best


def cubo_max(T, flips, viz, idx):
    """maior S (dois a dois compativeis) com todos os 2^|S| XORs sendo tours."""
    best = 0
    nv = len(flips)

    def rec(somas, ult, cand):
        # somas: lista dos XORs de todos os subconjuntos de S (inclui 0)
        nonlocal best
        k = len(somas).bit_length() - 1
        best = max(best, k)
        c = cand
        while c:
            b = c & -c; v = b.bit_length() - 1; c &= ~b
            if v <= ult:
                continue
            m = flips[v]
            novas = [s ^ m for s in somas]
            if all((T ^ s) in idx for s in novas):
                rec(somas + novas, v, cand & viz[v])

    rec([0], -1, (1 << nv) - 1)
    return best


def main():
    t0 = time.time()
    G = carrega()
    masks, cm, cvert, ctam = G["masks"], G["cmasks"], G["cvert"], G["ctam"]
    idx = {m: i for i, m in enumerate(masks)}
    indptr, ind, lab = csr(G, (4, 6))
    grau = np.diff(indptr)
    kpar = np.zeros(G["n"], int); kcubo = np.zeros(G["n"], int)
    krel = np.zeros(G["n"], int)
    pares_disj = pares_comut = 0
    for i, T in enumerate(masks):
        labs = [int(x) for x in lab[indptr[i]:indptr[i + 1]]]
        fl = [cm[k] for k in labs]
        nv = len(labs)
        viz = [0] * nv; vizr = [0] * nv
        for a in range(nv):
            for b in range(a + 1, nv):
                ok_tour = (T ^ fl[a] ^ fl[b]) in idx
                disj_v = (int(cvert[labs[a]]) & int(cvert[labs[b]])) == 0
                disj_e = (fl[a] & fl[b]) == 0
                if disj_v:
                    pares_disj += 1
                    pares_comut += ok_tour
                if disj_v and ok_tour:
                    viz[a] |= 1 << b; viz[b] |= 1 << a
                if disj_e and ok_tour:
                    vizr[a] |= 1 << b; vizr[b] |= 1 << a
        kpar[i] = clique_max(nv, viz) if nv else 0
        krel[i] = clique_max(nv, vizr) if nv else 0
        kcubo[i] = cubo_max(T, fl, viz, idx) if nv else 0
    h = lambda a: {int(k): int(v) for k, v in sorted(Counter(a.tolist()).items())}
    res = {
        "grau": {"min": int(grau.min()), "medio": float(grau.mean()),
                 "max": int(grau.max()), "hist": h(grau)},
        "pares_de_flips_vertice_disjuntos": int(pares_disj),
        "fracao_que_comuta": pares_comut / pares_disj,
        "k_par": {"medio": float(kpar.mean()), "hist": h(kpar)},
        "k_cubo": {"medio": float(kcubo.mean()), "hist": h(kcubo)},
        "k_par_menos_k_cubo": h(kpar - kcubo),
        "k_relaxado_disjunto_so_em_arestas": {"medio": float(krel.mean()), "hist": h(krel)},
        "correlacao_grau_kcubo": float(np.corrcoef(grau, kcubo)[0, 1]),
        "log2_n_tours": float(np.log2(G["n"])),
        "tempo_s": time.time() - t0,
    }
    print(json.dumps(res, indent=1))
    with open(AQUI / "dados" / "m2_dimensao_cubo_local.json", "w") as f:
        json.dump(res, f, indent=1)


if __name__ == "__main__":
    main()
