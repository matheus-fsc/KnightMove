"""valida_6x6.py — Tarefa 1: valida a cadeia em Numba contra a verdade exata do 6×6.

1. regressão: o solver enumera exatamente 9862 tours;
2. checagem local O(1) de "ciclo único" × caminhada completa, em todos os flips
   aplicáveis de centenas de tours visitados;
3. velocidade: propostas/s com 1 thread e com todas;
4. amostras da cadeia × uniforme exata: TV (comparada com o i.i.d. ideal de
   mesmo N), as 4 classes (#H+ mod 2, #V+ mod 2) e as marginais por aresta.

Uso: python valida_6x6.py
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
import time
from collections import Counter

import numba
import numpy as np

import knight_tours as kt
from cadeia_numba import Motor, verifica_checagem_local

AQUI = _pathlib.Path(__file__).resolve().parent
n = 6
NTH = numba.config.NUMBA_NUM_THREADS

t0 = time.time()
tours = kt.knight_tours(n, 100000, seed=42)
assert len(tours) == 9862, len(tours)
print(f"[regressão] 6×6: {len(tours)} tours ({time.time()-t0:.1f}s)")

# observáveis: bit 0 = H+, bit 1 = V+
from cadeia_numba import Grafo
g = Grafo(n)
obs = (g.modo("H+").astype(np.uint32) << 0) | (g.modo("V+").astype(np.uint32) << 1)

TE = np.array([g.arestas_de_tour(t) for t in tours])                 # (9862, 80)
chave = lambda te: te.tobytes()
ID = {chave(te): i for i, te in enumerate(TE)}
classe_exata = np.stack([(TE[:, g.modo("H+")].sum(1) % 2), (TE[:, g.modo("V+")].sum(1) % 2)], 1)
cls_ex = Counter(map(tuple, classe_exata.tolist()))
print(f"[exato] classes (H+,V+): " + ", ".join(f"{k[0]}{k[1]}={cls_ex[k]}" for k in sorted(cls_ex)))
marg_exata = TE.mean(0)
NT = len(tours)

res = {"n": n, "threads": NTH, "classes_exatas": {f"{a}{b}": v for (a, b), v in cls_ex.items()}}

# ---------------------------------------------------------------- 2. checagem local
rng = np.random.default_rng(1)
iniciais = [tours[i] for i in rng.choice(NT, NTH, replace=False)]
m = Motor(n, iniciais, obs, semente=1)
print(f"[ciclos] {len(m.kk)} ciclos: {int((m.kk == 2).sum())} 4-ciclos, {int((m.kk == 3).sum())} hexágonos")
t0 = time.time()
apl, div = verifica_checagem_local(m, n_estados=100, passos_entre=997)
print(f"[checagem local] {apl} flips aplicáveis conferidos, {div} divergências ({time.time()-t0:.1f}s)")
assert div == 0
res["checagem_local"] = {"aplicaveis": apl, "divergencias": div}

# ---------------------------------------------------------------- 3. velocidade
m.corre(10_000)  # aquece o JIT
P = 20_000_000
numba.set_num_threads(1)
m1 = Motor(n, iniciais[:1], obs, semente=2)
m1.corre(10_000)
t0 = time.time(); m1.corre(P); dt1 = time.time() - t0
numba.set_num_threads(NTH)
t0 = time.time(); a0 = m.ch.aceitos.sum(); m.corre(P); dt = time.time() - t0
taxa = (m.ch.aceitos.sum() - a0) / (P * NTH)
print(f"[velocidade] 1 thread: {P/dt1:.3e} propostas/s | {NTH} threads: {P*NTH/dt:.3e} propostas/s "
      f"({P/dt:.3e}/thread) | aceitação {100*taxa:.2f}% | Python de referência: ~7e5/s")
res["velocidade"] = {"uma_thread": P / dt1, "total": P * NTH / dt, "aceitacao": taxa}

# ---------------------------------------------------------------- 4. amostras × exato
def tv_iid(N, reps=20, semente=7):
    r = np.random.default_rng(semente)
    return float(np.mean([0.5 * np.abs(np.bincount(r.integers(NT, size=N), minlength=NT) / N - 1 / NT).sum()
                          for _ in range(reps)]))

def mede(nome, N, a_cada, semente):
    por = N // NTH
    mm = Motor(n, iniciais, obs, semente=semente)
    mm.corre(200_000)                                     # aquecimento
    t0 = time.time()
    out = mm.amostra_mascaras(por * a_cada, a_cada).reshape(-1, g.W)
    dt = time.time() - t0
    ids = np.empty(len(out), dtype=np.int64)
    for i, w in enumerate(out):
        ids[i] = ID[chave(g.desempacota(w))]
    cont = np.bincount(ids, minlength=NT)
    tv = 0.5 * np.abs(cont / len(ids) - 1 / NT).sum()
    cl = Counter(map(tuple, classe_exata[ids].tolist()))
    # qui-quadrado das 4 classes contra as proporções exatas (3 gl)
    chi = sum((cl[k] - len(ids) * cls_ex[k] / NT) ** 2 / (len(ids) * cls_ex[k] / NT) for k in cls_ex)
    dmarg = float(np.abs(TE[ids].mean(0) - marg_exata).max())
    ref = tv_iid(len(ids))
    print(f"[{nome}] N={len(ids)} espaçamento={a_cada}: distintos={int((cont > 0).sum())}  TV={tv:.4f} "
          f"(i.i.d. ideal {ref:.4f})  classes: " + ", ".join(f"{k[0]}{k[1]}={cl[k]/len(ids):.4f}" for k in sorted(cls_ex))
          + f" (exato " + ", ".join(f"{cls_ex[k]/NT:.4f}" for k in sorted(cls_ex)) + f")  χ²(3gl)={chi:.2f}  "
          f"erro marginal máx={dmarg:.4f}  ({dt:.1f}s)")
    return {"N": len(ids), "a_cada": a_cada, "distintos": int((cont > 0).sum()), "TV": tv, "TV_iid": ref,
            "classes": {f"{a}{b}": cl[(a, b)] / len(ids) for (a, b) in cls_ex}, "chi2_classes": chi,
            "erro_marginal_max": dmarg}

res["amostra_10k"] = mede("10k", 10_000, 2000, 11)
res["amostra_1M"] = mede("1M", 1_000_000, 2000, 12)

json.dump(res, open(AQUI / "resultados" / "valida_6x6.json", "w"), indent=1, ensure_ascii=False)
print("salvo em resultados/valida_6x6.json")
