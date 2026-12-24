#!/usr/bin/env python3
"""
valida_marginais.py
===================
Validacao do sorteador em tabuleiros R x L onde nao da para listar os tours.

Uso:
    ./amostrador R L S semente am.txt marg.txt arestas.txt
    python valida_marginais.py R L am.txt marg.txt arestas.txt [saida.json]

Testes:
  * simetria das marginais exatas da passada de contagem sob as reflexoes do
    tabuleiro (a contagem anda da esquerda para a direita, entao a simetria
    esquerda-direita nao e' imposta pelo metodo: e' uma conferencia de verdade);
  * frequencias amostrais por aresta contra as marginais exatas (escores z);
  * cada amostra tem exatamente R*L arestas.
"""
import json
import math
import sys

import numpy as np


def main():
    R, L = int(sys.argv[1]), int(sys.argv[2])
    fa, fm, fe = sys.argv[3:6]
    saida = sys.argv[6] if len(sys.argv) > 6 else None

    ar = {}
    for linha in open(fe):
        i, r1, c1, r2, c2 = map(int, linha.split())
        ar[i] = (r1, c1, r2, c2)
    marg = {}
    for linha in open(fm):
        c = linha.split()
        marg[int(c[0])] = float(c[5])
    bits = sorted(ar)
    chave = {}
    for i, (r1, c1, r2, c2) in ar.items():
        chave[frozenset([(r1, c1), (r2, c2)])] = i

    def imagem(i, f):
        r1, c1, r2, c2 = ar[i]
        return chave[frozenset([f(r1, c1), f(r2, c2)])]

    sims = {
        "reflexao_horizontal": lambda r, c: (r, L - 1 - c),
        "reflexao_vertical": lambda r, c: (R - 1 - r, c),
        "rotacao_180": lambda r, c: (R - 1 - r, L - 1 - c),
    }
    defeito = {k: max(abs(marg[i] - marg[imagem(i, f)]) for i in bits) for k, f in sims.items()}

    pos = np.array(bits)
    freq = np.zeros(max(bits) + 1, dtype=np.int64)
    S = 0
    tamanhos = set()
    for linha in open(fa):
        m = int(linha, 16)
        S += 1
        tamanhos.add(bin(m).count("1"))
        while m:
            b = m & -m
            freq[b.bit_length() - 1] += 1
            m ^= b
    zs = []
    for i in bits:
        p = marg[i]
        ph = freq[i] / S
        zs.append((ph - p) / math.sqrt(p * (1 - p) / S) if 0 < p < 1 else (0.0 if ph == p else float("inf")))
    zs = np.array(zs)
    res = {
        "tabuleiro": f"{R}x{L}",
        "amostras": S,
        "arestas_do_grafo": len(bits),
        "arestas_por_amostra": sorted(tamanhos),
        "soma_marginais": float(sum(marg.values())),
        "defeito_simetria_marginais": defeito,
        "marginais_min_max": [min(marg.values()), max(marg.values())],
        "arestas_nunca_usadas": int(sum(1 for i in bits if marg[i] == 0)),
        "arestas_sempre_usadas": int(sum(1 for i in bits if marg[i] > 1 - 1e-12)),
        "z_max_abs": float(np.abs(zs).max()),
        "z_media": float(zs.mean()),
        "z_soma_quadrados": float((zs ** 2).sum()),
        "fracao_abs_z_maior_2": float(np.mean(np.abs(zs) > 2)),
        "nota": "z dependentes entre si; sob a hipotese, |z|>2 em ~4,6% das arestas e max|z| tipico ~3 para ~200 arestas",
    }
    print(json.dumps(res, indent=2, ensure_ascii=False))
    if saida:
        json.dump(res, open(saida, "w"), indent=2, ensure_ascii=False)


if __name__ == "__main__":
    main()
