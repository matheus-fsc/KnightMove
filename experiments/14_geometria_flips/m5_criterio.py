#!/usr/bin/env python3
"""
m5_criterio.py
==============
Complemento de m5_comutacao.py (EXATO, 6x6): o criterio de comutacao em
termos de ORIENTACAO das arestas removidas.

Para um flip h com m arestas removidas e_0..e_{m-1} (m = 2 losango, 3 hexagono):
  - v_j = 1 se o vertice de menor indice de e_j vem antes do outro no tour;
  - "ordem" = a ordem ciclica em que o tour atravessa e_0, e_1, e_2
    (+ ou -; para m = 2 so' ha' uma).
A validade de h (T ^ h ser um ciclo so') depende apenas de (ordem, v): os
arcos entre os cortes sao rigidos. Este script:

  1. enumera, para cada um dos 668 ciclos, o conjunto de (ordem, v) validos,
     e confere a estrutura:
        losango : validos = {c, c complementar}  (so' a orientacao RELATIVA importa)
        hexagono: validos com ordem + = bola de Hamming de raio 1 em volta de
                  um centro c (4 de 8 vetores); com ordem - = bola de raio 1
                  em volta do antipoda de c.
  2. para todos os pares vertice-disjuntos (h1, h2) de flips validos de todos
     os tours, calcula (ordem', v') de h2 em T ^ h1 e confere que
     "comuta <=> (ordem', v') valido para h2" (100 % por construcao, mas
     confere o codigo e a estrutura de bola), e decompoe por tipo de
     cruzamento: quantos cortes de h2 caem em cada arco de h1.
  3. mede a "distancia" que h1 causa em h2: d = numero de arestas de h2
     cuja orientacao muda (depois de normalizar a ordem). Tabela d x comuta.

Saida: dados/m5_criterio.json
"""
from __future__ import annotations

import json
import time
from collections import Counter, defaultdict

import numpy as np

from grafo_flips import AQUI, TOURS_NPY, carrega, csr, ciclos_simples, tabuleiro, mascara_ciclo
from m5_comutacao import sequencia_de

V = 36


def um_ciclo(m, M):
    """Cortes 0..m-1 em ordem ciclica; extremidades (j,0)=antes, (j,1)=depois;
    arco j vai de (j,1) a (j+1,0). M: arestas adicionadas (pares de extremidades)."""
    adj = {}
    for x, y in M:
        adj[x] = y; adj[y] = x
    cur = (1 % m, 0); vis = 0
    for _ in range(m + 1):
        j, l = adj[cur]
        if l == 1:
            arco = j; cur = ((j + 1) % m, 0)
        else:
            arco = (j - 1) % m; cur = ((j - 1) % m, 1)
        vis += 1
        if arco == 0:
            return vis == m
    return False


def validos_do_ciclo(rem, add):
    """rem: m arestas removidas (u<w); add: m adicionadas. Devolve dict
    ordem -> conjunto de v (tuplas) validos. ordem '+' = (0,1,2), '-' = (0,2,1)."""
    m = len(rem)
    ordens = {"+": list(range(m))} if m == 2 else {"+": [0, 1, 2], "-": [0, 2, 1]}
    out = {}
    for nome, seq in ordens.items():
        cut_de = {e: k for k, e in enumerate(seq)}   # aresta j -> indice do corte
        ok = set()
        for bits in range(1 << m):
            v = tuple((bits >> j) & 1 for j in range(m))
            rot = {}
            for j, (u, w) in enumerate(rem):
                a, d = (u, w) if v[j] else (w, u)
                rot[a] = (cut_de[j], 0); rot[d] = (cut_de[j], 1)
            M = [(rot[x], rot[y]) for x, y in add]
            if um_ciclo(m, M):
                ok.add(v)
        out[nome] = ok
    return out


def assinatura(P, rem):
    """(ordem, v) de um flip num tour com posicoes P."""
    v = tuple(int((P[w] - P[u]) % V == 1) for (u, w) in rem)
    if len(rem) == 2:
        return "+", v
    ps = [min(P[u], P[w]) if {P[u], P[w]} != {0, V - 1} else V - 1 for u, w in rem]
    a, b, c = ps
    return ("+" if (a < b < c) or (b < c < a) or (c < a < b) else "-"), v


def main():
    t0 = time.time()
    G = carrega()
    adj, edges, eidx = tabuleiro()
    ciclos = ciclos_simples(adj, 4) + ciclos_simples(adj, 6)
    cm = [mascara_ciclo(c, eidx) for c in ciclos]
    assert cm == G["cmasks"]
    seqs = np.load(TOURS_NPY)
    masks = G["masks"]
    idx = {m: i for i, m in enumerate(masks)}
    cvert = [int(x) for x in G["cvert"]]
    indptr, nbr, lab = csr(G)
    arestas_ciclo = [[(min(a, b), max(a, b)) for a, b in zip(c, c[1:] + c[:1])] for c in ciclos]
    # alternancias: emparelhamentos 0 (arestas pares) e 1 (impares) de cada ciclo
    emp = [(ac[0::2], ac[1::2]) for ac in arestas_ciclo]

    # ---- 1. estrutura do conjunto valido de cada ciclo (para as duas escolhas de "removidas")
    estrutura = Counter()
    val = {}
    for k in range(len(ciclos)):
        for lado in (0, 1):
            rem, add = emp[k][lado], emp[k][1 - lado]
            vs = validos_do_ciclo(rem, add)
            val[(k, lado)] = vs
            m = len(rem)
            if m == 2:
                ok = vs["+"]
                estrutura["losango_par_antipodal" if len(ok) == 2 and
                          tuple(1 - x for x in next(iter(ok))) in ok else "losango_outro"] += 1
            else:
                bola = None
                for c in [tuple((b >> j) & 1 for j in range(3)) for b in range(8)]:
                    B = {c} | {tuple(c[i] ^ (i == j) for i in range(3)) for j in range(3)}
                    if vs["+"] == B:
                        bola = c
                if bola is None:
                    estrutura["hexagono_nao_bola"] += 1
                    continue
                anti = tuple(1 - x for x in bola)
                Bm = {anti} | {tuple(anti[i] ^ (i == j) for i in range(3)) for j in range(3)}
                estrutura["hexagono_bola_raio1_e_antipoda" if vs["-"] == Bm else "hexagono_menos_diferente"] += 1
    print("estrutura dos conjuntos validos:", dict(estrutura))

    # ---- 2/3. pares
    ok = erro = 0
    cruz = defaultdict(lambda: [0, 0])      # (m1, m2, distribuicao dos cortes de h2 nos arcos de h1) -> [comuta, nao]
    dist = defaultdict(lambda: [0, 0])      # (m2, d) -> [comuta, nao]
    for t in range(len(masks)):
        T = masks[t]
        s = [int(v) for v in seqs[t]]
        pos = [0] * V
        for i, v in enumerate(s):
            pos[v] = i
        fl = [int(k) for k in lab[indptr[t]:indptr[t + 1]]]
        info = []
        for k in fl:
            lado = 0 if all((T >> eidx[e]) & 1 for e in emp[k][0]) else 1
            rem = emp[k][lado]
            s2 = sequencia_de(T ^ cm[k], None, edges)
            pos2 = [0] * V
            for i, v in enumerate(s2):
                pos2[v] = i
            cortes = sorted(min(pos[u], pos[w]) if {pos[u], pos[w]} != {0, V - 1} else V - 1 for u, w in rem)
            info.append((k, lado, rem, pos2, cortes))
        for i in range(len(fl)):
            for j in range(len(fl)):
                if i == j or cvert[fl[i]] & cvert[fl[j]]:
                    continue
                A, B = info[i], info[j]
                com = (T ^ cm[A[0]] ^ cm[B[0]]) in idx
                o2, v2 = assinatura(A[3], B[2])
                pred = v2 in val[(B[0], B[1])][o2]
                ok += pred == com; erro += pred != com
                # arco de h1 de cada corte de h2
                cA = A[4]
                def arco(p):
                    for q in range(len(cA)):
                        if p < cA[q]:
                            return q
                    return 0
                pb = [min(pos[u], pos[w]) if {pos[u], pos[w]} != {0, V - 1} else V - 1 for u, w in B[2]]
                arc = Counter(arco(p) for p in pb)
                tipo = "+".join(map(str, sorted(arc.values(), reverse=True)))
                cruz[(len(A[2]), len(B[2]), tipo)][0 if com else 1] += 1
                o1, v1 = assinatura(pos, B[2])
                vv = v2 if o1 == o2 else tuple(1 - x for x in v2)
                d = sum(a != b for a, b in zip(v1, vv))
                if len(B[2]) == 2:
                    d = min(d, 2 - d)   # losango: so' a orientacao relativa importa
                dist[(len(B[2]), d)][0 if com else 1] += 1
    print(f"criterio de assinatura: acertos {ok}, erros {erro} (pares ordenados)")
    print("cruzamento (m1, m2, cortes de h2 por arco de h1) -> [comuta, nao]:")
    for k, v in sorted(cruz.items()):
        print("  ", k, v)
    print("distancia d (trocas de orientacao em h2, ordem normalizada) -> [comuta, nao]:")
    for k, v in sorted(dist.items()):
        print("  ", k, v)
    json.dump({
        "estrutura_validos": dict(estrutura),
        "criterio_assinatura": {"acertos": ok, "erros": erro, "pares_ordenados": ok + erro},
        "cruzamento": {f"m1={a} m2={b} cortes={c}": {"comuta": v[0], "nao_comuta": v[1]}
                       for (a, b, c), v in sorted(cruz.items())},
        "distancia_orientacao": {f"m2={a} d={b}": {"comuta": v[0], "nao_comuta": v[1]}
                                 for (a, b), v in sorted(dist.items())},
        "segundos": time.time() - t0,
    }, open(AQUI / "dados" / "m5_criterio.json", "w"), indent=1, ensure_ascii=False)
    print(f"{time.time()-t0:.1f}s; salvo em dados/m5_criterio.json")


if __name__ == "__main__":
    main()
