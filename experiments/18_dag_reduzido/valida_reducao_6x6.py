#!/usr/bin/env python3
"""
valida_reducao_6x6.py
=====================
Conferencia independente das contagens "red" (QOBDD) e "zdd" de dag.c no 6x6.

Enumera os 9862 tours com core/knight_tours.py (independente do metodo de fronteira),
escreve cada tour como palavra de bits na MESMA ordem de variaveis de dag.c
(bit = coluna*ne + t; arestas da coluna c que terminam em c, na ordem do tmE) e conta,
para cada camada i, o numero de conjuntos-resto distintos
    { sufixo : prefixo.sufixo e um tour }   (prefixos de comprimento i que tem resto nao vazio).
Esse numero e, por Myhill-Nerode, a largura da camada i do DAG em camadas minimo (QOBDD).
A contagem ZDD da camada i e o numero desses restos que contem alguma palavra com bit i = 1.

Uso: python valida_reducao_6x6.py saida_dag_6x6.txt [saida.json]
"""

# --- bootstrap: torna core/ importavel a partir de qualquer subpasta ---
import sys as _sys, pathlib as _pathlib
for _anc in _pathlib.Path(__file__).resolve().parents:
    if (_anc / "core").is_dir() and (_anc / "pyproject.toml").exists():
        _sys.path.insert(0, str(_anc / "core"))
        break
# --- fim do bootstrap ---

import json
import sys

import numpy as np
from knight_tours import knight_tours, verify_tour

R = L = 6


def arestas_por_bit():
    ea, eb = [], []
    for rr in range(R):
        for r in range(R):
            if abs(r - rr) == 1:
                ea.append(rr); eb.append(2 * R + r)
    for r in range(R):
        for rr in range(R):
            if abs(r - rr) == 2:
                ea.append(R + rr); eb.append(2 * R + r)
    ne = len(ea)

    def cel(i, col):
        if i < R:
            return i, col - 2
        if i < 2 * R:
            return i - R, col - 1
        return i - 2 * R, col

    bit_de = {}
    for col in range(L):
        for t in range(ne):
            (r1, c1), (r2, c2) = cel(ea[t], col), cel(eb[t], col)
            if c1 >= 0 and c2 >= 0:
                u, v = r1 * L + c1, r2 * L + c2   # vertice = r*L + c (casa (linha, coluna))
                bit_de[(min(u, v), max(u, v))] = col * ne + t
    return bit_de, ne


def main():
    bit_de, ne = arestas_por_bit()
    NB = L * ne
    tours = knight_tours(6, 10**6, seed=0)
    assert len(tours) == 9862
    palavras = []
    for t in tours:
        assert verify_tour(t, 6)
        m = 0
        for a, b in zip(t, np.roll(t, -1)):
            # knight_tours numera r*n + c; no 6x6 quadrado r*L + c coincide
            m |= 1 << bit_de[(min(int(a), int(b)), max(int(a), int(b)))]
        palavras.append(m)
    assert len(set(palavras)) == 9862
    strs = [format(m, "0%db" % NB)[::-1] for m in palavras]   # caractere i = bit i
    red, zdd = [], []
    for i in range(NB):
        restos = {}
        for w in strs:
            restos.setdefault(w[:i], set()).add(w[i:])
        classes = {frozenset(v) for v in restos.values()}
        red.append(len(classes))
        zdd.append(sum(1 for c in classes if any(x[0] == "1" for x in c)))
    # compara com dag.c
    dag = {}
    for linha in open(sys.argv[1]):
        p = linha.split()
        if p[0] == "CAM" and int(p[3]) < L:
            j, t = int(p[3]), int(p[4])
            dag[j * ne + t] = (int(p[8]), int(p[9]))
    dif = [i for i in range(NB) if dag[i] != (red[i], zdd[i])]
    res = {"tours": 9862, "camadas": NB, "camadas_divergentes": dif,
           "red_max": max(red), "red_total": sum(red), "zdd_total": sum(zdd),
           "confere": not dif}
    print(json.dumps(res, indent=1))
    if len(sys.argv) > 2:
        json.dump(res, open(sys.argv[2], "w"), indent=1)


if __name__ == "__main__":
    main()
