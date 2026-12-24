"""classes_flips.py: fração dos passeios por classe de homologia mod 2, com a
cadeia de flips (uniforme se o grafo de flips for conexo) no cilindro, no toro
e no toro cisalhado.

Reaproveita o kernel de `experiments/10_cadeia_flips/cadeia_numba.py`
(branch experimento/cadeia-flips-numba, worktree KnightMove-cadeia), só por
importação: o grafo e as observáveis são montados aqui.

Superfícies (coordenadas (x, y), x em [0, n), y em [0, m), casa = x*m + y):
  cilindro       : x periódico, y com borda.
  toro           : x e y periódicos.
  cisalhado s    : (x, y) ~ (x + n, y + s) e (x, y) ~ (x, y + m). Mesma
                   convenção de sheared_shared/knight_tours_sheared.py
                   (cruzar a costura de x desloca y por s).
Observáveis: bit 0 = aresta cruza a costura de x; bit 1 = cruza a costura de
y. A paridade de |T ∩ costura| é a classe (w_x, w_y) mod 2 do passeio.

Argumento de cor (prova, não medição): pinte (x + y) mod 2 na região
fundamental. Um passo de cavalo troca a cor, exceto pelo que a costura
acrescenta: cruzar a de x soma n + s à coordenada x + y, cruzar a de y soma m.
Com n, m pares, um passeio de V = n*m (par) passos volta à cor inicial se e só
se s * w_x for par. Logo s ímpar força w_x par (2 classes no máximo), e s par
não impõe nada.

Uso: classes_flips.py superficie n m [s] [cadeias] [propostas] [a_cada] [semente]
"""
# --- bootstrap: torna core/ importavel a partir de qualquer subpasta ---
import sys as _sys, pathlib as _pathlib
for _anc in _pathlib.Path(__file__).resolve().parents:
    if (_anc / "core").is_dir() and (_anc / "pyproject.toml").exists():
        _sys.path.insert(0, str(_anc / "core"))
        break
# --- fim do bootstrap ---

import json
import os
import random
import sys
import time

import numpy as np

CADEIA = os.environ.get("CADEIA_DIR", "/home/math/Dev/KnightMove-cadeia/experiments/10_cadeia_flips")
sys.path.insert(0, CADEIA)
import cadeia_numba as cn  # noqa: E402

MOV = [(1, 2), (2, 1), (-1, 2), (-2, 1), (1, -2), (2, -1), (-1, -2), (-2, -1)]


def passo(x, y, dx, dy, n, m, sup, s):
    """Devolve (x2, y2, cruza_x, cruza_y) ou None se sai pela borda."""
    rx = x + dx
    wx = rx // n
    if wx and sup == "plano":
        return None
    x2 = rx - wx * n
    ry = y + dy + (s * wx if sup == "cisalhado" else 0)
    wy = ry // m
    if wy and sup in ("cilindro", "plano"):
        return None
    y2 = ry - wy * m
    return x2, y2, wx != 0, wy != 0


class GrafoSup(cn.Grafo):
    """Mesma interface de cadeia_numba.Grafo, para outras superfícies."""

    def __init__(self, sup, n, m, s=0):
        self.n, self.m, self.sup, self.s = n, m, sup, s
        self.V = n * m
        arestas = {}
        for x in range(n):
            for y in range(m):
                for dx, dy in MOV:
                    r = passo(x, y, dx, dy, n, m, sup, s)
                    if r is None:
                        continue
                    x2, y2, cx, cy = r
                    u, w = x * m + y, x2 * m + y2
                    assert u != w
                    k = (min(u, w), max(u, w))
                    if k in arestas:
                        # a mesma aresta vista do outro lado: cruzamentos têm de bater
                        assert arestas[k] == (cx, cy), ("multiaresta ou cruzamento inconsistente", k)
                    arestas[k] = (cx, cy)
        chaves = sorted(arestas)
        self.ends = np.asarray(chaves, dtype=np.int32)
        self.E = len(chaves)
        self.eid = {frozenset(k): i for i, k in enumerate(chaves)}
        self.adj = [set() for _ in range(self.V)]
        for u, w in chaves:
            self.adj[u].add(w)
            self.adj[w].add(u)
        self.W = (self.E + 63) // 64
        self.obs = np.array([int(arestas[k][0]) | (int(arestas[k][1]) << 1) for k in chaves], dtype=np.uint32)
        # verificação de multiarestas: cada casa tem 8 vizinhos distintos no toro
        if sup in ("toro", "cisalhado"):
            assert all(len(a) == 8 for a in self.adj), "multiaresta: tabuleiro pequeno demais"


def semente(g, rng, lim=200000):
    """Passeio por DFS com Warnsdorff aleatorizado (só para iniciar as cadeias)."""
    V = g.V
    while True:
        s0 = rng.randrange(V)
        cam, usado, cont = [s0], {s0}, [0]

        def dfs():
            cont[0] += 1
            if cont[0] > lim:
                return False
            x = cam[-1]
            if len(cam) == V:
                return s0 in g.adj[x]
            cand = [y for y in g.adj[x] if y not in usado]
            rng.shuffle(cand)
            cand.sort(key=lambda y: sum(z not in usado for z in g.adj[y]))
            for y in cand:
                cam.append(y)
                usado.add(y)
                if dfs():
                    return True
                usado.discard(y)
                cam.pop()
            return False

        if dfs():
            return cam


def mede(sup, n, m, s=0, n_cadeias=2, propostas=10**8, a_cada=2000, semente_rng=1, aquec=None):
    sys.setrecursionlimit(100000)
    g = GrafoSup(sup, n, m, s)
    c1, c2, kk = g.ciclos((4, 6))
    rng = random.Random(semente_rng)
    tours = [semente(g, rng) for _ in range(n_cadeias)]
    ch = cn.Cadeias(g, tours, g.obs, semente_rng)
    args = lambda: (c1, c2, kk, g.ends, ch.obs_bits, ch.logl, ch.te, ch.nb, ch.ordem, ch.pos, ch.cnt, ch.rng)
    aquec = aquec if aquec is not None else propostas // 10
    reg0 = np.zeros((n_cadeias, 0, ch.nobs), dtype=np.int32)
    cn._corre_obs(*args(), aquec, 0, reg0, ch.aceitos)
    nreg = propostas // a_cada
    reg = np.zeros((n_cadeias, nreg, ch.nobs), dtype=np.int32)
    t0 = time.time()
    cn._corre_obs(*args(), propostas, a_cada, reg, ch.aceitos)
    dt = time.time() - t0
    nobs = ch.nobs
    wx = reg[:, :, 0] & 1
    wy = (reg[:, :, 1] & 1) if nobs > 1 else np.zeros_like(wx)
    classe = wx * 2 + wy
    por_cadeia = np.array([[np.mean(classe[c] == k) for k in range(4)] for c in range(n_cadeias)])
    media = por_cadeia.mean(axis=0)
    # erro: lotes de tempo (20 lotes por cadeia), desvio padrão da média dos lotes
    lotes = []
    for c in range(n_cadeias):
        for b in np.array_split(classe[c], 20):
            lotes.append([np.mean(b == k) for k in range(4)])
    lotes = np.array(lotes)
    erro = lotes.std(axis=0, ddof=1) / np.sqrt(len(lotes))
    res = {
        "superficie": sup, "n": n, "m": m, "s": s, "V": g.V, "E": g.E, "ciclos": int(len(kk)),
        "cadeias": n_cadeias, "propostas_por_cadeia": propostas, "aquecimento": aquec, "a_cada": a_cada,
        "amostras": int(classe.size), "aceitos": int(ch.aceitos.sum()), "segundos": round(dt, 1),
        "classes_(wx,wy)": {f"{k >> 1}{k & 1}": [round(float(media[k]), 5), round(float(erro[k]), 5)] for k in range(4)},
        "por_cadeia": por_cadeia.round(5).tolist(),
        "classes_realizadas": int(sum(media > 0)),
    }
    return res


if __name__ == "__main__":
    a = sys.argv[1:]
    sup, n, m = a[0], int(a[1]), int(a[2])
    s = int(a[3]) if len(a) > 3 else 0
    nch = int(a[4]) if len(a) > 4 else 2
    prop = int(float(a[5])) if len(a) > 5 else 10**8
    ac = int(a[6]) if len(a) > 6 else 2000
    sem = int(a[7]) if len(a) > 7 else 1
    print(json.dumps(mede(sup, n, m, s, nch, prop, ac, sem), ensure_ascii=False))
