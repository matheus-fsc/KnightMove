"""interp2.py — Interpolação ponderada com troca de réplicas (parallel tempering) e estimador WHAM.

Mesmo alvo de interp.py: N = Z(1), com Z(λ) = Σ_τ λ^{K(τ)}, K = |τ ∩ A| e Z(0) exato.

Mudanças em relação a interp.py (mesmo orçamento de propostas):

1. Troca de réplicas. As cadeias rodam em segmentos de `troca_cada` propostas.
   Entre segmentos, em cada escada, propõe-se trocar os λ de cadeias em degraus
   vizinhos (pares pares e ímpares alternados), aceitando com
   min(1, exp((ℓ_k − ℓ_{k+1})·(K_b − K_a))), ℓ = log λ. Isso deixa cada π_λ
   invariante e ajuda os λ pequenos (τ_int ~2·10⁴ propostas) a receber
   configurações novas dos λ grandes.

2. Estimador WHAM (multi-histograma; Ferrenberg–Swendsen 1989, = MBAR para
   estados discretos). Como tudo depende só de K:
       Z(λ) = Σ_K a_K λ^K,   a_K = #tours com exatamente K arestas em A,
       a_0 = Z(0) (exato),   N = Σ_K a_K.
   Toda amostra, de qualquer λ, informa sobre todos os a_K. O produto de
   razões (estimador antigo) é calculado sobre os MESMOS dados, para comparar.

3. Erro por bootstrap de blocos de tempo (os mesmos blocos para todas as
   cadeias, preservando a correlação introduzida pelas trocas), aplicado aos
   dois estimadores.

Uso: python interp2.py <prep> <semente> [--passos P] [--m M] [--R R] [--troca-cada T] [--sem-pt]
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
from scipy.special import logsumexp

import knight_tours as kt
from cadeia_numba import Grafo, Motor
from interp import N_EXATO, carrega_prep

AQUI = _pathlib.Path(__file__).resolve().parent


# ---------------------------------------------------------------------------
# Estimadores sobre histogramas H[k, K] (contagens de K no degrau k)
# ---------------------------------------------------------------------------

def est_razoes(H, r):
    """Produto de razões (interp.py): log N - log Z0 = -Σ_{k<m} log E_k[r^K] - log P_m(K=0)."""
    K = np.arange(H.shape[1])
    tot = H.sum(1)
    Ew = (H * r ** K).sum(1) / tot
    P0 = H[-1, 0] / tot[-1]
    if P0 <= 0:
        return float("nan")
    return float(-np.log(Ew[:-1]).sum() - math.log(P0))


def est_wham(H, logl, tol=1e-11, max_it=200_000):
    """WHAM: retorna log(N/Z0) = log Σ_K a_K/a_0. H[k, K] contagens, logl[k] = log λ_k."""
    Kmax = H.shape[1]
    K = np.arange(Kmax)
    Nk = H.sum(1).astype(float)
    nK = H.sum(0).astype(float)
    obs = nK > 0
    if not obs[0]:
        return float("nan")
    Ko = K[obs]
    lnK = np.log(nK[obs])
    lNk = np.log(Nk)
    E = np.outer(logl, Ko)                     # [k, K] = K·ℓ_k
    la = np.zeros(len(Ko))
    logZ = logsumexp(la[None, :] + E, axis=1)
    for _ in range(max_it):
        la = lnK - logsumexp(lNk[:, None] + E - logZ[:, None], axis=0)
        la -= la[0]                            # gauge: a_0 = 1
        novo = logsumexp(la[None, :] + E, axis=1)
        if np.max(np.abs(novo - logZ)) < tol:
            logZ = novo
            break
        logZ = novo
    return float(logsumexp(la))


def est_wham_aK(H, logl):
    """Igual a est_wham, mas devolve o vetor log(a_K/a_0) (nan onde K não foi observado)."""
    Kmax = H.shape[1]
    K = np.arange(Kmax)
    Nk = H.sum(1).astype(float)
    nK = H.sum(0).astype(float)
    obs = nK > 0
    E = np.outer(logl, K[obs])
    la = np.zeros(obs.sum())
    logZ = logsumexp(la[None, :] + E, axis=1)
    for _ in range(200_000):
        la = np.log(nK[obs]) - logsumexp(np.log(Nk)[:, None] + E - logZ[:, None], axis=0)
        la -= la[0]
        novo = logsumexp(la[None, :] + E, axis=1)
        if np.max(np.abs(novo - logZ)) < 1e-11:
            break
        logZ = novo
    out = np.full(Kmax, np.nan)
    out[obs] = la
    return out


# ---------------------------------------------------------------------------
# Rodada
# ---------------------------------------------------------------------------

def roda(n, A_lista, Z0, semente, passos, m, R, a_cada, troca_cada, pt, r=0.8,
         frac_aquec=0.1, n_blocos=100, n_boot=300, log=print, B_lista=()):
    """K = |τ ∩ A| + |B − τ| (A proibidas, B forçadas; com B vazio, K = |τ ∩ A|)."""
    g = Grafo(n)
    nl = (m + 1) * R
    assert troca_cada % a_cada == 0
    q = troca_cada // a_cada                       # registros por segmento
    lam = np.tile(np.arange(m + 1), R)             # cadeia c -> degrau atual (escada c // (m+1))
    escada = np.repeat(np.arange(R), m + 1)
    logl_k = np.arange(m + 1) * math.log(r)
    obs = np.zeros(g.E, dtype=np.uint32)
    obs[np.asarray(A_lista, dtype=int)] |= 1
    nB = len(B_lista)
    if nB:
        obs[np.asarray(B_lista, dtype=int)] |= 2
    tours = kt.knight_tours(n, nl, seed=semente)
    while len(tours) < nl:
        tours = tours + tours
    motor = Motor(n, tours[:nl], obs, semente=semente, logl=logl_k[lam])
    rng = np.random.default_rng(semente + 12345)

    S_aq = int(round(frac_aquec * passos)) // troca_cada
    S = passos // troca_cada
    Kmax = len(A_lista) + nB + 1
    assert Kmax <= 32767, "K precisa caber em int16"
    nobs = motor.ch.nobs
    Kreg = np.zeros((nl, S * q), dtype=np.int16)
    Lreg = np.zeros((nl, S), dtype=np.int8)
    buf = np.zeros((nl, q, nobs), dtype=np.int32)

    def K_de(x):
        return x[..., 0] + (nB - x[..., 1] if nobs > 1 else 0)
    prop = np.zeros(m, dtype=np.int64)
    acc = np.zeros(m, dtype=np.int64)

    def trocas(seg):
        if not pt:
            return
        K = K_de(motor.ch.cnt)
        for e in range(R):
            cs = np.flatnonzero(escada == e)
            dono = np.empty(m + 1, dtype=np.int64)
            dono[lam[cs]] = cs
            for k in range(seg % 2, m, 2):
                a, b = dono[k], dono[k + 1]
                prop[k] += 1
                x = (logl_k[k] - logl_k[k + 1]) * (int(K[b]) - int(K[a]))
                if x >= 0 or rng.random() < math.exp(x):
                    acc[k] += 1
                    lam[a], lam[b] = k + 1, k
                    dono[k], dono[k + 1] = b, a
        motor.ch.logl[:] = logl_k[lam]

    t0 = time.time()
    for s in range(S_aq):
        motor.corre_em(troca_cada, a_cada, buf)
        trocas(s)
    prop[:] = 0
    acc[:] = 0
    for s in range(S):
        Lreg[:, s] = lam                            # λ vigente durante este segmento
        motor.corre_em(troca_cada, a_cada, buf)
        Kreg[:, s * q:(s + 1) * q] = K_de(buf)
        trocas(S_aq + s)
    dt = time.time() - t0
    tot = (S_aq + S) * troca_cada * nl
    log(f"  {nl} cadeias ({m+1} degraus × {R}), {S*troca_cada:.2e} propostas cada + {S_aq*troca_cada:.1e} de aquecimento, "
        f"troca de réplicas {'a cada ' + str(troca_cada) if pt else 'DESLIGADA'}: {dt:.0f}s, {tot/dt:.2e} propostas/s")
    if pt:
        log("  aceitação das trocas por par (k,k+1): " + " ".join(f"{a/p:.2f}" for a, p in zip(acc, prop)))

    # histogramas por bloco de tempo: Hb[bloco, k, K]
    seg_por_bloco = S // n_blocos
    S_uso = seg_por_bloco * n_blocos
    Lrec = np.repeat(Lreg[:, :S_uso], q, axis=1).astype(np.int64)
    Krec = Kreg[:, :S_uso * q].astype(np.int64)
    brec = (np.arange(S_uso * q) // (seg_por_bloco * q))[None, :]
    idx = (brec * (m + 1) + Lrec) * Kmax + Krec
    Hb = np.bincount(idx.ravel(), minlength=n_blocos * (m + 1) * Kmax).reshape(n_blocos, m + 1, Kmax)
    H = Hb.sum(0)

    lr = est_razoes(H, r)
    lw = est_wham(H, logl_k)
    br, bw = [], []
    for _ in range(n_boot):
        Hs = Hb[rng.integers(n_blocos, size=n_blocos)].sum(0)
        br.append(est_razoes(Hs, r))
        bw.append(est_wham(Hs, logl_k))
    sr, sw = float(np.nanstd(br, ddof=1)), float(np.nanstd(bw, ddof=1))
    lZ0 = math.log(Z0)
    res = dict(n=n, semente=semente, passos=passos, m=m, R=R, r=r, a_cada=a_cada, troca_cada=troca_cada, pt=pt,
               Z0=Z0, A=list(map(int, A_lista)), B=list(map(int, B_lista)), segundos=dt,
               aceitacao_trocas=(acc / np.maximum(prop, 1)).tolist() if pt else None,
               N_razoes=math.exp(lZ0 + lr), rel_razoes=sr,
               N_wham=math.exp(lZ0 + lw), rel_wham=sw,
               logaK_wham=est_wham_aK(H, logl_k).tolist(),
               amostras_por_degrau=H.sum(1).tolist(),
               H=H.tolist(),
               sobreposicao=[float(np.minimum(H[k] / H[k].sum(), H[k + 1] / H[k + 1].sum()).sum()) for k in range(m)],
               Kmedio=((H * np.arange(Kmax)).sum(1) / H.sum(1)).tolist(),
               P0=(H[:, 0] / H.sum(1)).tolist())
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("prep")
    ap.add_argument("semente", type=int)
    ap.add_argument("--passos", type=float, default=3e8)
    ap.add_argument("--m", type=int, default=22)
    ap.add_argument("--R", type=int, default=2)
    ap.add_argument("--a-cada", type=int, default=500)
    ap.add_argument("--troca-cada", type=int, default=10_000)
    ap.add_argument("--sem-pt", action="store_true")
    ap.add_argument("--rotulo", default="")
    ap.add_argument("--r", type=float, default=0.8)
    a = ap.parse_args()
    P = carrega_prep(a.prep)
    n = P.get("n", 8)
    pt = not a.sem_pt
    nome = f"interp2_{n}_{'pt' if pt else 'sempt'}{a.rotulo}_s{a.semente}"
    arq = open(AQUI / "resultados" / f"{nome}.log", "w")

    def log(s):
        print(s, flush=True)
        arq.write(s + "\n")
        arq.flush()

    B = P.get("B_lista", [])
    log(f"{n}×{n}: |A|={len(P['A_lista'])}  |B|={len(B)}  Z(0)={P['Z0']}  semente={a.semente}  m={a.m}  r={a.r}")
    res = roda(n, P["A_lista"], P["Z0"], a.semente, int(a.passos), a.m, a.R, a.a_cada, a.troca_cada, pt,
               r=a.r, log=log, B_lista=B)
    log("  ⟨K⟩ por degrau: " + " ".join(f"{x:.2f}" for x in res["Kmedio"]))
    log("  P(K=0) por degrau: " + " ".join(f"{x:.3f}" for x in res["P0"]))
    log("  sobreposição dos histogramas vizinhos: " + " ".join(f"{x:.2f}" for x in res["sobreposicao"]))
    for est in ("razoes", "wham"):
        N, rel = res[f"N_{est}"], res[f"rel_{est}"]
        linha = f"  {est:7s}: N = {N:.5e} ± {100*rel:.2f}%"
        if n in N_EXATO:
            linha += f"   desvio = {100*(N/N_EXATO[n]-1):+.2f}% = {math.log(N/N_EXATO[n])/rel:+.2f}σ"
        log(linha)
    json.dump(res, open(AQUI / "resultados" / f"{nome}.json", "w"), indent=1, ensure_ascii=False)
