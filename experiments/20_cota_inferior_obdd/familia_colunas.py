"""Exp. 20, Teorema 1 (ordem por colunas): monta e confere a familia enganadora global.

Tabuleiro h x L, faixas de alturas a_1..a_k, colunas [blocos L1][dispositivo W][blocos L2].
Corte: arestas 'esquerdas' = maior coluna <= c, com c = L1 + c_local.  Membro x da familia:
cada faixa usa, no bloco-dispositivo, a testemunha x_i (ciclo do bloco com as 4 portas e vetor
de graus-esquerda proprio); os demais blocos usam o ciclo fixo do catalogo; tudo e juntado
pelo Lema A.  Confere:
  (1) cada T_x e ciclo hamiltoniano do tabuleiro (checagem generica: graus + conexidade);
  (2) para x != y, A_x U B_y nao e tour: TODOS os pares pelo vetor de graus (vetorizado) e uma
      amostra de pares pela checagem generica completa.
Uso: familia_colunas.py  (roda a bateria de casos e grava familia_colunas.json)"""
import sys, os, json, random, itertools
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blocos import *
AQUI = os.path.dirname(os.path.abspath(__file__))
SCR = "/tmp/claude-1000/s/148765434146/scratchpad/e20"

def le_testemunhas(arq, b):
    out = []
    import gzip
    for lin in gzip.open(arq, "rt"):
        xs = lin.split(); seq = [int(v) for v in xs[1:]]
        out.append([(v // b, v % b) for v in seq])
    return out

def larguras(L1):
    """decompoe L1 em blocos de largura 6/8/10 (0 -> nenhum)"""
    if L1 == 0: return []
    for k in range(L1 // 6 + 1):
        for w in itertools.product((6, 8, 10), repeat=k):
            if sum(w) == L1: return list(w)
    raise ValueError(L1)

def monta(alturas, L1, L2, W, escolha, testemunhas, cat):
    lims_lin = [0] + list(itertools.accumulate(alturas))
    ws = larguras(L1) + [W] + larguras(L2)
    lims_col = [0] + list(itertools.accumulate(ws))
    jg = len(larguras(L1))
    ciclos = {}
    for i, a in enumerate(alturas):
        for j, w in enumerate(ws):
            if j == jg: ciclos[(i, j)] = testemunhas[a][escolha[i]]
            else: ciclos[(i, j)] = [tuple(v) for v in cat["formas"][f"{a}x{w}"]]
    return junta_blocos(ciclos, lims_lin, lims_col), lims_lin[-1], lims_col[-1]

def caso(alturas, L1, L2, W, cl, arqs, nfam_max=None, namostra=3000, seed=1):
    cat = json.load(open(os.path.join(AQUI, "catalogo.json")))
    test = {a: (le_testemunhas(arqs[a], W) if a in arqs else [[tuple(v) for v in cat["formas"][f"{a}x{W}"]]])
            for a in set(alturas)}
    rng = random.Random(seed)
    tam = [len(test[a]) for a in alturas]
    total = int(np.prod([float(t) for t in tam]))
    # membros: todos se couber, senao amostra aleatoria (sempre contendo pares que diferem em 1 faixa)
    if nfam_max is None or total <= nfam_max:
        membros = list(itertools.product(*[range(t) for t in tam]))
    else:
        membros = {tuple(rng.randrange(t) for t in tam) for _ in range(nfam_max)}
        base = tuple(0 for _ in tam)
        for i in range(len(tam)):
            for v in range(min(tam[i], 50)):
                m = list(base); m[i] = v; membros.add(tuple(m))
        membros = sorted(membros)
    c = L1 + cl
    E_list = []; h = L = None
    for x in membros:
        E, h, L = monta(alturas, L1, L2, W, x, test, cat); E_list.append(E)
    V = [(r, q) for r in range(h) for q in range(L)]
    idx = {v: k for k, v in enumerate(V)}
    esq = lambda e: max(p[1] for p in e) <= c
    ok_diag = all(eh_ciclo_hamiltoniano(E, V) for E in E_list)
    # vetores de graus-esquerda / graus-direita
    DL = np.zeros((len(E_list), len(V)), np.int8); DR = np.zeros_like(DL)
    for k, E in enumerate(E_list):
        for e in E:
            p, q = tuple(e); M = DL if esq(e) else DR
            M[k, idx[p]] += 1; M[k, idx[q]] += 1
    # A_x U B_y tem grau 2 em todo vertice  <=>  DL[x] + DR[y] == 2  <=> DL[x] == DL[y]
    distintos = len({DL[k].tobytes() for k in range(len(E_list))}) == len(E_list)
    # amostra de pares cruzados, checagem generica completa
    falhas = 0
    pares = [(rng.randrange(len(E_list)), rng.randrange(len(E_list))) for _ in range(namostra)]
    for i, j in pares:
        if i == j: continue
        A = {e for e in E_list[i] if esq(e)}; B = {e for e in E_list[j] if not esq(e)}
        if eh_ciclo_hamiltoniano(A | B, V): falhas += 1
    return {"h": h, "L": L, "alturas": alturas, "L1": L1, "L2": L2, "W": W, "corte_c": c,
            "camada_exp18_j": c + 1, "tamanho_teorico_familia": total,
            "membros_conferidos": len(E_list), "todos_tours": ok_diag,
            "vetores_graus_esq_distintos": distintos,
            "pares_cruzados_amostrados": namostra, "cruzados_que_sao_tour": falhas}

if __name__ == "__main__":
    T = os.path.join(AQUI, "testemunhas")
    arqs = {5: f"{T}/5x10_c5_enum_completa.txt.gz", 6: f"{T}/6x10_c5_amostra.txt.gz",
            7: f"{T}/7x10_c5_amostra.txt.gz", 8: f"{T}/8x10_c5_amostra.txt.gz",
            9: f"{T}/9x10_c5_amostra.txt.gz"}
    casos = []
    # (alturas, L1, L2, W, cut local) -- cortes locais compativeis com os arquivos de testemunhas
    for alt, L1, L2 in [([5], 0, 0), ([5], 6, 0), ([5], 8, 8), ([5, 5], 6, 0), ([5, 5, 5], 0, 6)]:
        casos.append(caso(alt, L1, L2, 10, 5, arqs, nfam_max=(None if len(alt) == 1 else 3000)))
        print(casos[-1], flush=True)
    for alt, L1, L2 in [([6], 0, 0), ([6], 6, 0), ([7], 0, 0), ([7], 0, 6), ([6, 7], 6, 0), ([6, 6, 9], 0, 8), ([8], 0, 0), ([9], 0, 0), ([5, 8], 0, 6), ([6, 6, 11], 0, 8)]:
        casos.append(caso(alt, L1, L2, 10, 5, arqs, nfam_max=(None if len(alt) == 1 else 3000)))
        print(casos[-1], flush=True)
    json.dump(casos, open(os.path.join(AQUI, "familia_colunas.json"), "w"), indent=1)
