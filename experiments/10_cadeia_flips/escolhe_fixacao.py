"""escolhe_fixacao.py — Escolhe a fixação parcial (τ*, S) para a interpolação no n×n.

τ* = estado de uma cadeia livre depois de `mistura` propostas (partindo de um tour do solver).
S_k = arestas com as duas pontas entre as k primeiras casas (ordem linha a linha);
com --invertida, entre as k ÚLTIMAS casas (região do lado oposto do tabuleiro).
A = S_k − τ* (proibidas), B = S_k ∩ τ* (forçadas). Z(0) = nº EXATO de tours que
concordam com τ* em S_k, contado por c/conta_z0.c.

Bisseção em k até Z(0) ∈ [zmin, zmax]. Contagem que estoura `limite` conta como
"grande demais" (k aumenta).

Uso: python escolhe_fixacao.py <n> <semente> [--zmin 1e5] [--zmax 1e7] [--limite 300]
"""
# --- bootstrap: torna core/ importavel a partir de qualquer subpasta ---
import sys as _sys, pathlib as _pathlib
for _anc in _pathlib.Path(__file__).resolve().parents:
    if (_anc / "core").is_dir() and (_anc / "pyproject.toml").exists():
        _sys.path.insert(0, str(_anc / "core"))
        break
# --- fim do bootstrap ---
_sys.path.insert(0, str(_pathlib.Path(__file__).resolve().parent))

import argparse
import json

import numpy as np

import knight_tours as kt
from cadeia_numba import Grafo, Motor
from conta_z0 import conta_evitando_c

AQUI = _pathlib.Path(__file__).resolve().parent

ap = argparse.ArgumentParser()
ap.add_argument("n", type=int)
ap.add_argument("semente", type=int)
ap.add_argument("--zmin", type=float, default=1e5)
ap.add_argument("--zmax", type=float, default=1e7)
ap.add_argument("--limite", type=int, default=300)
ap.add_argument("--mistura", type=float, default=2e8)
ap.add_argument("--invertida", action="store_true")
a = ap.parse_args()
n = a.n
g = Grafo(n)
m = Motor(n, kt.knight_tours(n, 1, seed=a.semente), None, semente=a.semente)
m.corre(int(a.mistura))
ref = m.ch.te[0].copy()
print(f"{n}×{n}: τ* após {a.mistura:.0e} propostas da cadeia livre (semente {a.semente})", flush=True)


def fixacao(k):
    lim = g.V - k
    if a.invertida:
        S = np.array([e for e, (u, w) in enumerate(g.ends) if u >= lim and w >= lim], dtype=int)
    else:
        S = np.array([e for e, (u, w) in enumerate(g.ends) if u < k and w < k], dtype=int)
    return S[ref[S] == 0], S[ref[S] == 1]


lo, hi = 0, g.V          # Z(0) decresce com k; procura k com zmin <= Z0 <= zmax
visto = {}
achado = None
while lo <= hi:
    k = (lo + hi) // 2
    A, B = fixacao(k)
    z, dt = conta_evitando_c(n, A.tolist(), B_lista=B.tolist(), limite=a.limite)
    visto[k] = z
    print(f"  k={k:3d}: |S|={len(A)+len(B):3d} (|A|={len(A)}, |B|={len(B)})  Z(0)={z}  ({dt:.0f}s)", flush=True)
    if z is None or z > a.zmax:
        lo = k + 1
    elif z < a.zmin:
        hi = k - 1
    else:
        achado = k
        break
if achado is None:
    raise SystemExit("nenhum k deu Z(0) na faixa pedida")
A, B = fixacao(achado)
out = {"n": n, "semente": a.semente, "k": achado, "invertida": a.invertida, "A_lista": A.tolist(), "B_lista": B.tolist(),
       "Z0": int(visto[achado]), "tour_ref": np.flatnonzero(ref).tolist(), "sondagem": {str(k): v for k, v in visto.items()}}
arq = AQUI / "dados" / f"fixacao_{n}_s{a.semente}{'_inv' if a.invertida else ''}.json"
json.dump(out, open(arq, "w"))
print(f"salvo {arq.name}: k={achado}, |S|={len(A)+len(B)}, Z(0)={visto[achado]}")
