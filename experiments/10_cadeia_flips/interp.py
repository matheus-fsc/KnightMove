"""interp.py — Contagem de tours fechados por interpolação ponderada (annealing), só com a cadeia LIVRE.

Z(λ) = Σ_τ λ^{K(τ)},  K = |τ ∩ A|.   Z(1) = N.   Z(0) = nº de tours que evitam A (contado exato).
Escada fixa λ_k = r^k (k = 0..m, r = 0,8):
    Z(λ_{k+1}) / Z(λ_k) = E_{λ_k}[ r^K ]
    Z(λ_m) = Z(0) / P_{λ_m}(K = 0)
    N = Z(0) / ( P_{λ_m}(K=0) · Π_{k<m} E_{λ_k}[r^K] )

Diferenças em relação a referencia/interp8.py:
  - a escada é fixa ANTES da rodada (m dado), sem parada dependente dos dados;
  - cada λ tem as suas próprias R cadeias, todas rodando ao mesmo tempo (uma
    cadeia por thread, em fila), cada uma com o seu aquecimento;
  - erro por médias em lotes (100 lotes por cadeia), e as R cadeias de cada λ
    são comparadas entre si (χ²) como diagnóstico de mistura;
  - diagnóstico extra: a estimativa N_j usando cada degrau final j possível
    (todas estimam o mesmo N e devem concordar).

Uso: python interp.py <prep.json|prep.pkl> <semente> [--passos P] [--m M] [--R R] [--a-cada A]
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
import pickle
import time

import numpy as np

import knight_tours as kt
from cadeia_numba import Grafo, Motor

AQUI = _pathlib.Path(__file__).resolve().parent
N_EXATO = {6: 9862, 8: 13_267_364_410_532}  # 8×8: McKay (1997), tours fechados não orientados


def tau_int(x, c=5.0):
    """Tempo de autocorrelação integrado (janela automática de Sokal), em unidades de registro."""
    x = np.asarray(x, dtype=float)
    x = x - x.mean()
    v = x.var()
    if v == 0:
        return float("nan")
    f = np.fft.rfft(np.concatenate([x, np.zeros_like(x)]))
    ac = np.fft.irfft(f * np.conj(f))[: len(x)] / (v * len(x))
    t = 1.0
    for M in range(1, len(x)):
        t = 1 + 2 * ac[1: M + 1].sum()
        if M >= c * t:
            break
    return float(t)


def lotes(x, nl=100):
    """(média, erro padrão por médias em nl lotes)."""
    k = len(x) // nl
    m = x[: k * nl].reshape(nl, k).mean(1)
    return float(x.mean()), float(m.std(ddof=1) / math.sqrt(nl))


def carrega_prep(caminho):
    caminho = _pathlib.Path(caminho)
    if caminho.suffix == ".pkl":
        P = pickle.load(open(caminho, "rb"))
    else:
        P = json.load(open(caminho))
    return P


def roda(n, A_lista, Z0, semente, passos, m, R, a_cada, r=0.8, aquec=None, log=print):
    g = Grafo(n)
    nl = (m + 1) * R
    lam_idx = np.repeat(np.arange(m + 1), R)              # cadeia c -> degrau k
    logl = lam_idx * math.log(r)
    obs = np.zeros(g.E, dtype=np.uint32)
    obs[np.asarray(A_lista)] = 1                           # bit 0 = A
    tours = kt.knight_tours(n, nl, seed=semente)
    while len(tours) < nl:
        tours = tours + tours
    motor = Motor(n, tours[:nl], obs, semente=semente, logl=logl)
    aquec = passos // 10 if aquec is None else aquec
    t0 = time.time()
    motor.corre(aquec)
    reg = motor.corre(passos, a_cada)[:, :, 0]             # K ao longo do tempo, por cadeia
    dt = time.time() - t0
    tot = (aquec + passos) * nl
    log(f"  {nl} cadeias ({m+1} degraus × {R}), {passos:.2e} propostas cada + {aquec:.1e} de aquecimento: "
        f"{dt:.0f}s, {tot/dt:.2e} propostas/s")

    degraus = []
    for k in range(m + 1):
        cs = [c for c in range(nl) if lam_idx[c] == k]
        w_m, w_se, p_m, p_se, taus = [], [], [], [], []
        for c in cs:
            K = reg[c]
            a, b = lotes(r ** K.astype(float)); w_m.append(a); w_se.append(b)
            a, b = lotes((K == 0).astype(float)); p_m.append(a); p_se.append(b)
            taus.append(tau_int(K) * a_cada)
        w_m, w_se, p_m, p_se = map(np.array, (w_m, w_se, p_m, p_se))
        Ew, Ew_se = w_m.mean(), math.sqrt((w_se ** 2).sum()) / R
        P0, P0_se = p_m.mean(), math.sqrt((p_se ** 2).sum()) / R
        chi_w = float((((w_m - Ew) / w_se) ** 2).sum())   # R-1 gl
        degraus.append(dict(k=k, lam=r ** k, Ew=Ew, Ew_se=Ew_se, P0=P0, P0_se=P0_se,
                            chi2_cadeias_w=chi_w, tau_int_K=float(np.nanmax(taus)),
                            Kmedio=float(reg[cs].mean())))
        log(f"  λ={r**k:.4f}: E[r^K]={Ew:.5f}±{Ew_se:.5f}  P(K=0)={P0:.4f}±{P0_se:.4f}  "
            f"⟨K⟩={degraus[-1]['Kmedio']:.2f}  τ_int(K)≈{degraus[-1]['tau_int_K']:.0f} propostas  "
            f"χ²(entre cadeias, {R-1}gl)={chi_w:.2f}")

    # estimativa com o último degrau m, e diagnóstico N_j para todo j com P0_j >= 0,1
    def estima(j):
        lg = math.log(Z0) - sum(math.log(d["Ew"]) for d in degraus[:j]) - math.log(degraus[j]["P0"])
        var = sum((d["Ew_se"] / d["Ew"]) ** 2 for d in degraus[:j]) + (degraus[j]["P0_se"] / degraus[j]["P0"]) ** 2
        return math.exp(lg), math.sqrt(var)

    N, rel = estima(m)
    alternativas = {j: estima(j) for j in range(m + 1) if degraus[j]["P0"] >= 0.1}
    return dict(n=n, semente=semente, passos=passos, aquecimento=aquec, m=m, R=R, a_cada=a_cada, r=r,
                Z0=Z0, A=list(map(int, A_lista)), degraus=degraus, N=N, rel=rel,
                N_por_degrau_final={str(j): v for j, v in alternativas.items()}, segundos=dt)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("prep")
    ap.add_argument("semente", type=int)
    ap.add_argument("--passos", type=float, default=3e8)
    ap.add_argument("--m", type=int, default=22)
    ap.add_argument("--R", type=int, default=2)
    ap.add_argument("--a-cada", type=int, default=500)
    a = ap.parse_args()
    P = carrega_prep(a.prep)
    n = P.get("n", 8)
    nome = f"interp{n}_s{a.semente}"
    arq_log = open(AQUI / "resultados" / f"{nome}.log", "w")

    def log(s):
        print(s, flush=True)
        arq_log.write(s + "\n")
        arq_log.flush()

    log(f"{n}×{n}: |A|={len(P['A_lista'])}  Z(0)={P['Z0']}  semente={a.semente}")
    res = roda(n, P["A_lista"], P["Z0"], a.semente, int(a.passos), a.m, a.R, a.a_cada, log=log)
    log(f"\nsemente {a.semente}: N estimado = {res['N']:.5e} ± {100*res['rel']:.2f}%   ({a.m} degraus)")
    if n in N_EXATO:
        d = (res["N"] - N_EXATO[n]) / (res["N"] * res["rel"])
        log(f"  exato = {N_EXATO[n]:.5e}   desvio = {100*(res['N']/N_EXATO[n]-1):+.2f}% = {d:+.2f}σ")
    log("  N_j por degrau final j (P0_j ≥ 0,1): " + "  ".join(
        f"j={j}:{v[0]:.4e}±{100*v[1]:.2f}%" for j, v in res["N_por_degrau_final"].items()))
    json.dump(res, open(AQUI / "resultados" / f"{nome}.json", "w"), indent=1, ensure_ascii=False)
