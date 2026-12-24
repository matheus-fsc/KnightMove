"""analise_janelas_kxk_6x6.py — irredutibilidade e mistura EXATAS do reencaixe com janela k×k no 6×6.

Mesma conta de analise_exata_6x6.py, mas com janelas quadradas k×k (canto superior esquerdo uniforme
entre as (7-k)² posições), que é o formato que interessa para n×n. Serve para saber se janelas
pequenas dentro de um quadrado ligam todos os tours (no 6×6, faixas de 1 coluna NÃO ligam).

Uso: python analise_janelas_kxk_6x6.py  →  analise_janelas_kxk_6x6.json
"""
# --- bootstrap: torna core/ importavel a partir de qualquer subpasta ---
import sys as _sys, pathlib as _pathlib
for _anc in _pathlib.Path(__file__).resolve().parents:
    if (_anc / "core").is_dir() and (_anc / "pyproject.toml").exists():
        _sys.path.insert(0, str(_anc / "core"))
        break
# --- fim do bootstrap ---
_sys.path.insert(0, str(_pathlib.Path(__file__).resolve().parent))

import json

import numpy as np
import scipy.sparse as sp
import scipy.sparse.csgraph  # noqa: F401
import scipy.sparse.linalg as sla

import knight_tours as kt
from comum import AQUI, tabela_arestas, arestas_observadas, observaveis, nomes_obs

n = 6


def main():
    ar = tabela_arestas(n, n)
    E = len(ar)
    eid = {frozenset((r1 * n + c1, r2 * n + c2)): i for i, (r1, c1, r2, c2) in enumerate(ar)}
    tours = kt.knight_tours(n, 10**6, seed=0)
    T = len(tours)
    assert T == 9862
    bits = np.zeros((T, E), dtype=np.uint8)
    for k, t in enumerate(tours):
        for a, b in zip(t, np.roll(t, -1)):
            bits[k, eid[frozenset((int(a), int(b)))]] = 1
    aobs = arestas_observadas(n, n, ar)
    F = observaveis(bits, ar, aobs).astype(float)
    nomes = nomes_obs(aobs)
    res = {"tours": T, "observaveis": nomes, "janelas_kxk": {}}
    for k in range(2, 6):
        janelas = []
        rows, cols = [], []
        for r0 in range(n - k + 1):
            for a in range(n - k + 1):
                dentro = lambda r, c: r0 <= r < r0 + k and a <= c < a + k
                livre = np.array([dentro(r1, c1) or dentro(r2, c2) for (r1, c1, r2, c2) in ar])
                _, inv, cnt = np.unique(bits[:, ~livre], axis=0, return_inverse=True, return_counts=True)
                inv = inv.ravel()
                janelas.append((inv, cnt))
                prim = {}
                for t in range(T):
                    g = inv[t]
                    if g in prim:
                        rows.append(prim[g]); cols.append(t)
                    else:
                        prim[g] = t
        G = sp.coo_matrix((np.ones(len(rows)), (rows, cols)), shape=(T, T))
        ncomp, lab = sp.csgraph.connected_components(G, directed=False)
        tam = np.concatenate([cnt[inv] for inv, cnt in janelas])
        r = {"posicoes": len(janelas), "componentes": int(ncomp),
             "maior_componente": int(np.bincount(lab).max()),
             "preenchimentos_medio_por_movimento": float(tam.mean())}
        if ncomp == 1:
            def aplica(x, janelas=janelas):
                y = np.zeros_like(x)
                for inv, cnt in janelas:
                    y += (np.bincount(inv, weights=x, minlength=len(cnt)) / cnt)[inv]
                return y / len(janelas)
            op = sla.LinearOperator((T, T), matvec=aplica, dtype=float)
            lam = np.sort(sla.eigsh(op, k=3, which="LA", tol=1e-10, maxiter=100000)[0])[::-1]
            IP = sla.LinearOperator((T, T), matvec=lambda x: x - aplica(x), dtype=float)
            taus = {}
            for j, nm in enumerate(nomes):
                g = F[:, j] - F[:, j].mean()
                y, info = sla.cg(IP, g, rtol=1e-11, maxiter=200000)
                assert info == 0
                taus[nm] = float((g @ (y + aplica(y))) / (g @ g))
            r.update({"t_rel": float(1 / (1 - lam[1])), "tau_int": taus, "pior_tau": max(taus.values())})
        res["janelas_kxk"][f"k={k}"] = r
        print(k, r)
    json.dump(res, open(AQUI / "analise_janelas_kxk_6x6.json", "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()
