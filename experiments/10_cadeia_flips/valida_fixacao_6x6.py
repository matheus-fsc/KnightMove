"""valida_fixacao_6x6.py — Valida, contra a verdade exata do 6×6, a interpolação com fixação parcial.

τ* = um tour de referência; S = arestas com as duas pontas nas k primeiras casas (ordem linha a linha).
A = S − τ* (proibidas), B = S ∩ τ* (forçadas), K(τ) = |τ ∩ A| + |B − τ| = discordâncias com τ* em S.
Confere:
  1. Z(0) do contador em C = nº exato de tours que concordam com τ* em S;
  2. P_λ(K) da cadeia ponderada = a_K λ^K / Z(λ), com a_K exato (enumeração);
  3. WHAM sobre uma escada recupera N = 9862.
"""
# --- bootstrap: torna core/ importavel a partir de qualquer subpasta ---
import sys as _sys, pathlib as _pathlib
for _anc in _pathlib.Path(__file__).resolve().parents:
    if (_anc / "core").is_dir() and (_anc / "pyproject.toml").exists():
        _sys.path.insert(0, str(_anc / "core"))
        break
# --- fim do bootstrap ---
_sys.path.insert(0, str(_pathlib.Path(__file__).resolve().parent))

import json, math
import numpy as np
import knight_tours as kt
from cadeia_numba import Grafo, Motor
from conta_z0 import conta_evitando_c
from interp2 import est_wham

AQUI = _pathlib.Path(__file__).resolve().parent
n = 6
g = Grafo(n)
ts = kt.knight_tours(n, 100000, seed=42)
assert len(ts) == 9862
TE = np.array([g.arestas_de_tour(t) for t in ts])
ref = TE[1234]
k = 16
S = np.array([e for e, (u, w) in enumerate(g.ends) if u < k and w < k])
A = S[ref[S] == 0]; B = S[ref[S] == 1]
Kex = TE[:, A].sum(1) + len(B) - TE[:, B].sum(1)
aK = np.bincount(Kex, minlength=len(S) + 1)
z0, _ = conta_evitando_c(n, A, B_lista=B)
print(f"|S|={len(S)} |A|={len(A)} |B|={len(B)}  Z(0): C={z0}  exato={aK[0]}  {'OK' if z0 == aK[0] else 'DIVERGE'}")
assert z0 == aK[0]
obs = np.zeros(g.E, dtype=np.uint32); obs[A] |= 1; obs[B] |= 2

def roda(lams, passos, a_cada=200, semente=3):
    nch = len(lams)
    rng = np.random.default_rng(semente)
    m = Motor(n, [ts[i] for i in rng.choice(len(ts), nch)], obs, semente=semente, logl=np.log(lams))
    m.corre(200_000)
    reg = m.corre(passos, a_cada)
    return reg[:, :, 0] + len(B) - reg[:, :, 1]

res = {"Z0": int(z0), "aK_exato": aK.tolist()}
# 2. distribuição de K em λ fixo
for lam in (1.0, 0.3, 0.05):
    K = roda([lam] * 8, 5_000_000).ravel()
    emp = np.bincount(K, minlength=len(aK)) / len(K)
    ex = aK * lam ** np.arange(len(aK)); ex = ex / ex.sum()
    tv = 0.5 * np.abs(emp - ex).sum()
    print(f"λ={lam}: P(K) cadeia vs exata, TV={tv:.4f}   P(K=0) {emp[0]:.4f} vs {ex[0]:.4f}   ⟨K⟩ {K.mean():.3f} vs {(ex*np.arange(len(ex))).sum():.3f}")
    res[f"tv_lambda_{lam}"] = float(tv)
# 3. WHAM numa escada
lam = 0.8 ** np.arange(16)
K = roda(np.repeat(lam, 2), 5_000_000)
Kmax = len(S) + 1
H = np.zeros((len(lam), Kmax), dtype=np.int64)
for c in range(K.shape[0]):
    H[c // 2] += np.bincount(K[c], minlength=Kmax)
lN = est_wham(H, np.log(lam))
N = z0 * math.exp(lN)
print(f"WHAM: N = {N:.1f}  (exato 9862, desvio {100*(N/9862-1):+.2f}%)")
res["N_wham"] = N
json.dump(res, open(AQUI / "resultados" / "valida_fixacao_6x6.json", "w"), indent=1)
