"""flips_ret.py — a cadeia de flips ATUAL (KnightMove-cadeia/.../cadeia_numba.py) num tabuleiro R×L.

cadeia_numba.Grafo só monta n×n. Aqui um grafo retangular com a MESMA interface (V, E, ends, eid, adj,
W, ciclos, arestas_de_tour), e o kernel `_corre_mascaras` e a classe `Cadeias` importados sem
alteração. A numeração de arestas é a de comum.tabela_arestas (igual à do reencaixe_busca.c), então
as máscaras gravadas são diretamente comparáveis.

Uso (1 thread):
  python flips_ret.py R L passos a_cada semente arq_tour_inicial arq_saida.npy
Imprime JSON com tempo por proposta e aceitação.
"""
import json
import sys
import time

import numpy as np

sys.path.insert(0, "/home/math/Dev/KnightMove-cadeia/experiments/10_cadeia_flips")
import pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numba  # noqa: E402

from cadeia_numba import Grafo, Cadeias, _corre_mascaras  # noqa: E402
from comum import tabela_arestas  # noqa: E402


class GrafoRet:
    def __init__(self, R, L):
        ar = tabela_arestas(R, L)
        self.R, self.L = R, L
        self.V = R * L
        self.E = len(ar)
        self.ends = np.array([(r1 * L + c1, r2 * L + c2) for r1, c1, r2, c2 in ar], dtype=np.int32)
        self.eid = {frozenset((int(u), int(w))): i for i, (u, w) in enumerate(self.ends)}
        self.adj = [set() for _ in range(self.V)]
        for u, w in self.ends:
            self.adj[u].add(int(w))
            self.adj[w].add(int(u))
        self.W = (self.E + 63) // 64

    ciclos = Grafo.ciclos
    arestas_de_tour = Grafo.arestas_de_tour
    empacota = Grafo.empacota


def roda(R, L, passos, a_cada, semente, tour, aquece=0):
    numba.set_num_threads(1)
    g = GrafoRet(R, L)
    c1, c2, kk = g.ciclos((4, 6))
    ch = Cadeias(g, [tour], np.zeros(g.E, dtype=np.uint32), semente)
    args = (c1, c2, kk, g.ends, ch.obs_bits, ch.logl, ch.te, ch.nb, ch.ordem, ch.pos, ch.cnt, ch.rng)
    lixo = np.zeros((1, 1, g.W), dtype=np.uint64)
    _corre_mascaras(*args, max(aquece, 1000), max(aquece, 1000), lixo, ch.aceitos)   # compila e aquece
    ac0 = int(ch.aceitos.sum())
    out = np.zeros((1, passos // a_cada, g.W), dtype=np.uint64)
    t0 = time.time()
    _corre_mascaras(*args, passos, a_cada, out, ch.aceitos)
    dt = time.time() - t0
    return out[0], {"R": R, "L": L, "ciclos": int(len(kk)), "passos": passos, "a_cada": a_cada, "segundos": dt,
                    "us_por_proposta": 1e6 * dt / passos, "aceitacao": (int(ch.aceitos.sum()) - ac0) / passos}


if __name__ == "__main__":
    R, L, P, A, s = map(int, sys.argv[1:6])
    tour = np.array(open(sys.argv[6]).read().split(), dtype=np.int64)
    m, info = roda(R, L, P, A, s, tour)
    np.save(sys.argv[7], m)
    print(json.dumps(info))
