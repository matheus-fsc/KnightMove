"""mistura.py — Diagnóstico empírico de mistura da cadeia LIVRE no n×n.

16 cadeias, cada uma partindo de um tour diferente (sementes distintas do solver),
sem aquecimento descartado no início dos registros: a primeira metade é
descartada nas estatísticas. Observáveis: #H+, #V+ e 10 arestas espalhadas.
Reporta τ_int (janela de Sokal) em propostas e R-hat de Gelman-Rubin.

Isto é EVIDÊNCIA empírica de mistura, não prova de ergodicidade.

Uso: python mistura.py <n> [--passos P] [--a-cada A]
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
import math
import time

import numpy as np

import knight_tours as kt
from cadeia_numba import Grafo, Motor
from interp import tau_int

AQUI = _pathlib.Path(__file__).resolve().parent


def rhat(cs):
    cs = np.array([c[len(c) // 2:] for c in cs], dtype=float)
    k = cs.shape[1]
    W = cs.var(1, ddof=1).mean()
    B = k * cs.mean(1).var(ddof=1)
    return math.sqrt(((k - 1) / k * W + B / k) / W) if W > 0 else float("nan")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("n", type=int)
    ap.add_argument("--passos", type=float, default=5e8)
    ap.add_argument("--a-cada", type=int, default=1000)
    ap.add_argument("--cadeias", type=int, default=16)
    a = ap.parse_args()
    n, P, A, nch = a.n, int(a.passos), a.a_cada, a.cadeias
    g = Grafo(n)
    arestas = list(range(5, g.E, g.E // 10))[:10]
    obs = g.modo("H+").astype(np.uint32) | (g.modo("V+").astype(np.uint32) << 1)
    for j, e in enumerate(arestas):
        obs[e] |= np.uint32(1 << (2 + j))
    nomes = ["#H+", "#V+"] + [f"aresta {e}" for e in arestas]
    tours = [kt.knight_tours(n, 1, seed=s)[0] for s in range(nch)]
    distintos = len({g.arestas_de_tour(t).tobytes() for t in tours})
    m = Motor(n, tours, obs, semente=n)
    t0 = time.time()
    reg = m.corre(P, A)
    dt = time.time() - t0
    print(f"{n}×{n}: {nch} cadeias ({distintos} partidas distintas), {P:.1e} propostas cada, "
          f"{dt:.0f}s ({P*nch/dt:.2e}/s), aceitação {m.ch.aceitos.sum()/(P*nch)*100:.2f}%")
    res = {"n": n, "passos": P, "a_cada": A, "cadeias": nch, "partidas_distintas": distintos, "obs": {}}
    pior_t, pior_r = 0, 0
    for j, nm in enumerate(nomes):
        x = reg[:, :, j]
        ts = [tau_int(c[len(c) // 2:]) * A for c in x]
        r = rhat(list(x))
        mt = float(np.nanmax(ts))
        print(f"  {nm:12s} média={x[:, len(x[0])//2:].mean():7.3f}  τ_int mediana={np.nanmedian(ts):8.0f}  "
              f"máx={mt:8.0f} propostas   R-hat={r:.4f}")
        res["obs"][nm] = {"tau_mediana": float(np.nanmedian(ts)), "tau_max": mt, "rhat": r}
        if not math.isnan(mt):
            pior_t = max(pior_t, mt)
        if not math.isnan(r):
            pior_r = max(pior_r, r)
    print(f"  pior τ_int = {pior_t:.0f} propostas; pior R-hat = {pior_r:.4f}")
    res.update(pior_tau=pior_t, pior_rhat=pior_r, segundos=dt)
    json.dump(res, open(AQUI / "resultados" / f"mistura_{n}.json", "w"), indent=1, ensure_ascii=False)
