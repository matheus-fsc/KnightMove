"""fase4.py -- Fase 4: viés do patching no 6x6.

Entrada:
  - freq_exata: saída do `fase1` (quantos dos 9.862 passeios usam cada aresta), obtida
    por enumeração completa dos 2-fatores do 6x6;
  - um ou mais arquivos de frequência do `patching` (linhas "A e u w usos" e
    "T multiplicidade", uma linha T por passeio distinto).

Mede, para cada arquivo:
  - TV entre as marginais de aresta: 0,5 * soma_e |p_patch(e) - p_exata(e)| / 36
    (cada passeio tem 36 arestas, então p/36 é uma distribuição sobre as arestas);
    também o maior desvio |p_patch(e) - p_exata(e)|;
  - TV entre a distribuição dos passeios produzidos e a uniforme sobre os 9.862:
    0,5 * (soma_vistos |c/N - 1/9862| + (9862 - vistos)/9862);
  - o ruído esperado dessas duas medidas para um amostrador UNIFORME com o mesmo N
    (TV de passeios: simulação multinomial, 5 repetições; marginais: aproximação
    normal, soma de sqrt(2/pi) * sigma_e).

Uso: python fase4.py freq_exata.txt arq_patching [arq_patching ...] > saida.json
"""
import json
import math
import sys

import numpy as np

NT = 9862


def le_exata(caminho):
    p = {}
    for ln in open(caminho):
        if ln.startswith("#"):
            continue
        e, u, w, c = map(int, ln.split())
        p[(u, w)] = c / NT
    return p


def le_patch(caminho):
    usos, mult = {}, []
    for ln in open(caminho):
        if ln.startswith("A "):
            _, e, u, w, c = ln.split()
            usos[(int(u), int(w))] = int(c)
        elif ln.startswith("T "):
            mult.append(int(ln.split()[1]))
    return usos, mult


def main():
    pe = le_exata(sys.argv[1])
    rng = np.random.default_rng(2027)
    res = []
    for arq in sys.argv[2:]:
        usos, mult = le_patch(arq)
        N = sum(mult)
        pp = {k: usos.get(k, 0) / N for k in pe}
        tv_a = 0.5 * sum(abs(pp[k] - pe[k]) for k in pe) / 36
        maxd = max(abs(pp[k] - pe[k]) for k in pe)
        ruido_a = 0.5 * sum(math.sqrt(2 / math.pi) * math.sqrt(pe[k] * (1 - pe[k]) / N) for k in pe) / 36
        tv_t = 0.5 * (sum(abs(c / N - 1 / NT) for c in mult) + (NT - len(mult)) / NT)
        sims = []
        for _ in range(5):
            c = rng.multinomial(N, [1 / NT] * NT)
            sims.append(0.5 * float(np.abs(c / N - 1 / NT).sum()))
        mm = sorted(mult)
        res.append({
            "arquivo": arq, "N_passeios": N, "distintos": len(mult),
            "tv_marginais_aresta": tv_a, "ruido_uniforme_marginais": ruido_a,
            "maior_desvio_aresta": maxd,
            "tv_passeios": tv_t, "ruido_uniforme_tv_passeios": float(np.mean(sims)),
            "razao_max_min_frequencia_entre_vistos": mm[-1] / mm[0],
            "razao_p99_p1": mm[int(0.99 * (len(mm) - 1))] / mm[int(0.01 * (len(mm) - 1))],
        })
    print(json.dumps(res, indent=2))


if __name__ == "__main__":
    main()
