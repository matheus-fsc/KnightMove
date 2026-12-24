"""comum.py — utilitários compartilhados do experimento 19 (reencaixe).

* tabela de arestas do `reencaixe_busca` (id r1 c1 r2 c2; v = r*L + c);
* leitura dos registros binários (máscaras de arestas, uint64);
* observáveis por tour, com a MESMA definição para todas as cadeias:
    - deitadas: número de arestas com |Δcoluna| = 2 (igual a demo_cruzamentos.py do 15);
    - X: número de pares de arestas do tour que se cruzam propriamente (igual a demo_cruzamentos.py);
    - indicadoras de algumas arestas fixas;
* τ_int pela janela automática de Sokal (cópia de KnightMove-cadeia/.../interp.py::tau_int).
"""
import math
import pathlib

import numpy as np
from numba import njit

AQUI = pathlib.Path(__file__).resolve().parent
SCRATCH = pathlib.Path("/tmp/claude-1000/s/148765434146/scratchpad/r19")


def tabela_arestas(R, L):
    """Mesma numeração de reencaixe_busca.c: para v crescente, vizinhos w > v na ordem dos 8 saltos."""
    dr = [1, 1, 2, 2, -1, -1, -2, -2]
    dc = [2, -2, 1, -1, 2, -2, 1, -1]
    E = []
    for v in range(R * L):
        for d in range(8):
            r, c = v // L + dr[d], v % L + dc[d]
            if 0 <= r < R and 0 <= c < L:
                w = r * L + c
                if w > v:
                    E.append((v // L, v % L, r, c))
    return np.array(E, dtype=np.int64)


def le_mascaras(caminho, E):
    W = (E + 63) // 64
    a = np.fromfile(caminho, dtype=np.uint64)
    return a.reshape(-1, W)


def desempacota(m, E):
    """uint64[S, W] -> uint8[S, E]"""
    S, W = m.shape
    bits = np.unpackbits(m.view(np.uint8).reshape(S, W * 8), axis=1, bitorder="little")
    return bits[:, :E]


@njit(cache=True)
def _cruzamentos(ar, sel):
    """ar: int64[E,4] (r1,c1,r2,c2); sel: índices das arestas do tour. Pares que se cruzam propriamente."""
    m = sel.shape[0]
    cmin = np.empty(m, dtype=np.int64)
    for i in range(m):
        cmin[i] = min(ar[sel[i], 1], ar[sel[i], 3])
    ordem = np.argsort(cmin, kind="mergesort")
    sel = sel[ordem]
    x = 0
    for i in range(m):
        a = ar[sel[i]]
        for j in range(i + 1, m):
            b = ar[sel[j]]
            if min(b[1], b[3]) > max(a[1], a[3]):
                break   # arestas ordenadas pela coluna mínima: as seguintes também não alcançam a
            if max(b[1], b[3]) < min(a[1], a[3]):
                continue
            if max(a[0], a[2]) < min(b[0], b[2]) or max(b[0], b[2]) < min(a[0], a[2]):
                continue
            o1 = np.sign((a[2] - a[0]) * (b[1] - a[1]) - (a[3] - a[1]) * (b[0] - a[0]))
            o2 = np.sign((a[2] - a[0]) * (b[3] - a[1]) - (a[3] - a[1]) * (b[2] - a[0]))
            o3 = np.sign((b[2] - b[0]) * (a[1] - b[1]) - (b[3] - b[1]) * (a[0] - b[0]))
            o4 = np.sign((b[2] - b[0]) * (a[3] - b[1]) - (b[3] - b[1]) * (a[2] - b[0]))
            if o1 * o2 < 0 and o3 * o4 < 0:
                x += 1
    return x


@njit(cache=True)
def _obs_lote(bits, ar, deit, arestas_obs, out):
    S = bits.shape[0]
    E = bits.shape[1]
    for s in range(S):
        sel = np.empty(E, dtype=np.int64)
        m = 0
        d = 0
        for e in range(E):
            if bits[s, e]:
                sel[m] = e
                m += 1
                d += deit[e]
        out[s, 0] = d
        out[s, 1] = _cruzamentos(ar, sel[:m])
        for j in range(arestas_obs.shape[0]):
            out[s, 2 + j] = bits[s, arestas_obs[j]]


def arestas_observadas(R, L, ar, k=6):
    """k arestas fixas, espalhadas (as mesmas para todas as cadeias): id = round(i*E/k) + 5."""
    E = len(ar)
    return np.array([min(E - 1, 5 + (i * E) // k) for i in range(k)], dtype=np.int64)


def observaveis(bits, ar, arestas_obs):
    """bits: uint8[S,E]. Retorna int64[S, 2 + k]: deitadas, X, indicadoras."""
    deit = (np.abs(ar[:, 1] - ar[:, 3]) == 2).astype(np.int64)
    out = np.zeros((bits.shape[0], 2 + len(arestas_obs)), dtype=np.int64)
    _obs_lote(np.ascontiguousarray(bits), ar, deit, arestas_obs, out)
    return out


def nomes_obs(arestas_obs):
    return ["deitadas", "cruzamentos"] + [f"aresta {e}" for e in arestas_obs]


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
