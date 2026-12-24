"""analise_exata_6x6.py — mistura EXATA no 6×6 (9862 tours), reencaixe × flips.

Para cada largura de janela c (faixas de c colunas, todas as 6 linhas, a uniforme em [0, 6-c]),
a matriz do reencaixe é P_c = média sobre a de Π_a, em que Π_a é a média uniforme dentro da classe
"mesmas arestas fora da janela a". Para a cadeia de flips (cadeia_numba.py: proposta uniforme entre
os 668 ciclos de 4 e 6 arestas, aceita se der um tour), P_flip é montada exatamente.

Calcula, sem amostragem:
  * irredutibilidade (componentes conexas do grafo de movimentos);
  * lacuna espectral e t_rel = 1/(1-λ₂);
  * τ_int exato de cada observável: τ = ⟨g,(I+P)(I-P)^{-1}g⟩/⟨g,g⟩, g = f - média (CG).

Uso: python analise_exata_6x6.py  →  analise_exata_6x6.json
"""
# --- bootstrap: torna core/ importavel a partir de qualquer subpasta ---
import sys as _sys, pathlib as _pathlib
for _anc in _pathlib.Path(__file__).resolve().parents:
    if (_anc / "core").is_dir() and (_anc / "pyproject.toml").exists():
        _sys.path.insert(0, str(_anc / "core"))
        break
# --- fim do bootstrap ---
_sys.path.insert(0, str(_pathlib.Path(__file__).resolve().parent))
_sys.path.insert(0, "/home/math/Dev/KnightMove-cadeia/experiments/10_cadeia_flips")

import json
import time

import numpy as np
import scipy.sparse as sp
import scipy.sparse.linalg as sla

import knight_tours as kt
from comum import AQUI, tabela_arestas, arestas_observadas, observaveis, nomes_obs

R = L = 6


def main():
    t0 = time.time()
    ar = tabela_arestas(R, L)
    E = len(ar)
    eid = {}
    for i, (r1, c1, r2, c2) in enumerate(ar):
        eid[frozenset((r1 * L + c1, r2 * L + c2))] = i
    tours = kt.knight_tours(6, 10**6, seed=0)
    assert len(tours) == 9862
    T = len(tours)
    bits = np.zeros((T, E), dtype=np.uint8)
    for k, t in enumerate(tours):
        for a, b in zip(t, np.roll(t, -1)):
            bits[k, eid[frozenset((int(a), int(b)))]] = 1
    assert (bits.sum(1) == 36).all()
    pesos = (1 << np.arange(E, dtype=object))
    chave = [int(sum(int(x) for x in pesos[bits[k].astype(bool)])) for k in range(T)]
    idx = {m: k for k, m in enumerate(chave)}
    assert len(idx) == T
    aobs = arestas_observadas(R, L, ar)
    F = observaveis(bits, ar, aobs).astype(float)
    nomes = nomes_obs(aobs)
    print(f"[{time.time()-t0:.1f}s] 9862 tours, observáveis prontos")

    def resolve(aplica, rotulo):
        """aplica(x) = P x. Retorna lacuna e τ exatos."""
        op = sla.LinearOperator((T, T), matvec=aplica, dtype=float)
        lam = sla.eigsh(op, k=3, which="LA", tol=1e-10, maxiter=100000)[0]
        lam = np.sort(lam)[::-1]
        IminusP = sla.LinearOperator((T, T), matvec=lambda x: x - aplica(x), dtype=float)
        taus = {}
        for j, nm in enumerate(nomes):
            g = F[:, j] - F[:, j].mean()
            if np.allclose(g, 0):
                continue
            y, info = sla.cg(IminusP, g, rtol=1e-11, maxiter=200000)
            assert info == 0, (rotulo, nm, info)
            taus[nm] = float((g @ (y + aplica(y))) / (g @ g))
        return {"autovalores_topo": [float(x) for x in lam], "t_rel": float(1 / (1 - lam[1])),
                "tau_int": taus, "pior_tau": max(taus.values())}

    res = {"tours": T, "observaveis": nomes, "reencaixe": {}}
    for c in range(1, 6):
        janelas = []
        for a in range(0, L - c + 1):
            livre = np.array([(a <= c1 < a + c) or (a <= c2 < a + c) for (_, c1, _, c2) in ar])
            k = bits[:, ~livre]
            _, inv, cnt = np.unique(k, axis=0, return_inverse=True, return_counts=True)
            janelas.append((inv.ravel(), cnt))
        # componentes
        Asp = sp.lil_matrix((T, T))
        rows, cols = [], []
        for inv, cnt in janelas:
            ordem = np.argsort(inv, kind="stable")
            # liga cada tour ao primeiro da sua classe
            prim = {}
            for k in ordem:
                g = inv[k]
                if g in prim:
                    rows.append(prim[g]); cols.append(k)
                else:
                    prim[g] = k
        G = sp.coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(T, T))
        ncomp, _ = sp.csgraph.connected_components(G, directed=False)

        def aplica(x, janelas=janelas):
            y = np.zeros_like(x)
            for inv, cnt in janelas:
                s = np.bincount(inv, weights=x, minlength=len(cnt))
                y += (s / cnt)[inv]
            return y / len(janelas)

        tam = np.concatenate([cnt[inv] for inv, cnt in janelas])
        r = {"janelas": len(janelas), "componentes": int(ncomp),
             "preenchimentos_medio_por_movimento": float(tam.mean()),
             "preenchimentos_max": int(tam.max())}
        if ncomp == 1:
            r.update(resolve(aplica, f"c={c}"))
        res["reencaixe"][f"c={c}"] = r
        print(f"[{time.time()-t0:.1f}s] c={c}: {r}")

    # cadeia de flips exata
    from cadeia_numba import Grafo
    g = Grafo(6)
    c1, c2, kk = g.ciclos((4, 6))
    # converte numeração do Grafo para a nossa
    mapa = np.array([eid[frozenset((int(u), int(w)))] for u, w in g.ends])
    nC = len(kk)
    m1 = [sum(1 << int(mapa[e]) for e in c1[i, :kk[i]]) for i in range(nC)]
    m2 = [sum(1 << int(mapa[e]) for e in c2[i, :kk[i]]) for i in range(nC)]
    rows, cols = [], []
    for k, m in enumerate(chave):
        for i in range(nC):
            a, b = m1[i], m2[i]
            if (m & a) == a and (m & b) == 0:
                n = m ^ a ^ b
            elif (m & b) == b and (m & a) == 0:
                n = m ^ a ^ b
            else:
                continue
            j = idx.get(n)
            if j is not None:
                rows.append(k); cols.append(j)
    Pm = sp.coo_matrix((np.full(len(rows), 1.0 / nC), (rows, cols)), shape=(T, T)).tocsr()
    fica = 1 - np.asarray(Pm.sum(1)).ravel()
    assert abs((Pm - Pm.T).max()) < 1e-15
    rf = resolve(lambda x: Pm @ x + fica * x, "flips")
    rf["ciclos"] = int(nC)
    rf["aceitacao_media"] = float(1 - fica.mean())
    res["flips_propostas"] = rf
    print(f"[{time.time()-t0:.1f}s] flips: t_rel={rf['t_rel']:.1f} pior τ={rf['pior_tau']:.1f} propostas")
    json.dump(res, open(AQUI / "analise_exata_6x6.json", "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()
