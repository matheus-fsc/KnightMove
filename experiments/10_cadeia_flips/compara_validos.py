"""compara_validos.py — cadeia atual (cadeia_numba.Motor) × cadeia de flips válidos (cadeia_validos.MotorValidos).

Mesma máquina, mesmo n, mesmos observáveis de mistura.py (#H+, #V+ e 10 arestas),
mesmas partidas (tours do solver com sementes 0..C-1). Com 1 thread (as C cadeias
rodam em série no mesmo thread):
  - tempo por proposta, aceitação;
  - τ_int de cada observável (janela de Sokal, segunda metade de cada cadeia), em
    propostas; pior τ_int;
  - segundos por amostra efetivamente independente = pior τ_int × tempo por proposta.
Depois, vazão com todos os threads (C_mt cadeias), só para ver a escala.

Uso: python compara_validos.py <n> [--p-antiga P] [--p-nova P] [--cadeias C]
Saída: resultados/compara_validos_<n>.json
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

import numba
import numpy as np

import knight_tours as kt
from cadeia_numba import Grafo, Motor
from cadeia_validos import MotorValidos
from interp import tau_int

AQUI = _pathlib.Path(__file__).resolve().parent
NTH = numba.config.NUMBA_NUM_THREADS

PADRAO = {  # (propostas por cadeia antiga, a_cada antiga, propostas por cadeia nova, a_cada nova)
    6: (50_000_000, 100, 2_000_000, 1),
    8: (50_000_000, 100, 800_000, 1),
    10: (50_000_000, 100, 400_000, 1),
}


def mede(motor, P, A, nomes):
    numba.set_num_threads(1)
    nch = motor.te.shape[0] if hasattr(motor, "te") else motor.ch.te.shape[0]
    motor.corre(2000)                 # aquece o JIT e sai do estado inicial
    ac0 = (motor.aceitos if hasattr(motor, "aceitos") else motor.ch.aceitos).sum()
    t0 = time.time()
    reg = motor.corre(P, A)
    dt = time.time() - t0
    ac = (motor.aceitos if hasattr(motor, "aceitos") else motor.ch.aceitos).sum() - ac0
    tprop = dt / (P * nch)
    obs = {}
    pior = 0.0
    for j, nm in enumerate(nomes):
        ts = [tau_int(c[len(c) // 2:]) * A for c in reg[:, :, j]]
        if all(math.isnan(t) for t in ts):
            continue
        mt = float(np.nanmax(ts))
        obs[nm] = {"tau_mediana": float(np.nanmedian(ts)), "tau_max": mt}
        pior = max(pior, mt)
    return {"propostas_por_cadeia": P, "a_cada": A, "cadeias": nch, "segundos": dt,
            "tempo_por_proposta_s": tprop, "propostas_por_s": 1 / tprop,
            "aceitacao": float(ac / (P * nch)), "pior_tau_propostas": pior,
            "pior_tau_segundos": pior * tprop, "obs": obs,
            "registros_por_tau_min": float(P / 2 / max(pior, 1))}


def vazao_mt(fabrica, P):
    numba.set_num_threads(NTH)
    m = fabrica()
    m.corre(1000)
    t0 = time.time()
    m.corre(P)
    dt = time.time() - t0
    nch = m.te.shape[0] if hasattr(m, "te") else m.ch.te.shape[0]
    return P * nch / dt


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("n", type=int)
    ap.add_argument("--p-antiga", type=int)
    ap.add_argument("--p-nova", type=int)
    ap.add_argument("--cadeias", type=int, default=4)
    ap.add_argument("--sem-mt", action="store_true")
    a = ap.parse_args()
    n = a.n
    Pa, Aa, Pn, An = PADRAO[n]
    Pa = a.p_antiga or Pa
    Pn = a.p_nova or Pn
    g = Grafo(n)
    arestas = list(range(5, g.E, g.E // 10))[:10]
    obs = g.modo("H+").astype(np.uint32) | (g.modo("V+").astype(np.uint32) << 1)
    for j, e in enumerate(arestas):
        obs[e] |= np.uint32(1 << (2 + j))
    nomes = ["#H+", "#V+"] + [f"aresta {e}" for e in arestas]
    tours = [kt.knight_tours(n, 1, seed=s)[0] for s in range(a.cadeias)]

    res = {"n": n, "threads_mt": NTH, "observaveis": nomes}
    for nome, fab, P, A in (("antiga", lambda: Motor(n, tours, obs, semente=3), Pa, Aa),
                            ("validos", lambda: MotorValidos(n, tours, obs, semente=3), Pn, An)):
        r = mede(fab(), P, A, nomes)
        res[nome] = r
        print(f"[{n}×{n} {nome:7s}] 1 thread: {r['propostas_por_s']:.3e} prop/s "
              f"({1e6*r['tempo_por_proposta_s']:.3f} µs/prop), aceitação {100*r['aceitacao']:.2f}%, "
              f"pior τ_int = {r['pior_tau_propostas']:.1f} propostas = {1e6*r['pior_tau_segundos']:.1f} µs "
              f"por amostra independente ({r['registros_por_tau_min']:.0f} τ por cadeia; {r['segundos']:.1f}s)")
        for nm, o in r["obs"].items():
            print(f"      {nm:12s} τ mediana {o['tau_mediana']:9.1f}  máx {o['tau_max']:9.1f}")
    ra, rv = res["antiga"], res["validos"]
    res["razao_segundos_por_amostra_validos_sobre_antiga"] = rv["pior_tau_segundos"] / ra["pior_tau_segundos"]
    res["razao_tau_em_flips_aceitos_validos_sobre_antiga"] = (
        (rv["pior_tau_propostas"] * rv["aceitacao"]) / (ra["pior_tau_propostas"] * ra["aceitacao"]))
    print(f"[{n}×{n}] segundos por amostra independente: válidos / antiga = "
          f"{res['razao_segundos_por_amostra_validos_sobre_antiga']:.2f}  "
          f"(τ medido em flips aceitos: válidos / antiga = {res['razao_tau_em_flips_aceitos_validos_sobre_antiga']:.2f})")
    if not a.sem_mt:
        tm = [kt.knight_tours(n, 1, seed=s % a.cadeias)[0] for s in range(NTH)]
        va = vazao_mt(lambda: Motor(n, tm, obs, semente=5), 20_000_000)
        vv = vazao_mt(lambda: MotorValidos(n, tm, obs, semente=5), max(Pn // 10, 50_000))
        res["mt"] = {"antiga_prop_s": va, "validos_prop_s": vv,
                     "escala_antiga": va / ra["propostas_por_s"], "escala_validos": vv / rv["propostas_por_s"]}
        print(f"[{n}×{n}] {NTH} threads: antiga {va:.3e} prop/s ({va/ra['propostas_por_s']:.1f}×), "
              f"válidos {vv:.3e} prop/s ({vv/rv['propostas_por_s']:.1f}×)")
    json.dump(res, open(AQUI / "resultados" / f"compara_validos_{n}.json", "w"), indent=1, ensure_ascii=False)
    print(f"salvo em resultados/compara_validos_{n}.json")
