#!/usr/bin/env python3
"""
resume.py -- agrega as saidas de dag.c (linhas CAM e N) em JSON pequeno.

Uso: python resume.py saida_RxL.txt [...] > resultados.json

Para cada tabuleiro:
  fronteiras[j] = [alc, poda, red, zdd] na fronteira da coluna j (camada t = 0);
  max_camada    = maximo de cada medida sobre todas as camadas de aresta (inclusive dentro da coluna);
  total         = soma sobre todas as camadas de decisao (j, t) de cada medida (tamanho do DAG em nos);
  N             = caminhos aceitos no DAG reduzido (exato, u128), conferido contra valores conhecidos.
"""
import json
import sys

CONHECIDOS = {  # OEIS A175881 (6xL) e valores ja conferidos no repositorio (confere_A175881.log)
    (6, 6): 9862, (6, 7): 1067638, (6, 8): 55488142, (6, 10): 239187240144,
    (6, 12): 964730606632516, (6, 16): 16378998506224697063588,
    (3, 10): 16, (3, 12): 176,          # OEIS A070030 (3 x 2n)
    (5, 6): 8, (5, 8): 44202, (5, 10): 13311268,   # OEIS A175855 (5 x 2n), de memoria; ver README
}


def le(arq):
    cam, N, R, L = {}, None, None, None
    for linha in open(arq):
        p = linha.split()
        if p[0] == "CAM":
            R, L = int(p[1]), int(p[2])
            cam[(int(p[3]), int(p[4]))] = tuple(int(x) for x in p[5:10])
        elif p[0] == "N":
            N = int(p[1])
    fr = {j: list(cam[(j, 0)][1:]) for j in range(L + 1) if (j, 0) in cam}
    medidas = ["alc", "poda", "red", "zdd"]
    mx = {m: max(v[1 + i] for v in cam.values()) for i, m in enumerate(medidas)}
    # total: so camadas de variaveis reais (arestas que existem) + terminal
    tot = {m: sum(v[1 + i] for v in cam.values() if v[0] == 1) for i, m in enumerate(medidas)}
    tot_todas = {m: sum(v[1 + i] for v in cam.values()) for i, m in enumerate(medidas)}
    mx_intra_meio = {}
    jm = L // 2
    for i, m in enumerate(medidas):
        mx_intra_meio[m] = max(v[1 + i] for (j, t), v in cam.items() if j == jm)
    res = {"R": R, "L": L, "N": str(N), "N_conferido": CONHECIDOS.get((R, L)) == N if (R, L) in CONHECIDOS else None,
           "fronteiras": {str(j): fr[j] for j in sorted(fr)},
           "max_camada": mx, "max_camada_na_coluna_do_meio": mx_intra_meio,
           "total_nos_camadas_reais": tot, "total_nos_todas_camadas": tot_todas}
    return res


def main():
    out = {"formato_fronteiras": "j -> [alcancaveis, podados, reduzidos (QOBDD), nos ZDD com rotulo t=0]",
           "tabuleiros": {}}
    for a in sys.argv[1:]:
        r = le(a)
        out["tabuleiros"]["%dx%d" % (r["R"], r["L"])] = r
    json.dump(out, sys.stdout, indent=1)


if __name__ == "__main__":
    main()
