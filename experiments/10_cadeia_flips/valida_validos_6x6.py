"""valida_validos_6x6.py — valida a cadeia de flips válidos (cadeia_validos.py) contra o 6×6 exato.

1. regressão: o solver enumera exatamente 9862 tours;
2. estado incremental (contadores de alternância, lista de alternantes, lista de
   válidos, ordem/pos) × recálculo do zero com a checagem de cadeia_numba, em
   centenas de estados visitados por 16 cadeias;
3. amostras × uniforme exata: TV (contra o i.i.d. ideal de mesmo N), as 4
   classes (#H+ mod 2, #V+ mod 2), as marginais por aresta; e a média de |A(T)|
   amostrada × a exata (13,7465), que testa a correção de MH (sem ela a cadeia
   amostraria ∝ |A(T)| e a média seria maior).

Uso: python valida_validos_6x6.py [--N 1000000] [--a-cada 100]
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
import time
from collections import Counter

import numba
import numpy as np

import knight_tours as kt
from cadeia_numba import Grafo
from cadeia_validos import MotorValidos

AQUI = _pathlib.Path(__file__).resolve().parent
n = 6

ap = argparse.ArgumentParser()
ap.add_argument("--N", type=int, default=1_000_000)
ap.add_argument("--a-cada", type=int, default=100)
ap.add_argument("--cadeias", type=int, default=16)
ap.add_argument("--semente", type=int, default=21)
ap.add_argument("--sem-confere", action="store_true")
a = ap.parse_args()
NCH = a.cadeias

t0 = time.time()
tours = kt.knight_tours(n, 100000, seed=42)
assert len(tours) == 9862, len(tours)
print(f"[regressão] 6×6: {len(tours)} tours ({time.time()-t0:.1f}s)")
g = Grafo(n)
obs = (g.modo("H+").astype(np.uint32) << 0) | (g.modo("V+").astype(np.uint32) << 1)
TE = np.array([g.arestas_de_tour(t) for t in tours])
ID = {te.tobytes(): i for i, te in enumerate(TE)}
classe_exata = np.stack([(TE[:, g.modo("H+")].sum(1) % 2), (TE[:, g.modo("V+")].sum(1) % 2)], 1)
cls_ex = Counter(map(tuple, classe_exata.tolist()))
marg_exata = TE.mean(0)
NT = len(tours)
res = {"n": n, "cadeias": NCH, "a_cada": a.a_cada}

rng = np.random.default_rng(a.semente)
iniciais = [tours[i] for i in rng.choice(NT, NCH, replace=False)]

# ---------------------------------------------------------------- 2. estado incremental
if not a.sem_confere:
    m = MotorValidos(n, iniciais, obs, semente=a.semente)
    t0 = time.time()
    disc = 0
    nest = 300
    for _ in range(nest):
        m.corre(37)
        disc += m.confere()
    print(f"[estado incremental] {nest * NCH} estados conferidos do zero: {disc} discrepâncias ({time.time()-t0:.1f}s)")
    assert disc == 0
    res["confere"] = {"estados": nest * NCH, "discrepancias": disc}

# ---------------------------------------------------------------- 3. amostras × exato
# |A(T)| exato de cada tour, pela própria inicialização (grau no grafo de flips)
grau_exato_medio = 13.746501723788278   # 14_geometria_flips/dados/m2_dimensao_cubo_local.json


def tv_iid(N, reps=20, semente=7):
    r = np.random.default_rng(semente)
    return float(np.mean([0.5 * np.abs(np.bincount(r.integers(NT, size=N), minlength=NT) / N - 1 / NT).sum()
                          for _ in range(reps)]))


por = a.N // NCH
mm = MotorValidos(n, iniciais, obs, semente=a.semente + 1)
mm.corre(5_000)                                           # aquecimento (≫ τ)
t0 = time.time()
out, grau = mm.amostra_mascaras(por * a.a_cada, a.a_cada)
dt = time.time() - t0
out = out.reshape(-1, g.W)
ids = np.empty(len(out), dtype=np.int64)
for i, w in enumerate(out):
    ids[i] = ID[g.desempacota(w).tobytes()]
cont = np.bincount(ids, minlength=NT)
tv = 0.5 * np.abs(cont / len(ids) - 1 / NT).sum()
cl = Counter(map(tuple, classe_exata[ids].tolist()))
chi = sum((cl[k] - len(ids) * cls_ex[k] / NT) ** 2 / (len(ids) * cls_ex[k] / NT) for k in cls_ex)
dmarg = float(np.abs(TE[ids].mean(0) - marg_exata).max())
ref = tv_iid(len(ids))
gm = float(grau.mean())
acc = mm.aceitos.sum() / ((por * a.a_cada + 5000) * NCH)
print(f"[amostras] N={len(ids)} espaçamento={a.a_cada} propostas: distintos={int((cont > 0).sum())}  "
      f"TV={tv:.4f} (i.i.d. ideal {ref:.4f})  classes: "
      + ", ".join(f"{k[0]}{k[1]}={cl[k]/len(ids):.4f}" for k in sorted(cls_ex))
      + " (exato " + ", ".join(f"{cls_ex[k]/NT:.4f}" for k in sorted(cls_ex)) + f")  χ²(3gl)={chi:.2f}  "
      f"erro marginal máx={dmarg:.4f}  |A| médio={gm:.4f} (exato {grau_exato_medio:.4f})  "
      f"aceitação={100*acc:.2f}%  ({dt:.1f}s, {NCH} threads)")
res["amostra"] = {"N": len(ids), "distintos": int((cont > 0).sum()), "TV": tv, "TV_iid": ref,
                  "classes": {f"{x}{y}": cl[(x, y)] / len(ids) for (x, y) in cls_ex},
                  "classes_exatas": {f"{x}{y}": cls_ex[(x, y)] / NT for (x, y) in cls_ex},
                  "chi2_classes": chi, "erro_marginal_max": dmarg,
                  "grau_medio_amostrado": gm, "grau_medio_exato": grau_exato_medio,
                  "aceitacao": float(acc), "segundos": dt}
nome = f"valida_validos_6x6_N{a.N}_a{a.a_cada}.json"
json.dump(res, open(AQUI / "resultados" / nome, "w"), indent=1, ensure_ascii=False)
print(f"salvo em resultados/{nome}")
