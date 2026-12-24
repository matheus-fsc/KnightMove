#!/usr/bin/env python3
"""
valida_6x6.py
=============
Confere o sorteador exato (amostrador.c) no 6x6 contra a uniforme exata sobre os
9862 tours, enumerados de forma independente por core/knight_tours.py.

Uso:
    ./amostrador 6 6 1000000 20261224 am66.txt marg66.txt arestas66.txt
    python valida_6x6.py am66.txt marg66.txt arestas66.txt [saida.json]

Testes:
  * cada amostra e' um dos 9862 tours (identificada pela mascara de arestas);
  * chi^2 das frequencias por tour (gl = 9861) e valor-p;
  * distancia TV empirica contra a TV de N amostras i.i.d. uniformes (simulada);
  * marginais por aresta: as da passada de contagem (C) contra as exatas da
    enumeracao, e as frequencias amostrais contra as exatas (escores z).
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
from knight_tours import knight_tours, verify_tour

N = 6


def main():
    fa, fm, fe = sys.argv[1:4]
    saida = sys.argv[4] if len(sys.argv) > 4 else None

    # tabela bit -> aresta
    bit_de = {}
    bits = []
    for linha in open(fe):
        i, r1, c1, r2, c2 = map(int, linha.split())
        u, v = r1 * N + c1, r2 * N + c2
        bit_de[(min(u, v), max(u, v))] = i
        bits.append(i)

    tours = knight_tours(N, 10**6, seed=0)
    assert len(tours) == 9862, len(tours)
    mascaras = {}
    cont_aresta = {i: 0 for i in bits}
    for k, t in enumerate(tours):
        assert verify_tour(t, N)
        m = 0
        for a, b in zip(t, np.roll(t, -1)):
            i = bit_de[(min(a, b), max(a, b))]
            m |= 1 << i
            cont_aresta[i] += 1
        assert m not in mascaras
        mascaras[m] = k
    K = len(mascaras)

    # amostras
    freq = np.zeros(K, dtype=np.int64)
    S = 0
    freq_aresta = {i: 0 for i in bits}
    for linha in open(fa):
        m = int(linha, 16)
        k = mascaras[m]  # KeyError = amostra que nao e' tour
        freq[k] += 1
        S += 1
    # frequencia amostral por aresta: soma sobre tours
    for m, k in mascaras.items():
        if freq[k]:
            for i in bits:
                if (m >> i) & 1:
                    freq_aresta[i] += int(freq[k])

    esperado = S / K
    chi2 = float(((freq - esperado) ** 2 / esperado).sum())
    gl = K - 1
    try:
        from scipy.stats import chi2 as _c2
        p_chi2 = float(_c2.sf(chi2, gl))
    except ImportError:  # Wilson-Hilferty
        z = ((chi2 / gl) ** (1 / 3) - (1 - 2 / (9 * gl))) / math.sqrt(2 / (9 * gl))
        p_chi2 = 0.5 * math.erfc(z / math.sqrt(2))

    tv = 0.5 * float(np.abs(freq / S - 1 / K).sum())
    rng = np.random.default_rng(1)
    tvs = [0.5 * float(np.abs(rng.multinomial(S, [1 / K] * K) / S - 1 / K).sum()) for _ in range(200)]
    tv_ref = (float(np.mean(tvs)), float(np.std(tvs)))
    # quantil empirico da TV observada entre as 200 simuladas
    q_tv = float(np.mean(np.array(tvs) <= tv))

    # marginais
    margC = {}
    for linha in open(fm):
        c = linha.split()
        margC[int(c[0])] = float(c[5])
    dif_C = max(abs(margC[i] - cont_aresta[i] / K) for i in bits)
    zs = []
    for i in bits:
        p = cont_aresta[i] / K
        ph = freq_aresta[i] / S
        zs.append((ph - p) / math.sqrt(p * (1 - p) / S) if 0 < p < 1 else 0.0)
    zs = np.array(zs)

    res = {
        "tabuleiro": "6x6",
        "tours_enumerados": K,
        "amostras": S,
        "tours_distintos_sorteados": int((freq > 0).sum()),
        "freq_min": int(freq.min()), "freq_max": int(freq.max()), "freq_esperada": esperado,
        "chi2": chi2, "gl": gl, "chi2_por_gl": chi2 / gl, "p_valor_chi2": p_chi2,
        "TV_observada": tv, "TV_iid_media": tv_ref[0], "TV_iid_dp": tv_ref[1],
        "TV_quantil_entre_200_simulacoes": q_tv,
        "marginais_C_vs_enumeracao_dif_max": dif_C,
        "arestas": len(bits),
        "z_marginais_max_abs": float(np.abs(zs).max()),
        "z_marginais_soma_quadrados": float((zs ** 2).sum()),
        "nota_z": "as 80 marginais nao sao independentes (cada tour tem 36 arestas); soma de z^2 so indicativa",
    }
    print(json.dumps(res, indent=2, ensure_ascii=False))
    if saida:
        json.dump(res, open(saida, "w"), indent=2, ensure_ascii=False)


if __name__ == "__main__":
    main()
