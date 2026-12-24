#!/usr/bin/env python3
"""
m3_espectro.py
==============
Medicao 3 (EXATA a precisao numerica do Lanczos/ARPACK; grafo inteiro).

(a) Laplaciano normalizado  L = I - D^{-1/2} A D^{-1/2}  do grafo de flips:
    menores autovalores, lacuna lambda_2 e o maior autovalor (biparticao).
    Caminhada aleatoria preguicosa  P = (I + D^{-1}A)/2 : lacuna = lambda_2/2,
    t_rel = 2/lambda_2, e cota t_mix(1/4) <= t_rel * ln(4/pi_min).
(b) A cadeia de Metropolis REAL de KnightMove-cadeia (proposta uniforme entre
    os 668 ciclos, aceita se T xor C e' tour; estacionaria uniforme):
    P_M = I - (D - A)/668.  Lacuna = mu_2(D-A)/668 em unidades de PROPOSTAS.
(c) tau_int EXATO de observaveis na cadeia (b), por gradiente conjugado:
    tau_int(f) = 2 <f~, (I-P_M)^+ f~> / Var f  - 1,  f~ = f - media.
    Observaveis: as 80 indicadoras de aresta (as constantes ficam de fora),
    Hamming ate' um tour fixo, e o vetor de Fiedler (pior caso = 2/gap - 1).

Saida: dados/m3_espectro.json
"""
from __future__ import annotations

import json
import time

import numpy as np
import scipy.sparse as sp
from scipy.sparse.linalg import cg, eigsh

from grafo_flips import AQUI, carrega, csr

NCICLOS = 668


def main():
    t0 = time.time()
    G = carrega()
    n = G["n"]
    indptr, ind, _ = csr(G, (4, 6))
    A = sp.csr_matrix((np.ones(len(ind)), ind, indptr), shape=(n, n))
    d = np.asarray(A.sum(1)).ravel()
    Dm12 = sp.diags(1 / np.sqrt(d))
    An = Dm12 @ A @ Dm12
    # maiores autovalores de An <-> menores de L
    top = np.sort(eigsh(An, k=8, which="LA", return_eigenvectors=False))[::-1]
    bot = np.sort(eigsh(An, k=3, which="SA", return_eigenvectors=False))
    lamL = 1 - top                     # 0 = lamL[0] <= lamL[1] <= ...
    lam2 = float(lamL[1]); lam_max = float(1 - bot[0])
    pi_min = d.min() / d.sum()
    gap_lazy = lam2 / 2
    trel_lazy = 1 / gap_lazy
    res = {"laplaciano_normalizado": {
        "menores_autovalores": [float(x) for x in lamL],
        "lambda_2": lam2, "lambda_max": lam_max,
        "bipartido": bool(abs(lam_max - 2) < 1e-8),
        "caminhada_preguicosa": {
            "lacuna": gap_lazy, "t_rel_passos": trel_lazy,
            "cota_tmix_1_4_passos": trel_lazy * np.log(4 / pi_min),
            "cota_inferior_tmix_1_4_passos": (trel_lazy - 1) * np.log(2),
            "pi_min": float(pi_min)}}}
    # Cheeger: lambda_2/2 <= h <= sqrt(2 lambda_2)
    res["laplaciano_normalizado"]["cheeger_intervalo"] = [lam2 / 2, float(np.sqrt(2 * lam2))]

    # (b) Metropolis
    Lc = sp.diags(d) - A
    mu = np.sort(eigsh(Lc, k=4, sigma=-1e-3, which="LM", return_eigenvectors=False))
    vals, vecs = eigsh(Lc, k=2, sigma=-1e-3, which="LM")
    o = np.argsort(vals); fied = vecs[:, o[1]]
    mu2 = float(mu[1])
    gapM = mu2 / NCICLOS
    res["metropolis_668"] = {
        "menores_autovalores_D_menos_A": [float(x) for x in mu],
        "mu_2": mu2, "lacuna_por_proposta": gapM,
        "t_rel_propostas": 1 / gapM,
        "tau_int_max_teorico_propostas": 2 / gapM - 1,
        "cota_tmix_1_4_propostas": (1 / gapM) * np.log(4 * n),
        "aceitacao_media_exata": float(d.mean() / NCICLOS)}

    # (c) tau_int exato por CG
    def tau_int(f):
        f = f - f.mean(); v = f @ f / n
        if v < 1e-14:
            return None
        g, info = cg(Lc, f, rtol=1e-10, maxiter=20000)
        assert info == 0
        g -= g.mean()
        return float(2 * NCICLOS * (f @ g) / n / v - 1)
    lo, hi = G["lo"], G["hi"]
    X = np.zeros((n, 80))
    for k in range(80):
        if k < 64:
            X[:, k] = (lo >> np.uint64(k)) & np.uint64(1)
        else:
            X[:, k] = (hi >> np.uint64(k - 64)) & np.uint64(1)
    taus = [tau_int(X[:, k]) for k in range(80)]
    taus_nc = [t for t in taus if t is not None]
    ham0 = (X != X[0]).sum(1).astype(float)
    res["tau_int_exato_propostas"] = {
        "arestas_nao_constantes": len(taus_nc),
        "arestas_max": max(taus_nc), "arestas_mediana": float(np.median(taus_nc)),
        "arestas_min": min(taus_nc),
        "hamming_ate_tour_0": tau_int(ham0),
        "vetor_fiedler": tau_int(fied),
        "taxa_aceitacao_note": "tau_int em propostas; dividir por aceitacao media para flips aceitos"}
    # quem e' o vetor de Fiedler? correlacao com arestas
    cors = [abs(np.corrcoef(fied, X[:, k])[0, 1]) if X[:, k].std() > 0 else 0 for k in range(80)]
    kbest = int(np.argmax(cors))
    res["fiedler_aresta_mais_correlacionada"] = {"aresta_idx": kbest, "abs_corr": float(cors[kbest])}
    res["tempo_s"] = time.time() - t0
    print(json.dumps(res, indent=1))
    with open(AQUI / "dados" / "m3_espectro.json", "w") as f:
        json.dump(res, f, indent=1)


if __name__ == "__main__":
    main()
