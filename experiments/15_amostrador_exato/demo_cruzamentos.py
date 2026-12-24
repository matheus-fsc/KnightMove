#!/usr/bin/env python3
"""
demo_cruzamentos.py
===================
Demonstracao do sorteador exato: estatisticas do tour tipico que nao saem da
contagem (que da so N e as marginais por aresta).

Uso:
    python demo_cruzamentos.py R L am.txt arestas.txt marg.txt [saida.json] [--enum6x6]

Estatisticas por tour:
  * X = numero de pares de arestas do tour que se cruzam (interior com interior);
  * maior trecho reto: maior numero de movimentos consecutivos iguais (mesmo vetor);
  * conferencia contra a contagem: numero de arestas "deitadas" (|dc| = 2), cuja
    media exata e' a soma das marginais dessas arestas.
As amostras sao i.i.d., entao o erro padrao e' o ingenuo dp/sqrt(S) (nao ha
autocorrelacao, ao contrario de uma cadeia de Markov).

--enum6x6: (so para 6x6) calcula a distribuicao exata de X sobre os 9862 tours
enumerados por core/knight_tours.py e a compara com a das amostras.
"""

# --- bootstrap: torna core/ importavel a partir de qualquer subpasta ---
import sys as _sys, pathlib as _pathlib
for _anc in _pathlib.Path(__file__).resolve().parents:
    if (_anc / "core").is_dir() and (_anc / "pyproject.toml").exists():
        _sys.path.insert(0, str(_anc / "core"))
        break
# --- fim do bootstrap ---

import json
import math
import sys

import numpy as np


def cruzamentos(E):
    """E: array (m,4) de arestas (r1,c1,r2,c2). Numero de pares que se cruzam propriamente."""
    P = E[:, None, :]
    Q = E[None, :, :]

    def orient(ax, ay, bx, by, cx, cy):
        return np.sign((bx - ax) * (cy - ay) - (by - ay) * (cx - ax))

    o1 = orient(P[..., 0], P[..., 1], P[..., 2], P[..., 3], Q[..., 0], Q[..., 1])
    o2 = orient(P[..., 0], P[..., 1], P[..., 2], P[..., 3], Q[..., 2], Q[..., 3])
    o3 = orient(Q[..., 0], Q[..., 1], Q[..., 2], Q[..., 3], P[..., 0], P[..., 1])
    o4 = orient(Q[..., 0], Q[..., 1], Q[..., 2], Q[..., 3], P[..., 2], P[..., 3])
    x = (o1 * o2 < 0) & (o3 * o4 < 0)
    return int(np.triu(x, 1).sum())


def ciclo(E, R, L):
    adj = {}
    for r1, c1, r2, c2 in E:
        u, v = (r1, c1), (r2, c2)
        adj.setdefault(u, []).append(v)
        adj.setdefault(v, []).append(u)
    ini = (0, 0)
    seq = [ini]
    ant, cur = None, ini
    while True:
        a, b = adj[cur]
        nx = a if a != ant else b
        if nx == ini:
            break
        seq.append(nx)
        ant, cur = cur, nx
    assert len(seq) == R * L
    return seq


def maior_reto(seq):
    n = len(seq)
    mv = [(seq[(i + 1) % n][0] - seq[i][0], seq[(i + 1) % n][1] - seq[i][1]) for i in range(n)]
    melhor, run = 1, 1
    for i in range(1, 2 * n):  # duas voltas para pegar o trecho que cruza o inicio
        if mv[i % n] == mv[(i - 1) % n]:
            run += 1
            melhor = max(melhor, run)
        else:
            run = 1
    return min(melhor, n)


def resumo(v):
    v = np.asarray(v, dtype=float)
    return {"media": float(v.mean()), "dp": float(v.std(ddof=1)), "erro_padrao": float(v.std(ddof=1) / math.sqrt(len(v))),
            "quantis_5_50_95": [float(q) for q in np.quantile(v, [0.05, 0.5, 0.95])]}


def main():
    R, L = int(sys.argv[1]), int(sys.argv[2])
    fa, fe, fm = sys.argv[3:6]
    saida = sys.argv[6] if len(sys.argv) > 6 and not sys.argv[6].startswith("--") else None
    ar = {}
    for linha in open(fe):
        i, r1, c1, r2, c2 = map(int, linha.split())
        ar[i] = (r1, c1, r2, c2)
    marg = {}
    for linha in open(fm):
        c = linha.split()
        marg[int(c[0])] = float(c[5])
    deitada_exata = sum(p for i, p in marg.items() if abs(ar[i][1] - ar[i][3]) == 2)

    X, reto, deit = [], [], []
    for linha in open(fa):
        m = int(linha, 16)
        idx = [i for i in ar if (m >> i) & 1]
        E = np.array([ar[i] for i in idx], dtype=np.int64)
        X.append(cruzamentos(E))
        reto.append(maior_reto(ciclo([tuple(e) for e in E], R, L)))
        deit.append(int(np.sum(np.abs(E[:, 1] - E[:, 3]) == 2)))
    S = len(X)
    hist = {int(k): int(v) for k, v in zip(*np.unique(X, return_counts=True))}
    rd = resumo(deit)
    res = {
        "tabuleiro": f"{R}x{L}", "amostras": S,
        "cruzamentos": resumo(X),
        "cruzamentos_por_casa": {k: (v / (R * L) if not isinstance(v, list) else [x / (R * L) for x in v]) for k, v in resumo(X).items()},
        "histograma_cruzamentos": hist,
        "maior_trecho_reto": {"distribuicao": {int(k): int(v) for k, v in zip(*np.unique(reto, return_counts=True))}, **resumo(reto)},
        "conferencia_arestas_deitadas": {"media_amostral": rd["media"], "erro_padrao": rd["erro_padrao"], "media_exata_pelas_marginais": deitada_exata,
                                          "z": (rd["media"] - deitada_exata) / rd["erro_padrao"] if rd["erro_padrao"] > 0 else 0.0},
    }
    if "--enum6x6" in sys.argv:
        from knight_tours import knight_tours
        assert (R, L) == (6, 6)
        Xe = []
        for t in knight_tours(6, 10**6, seed=0):
            E = np.array([(a // 6, a % 6, b // 6, b % 6) for a, b in zip(t, np.roll(t, -1))], dtype=np.int64)
            Xe.append(cruzamentos(E))
        Xe = np.array(Xe)
        ks = sorted(set(Xe) | set(X))
        pe = np.array([np.mean(Xe == k) for k in ks])
        ns = np.array([np.sum(np.array(X) == k) for k in ks])
        ok = pe * S >= 5
        chi2 = float((((ns - S * pe) ** 2) / (S * pe))[ok].sum())
        res["exato_6x6"] = {"media_exata": float(Xe.mean()), "dp_exato": float(Xe.std()),
                            "chi2_histograma": chi2, "gl_aprox": int(ok.sum() - 1),
                            "z_media": (float(np.mean(X)) - float(Xe.mean())) / (float(Xe.std()) / math.sqrt(S))}
    print(json.dumps(res, indent=1, ensure_ascii=False))
    if saida:
        json.dump(res, open(saida, "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()
