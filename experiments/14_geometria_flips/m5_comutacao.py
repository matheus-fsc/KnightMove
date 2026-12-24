#!/usr/bin/env python3
"""
m5_comutacao.py
===============
Medicao 5 (EXATA, todos os 9862 tours do 6x6): por que alguns pares de flips
validos com vertices disjuntos nao "comutam".

Como conjuntos de arestas T ^ h1 ^ h2 = T ^ h2 ^ h1 sempre. "Nao comutar"
significa: h1 e h2 sao flips validos de T, mas T ^ h1 ^ h2 nao e' tour.
Com vertices disjuntos, h2 continua alternante em T ^ h1, entao a pergunta e':
h2 continua VALIDO depois de h1?

Para cada par (h1, h2) de flips validos de T com vertices disjuntos:

  1. padrao combinatorio COMPLETO: as 4-6 arestas removidas cortam o tour;
     em ordem ciclica, cada corte recebe o rotulo do flip (1 ou 2); cada
     extremidade de corte e' (indice do corte, lado antes/depois); as arestas
     adicionadas de cada flip sao pares de extremidades. Forma canonica =
     minimo sobre rotacoes, reflexao (ler o tour ao contrario) e troca 1<->2.
     Tabela padrao -> (comuta, nao comuta).
  2. padroes GROSSOS (para ver o que e' preciso): so' a palavra de
     intercalacao; palavra + tipo de religacao de cada flip isolado.
  3. regra de PARIDADE (hipotese simples): para um flip h com m arestas
     removidas, defina a orientacao de cada aresta removida no tour (o
     extremo de menor indice vem antes?). Depois de h1, conte quantas arestas
     de h2 tiveram a orientacao trocada, somando m se a ordem ciclica das
     arestas de h2 se inverteu. Regra: comuta <=> essa contagem e' PAR.
     Conferida contra a verdade (dicionario de tours) em todos os pares.
  4. familias: grafo de nao-comutacao entre os flips de cada tour
     (vertices = flips validos; aresta = par disjunto que nao comuta);
     clique maxima e componentes.

Saida: dados/m5_comutacao.json
"""
from __future__ import annotations

import json
import time
from collections import Counter, defaultdict

import numpy as np

from grafo_flips import AQUI, TOURS_NPY, carrega, csr, ciclos_simples, tabuleiro, mascara_ciclo
from m2_dimensao_cubo_local import clique_max

V = 36


def sequencia_de(mask_tour, nbrs_de_aresta, edges):
    """Ordem dos vertices de um tour dado como mascara de arestas."""
    viz = defaultdict(list)
    for k, (a, b) in enumerate(edges):
        if (mask_tour >> k) & 1:
            viz[a].append(b); viz[b].append(a)
    seq = [0]; prev = -1; x = 0
    for _ in range(V - 1):
        y = viz[x][0] if viz[x][0] != prev else viz[x][1]
        prev, x = x, y
        seq.append(x)
    return seq


def corte(pos, u, w):
    """(posicao do corte, vertice antes, vertice depois) da aresta removida u-w."""
    pu, pw = pos[u], pos[w]
    if {pu, pw} == {0, V - 1}:
        return V - 1, (u if pu == V - 1 else w), (w if pu == V - 1 else u)
    if pu < pw:
        return pu, u, w
    return pw, w, u


def canonico(cortes, adicionadas):
    """cortes: lista [(p, fid, antes, depois)]; adicionadas: lista [(fid, a, b)].
    Forma canonica sob rotacao, reflexao e troca de rotulos 1<->2."""
    cortes = sorted(cortes)
    K = len(cortes)
    rot = {}
    for j, (_, f, a, d) in enumerate(cortes):
        rot[a] = (j, 0); rot[d] = (j, 1)
    fids = [c[1] for c in cortes]
    melhor = None
    for troca in (False, True):
        for refl in (False, True):
            for r in range(K):
                def tj(j, lado):
                    if refl:
                        j, lado = K - 1 - j, 1 - lado
                    return ((j - r) % K, lado)
                L = [0] * K
                for j in range(K):
                    jj, _ = tj(j, 0)
                    f = fids[j]
                    L[jj] = (3 - f) if troca else f
                ad = []
                for f, a, b in adicionadas:
                    ff = (3 - f) if troca else f
                    x, y = tj(*rot[a]), tj(*rot[b])
                    ad.append((ff,) + tuple(sorted((x, y))))
                rep = (tuple(L), tuple(sorted(ad)))
                if melhor is None or rep < melhor:
                    melhor = rep
    return melhor


def palavra(cortes):
    fids = [c[1] for c in sorted(cortes)]
    K = len(fids)
    cand = []
    for troca in (False, True):
        f2 = [(3 - f) if troca else f for f in fids]
        for seq in (f2, f2[::-1]):
            for r in range(K):
                cand.append(tuple(seq[r:] + seq[:r]))
    return "".join(map(str, min(cand)))


def fmt(rep):
    L, ad = rep
    w = "".join(map(str, L))
    s = " ".join(f"{f}:{a[0]}{'ad'[a[1]]}-{b[0]}{'ad'[b[1]]}" for f, a, b in ad)
    return f"{w} | {s}"


def main():
    t0 = time.time()
    G = carrega()
    adj, edges, eidx = tabuleiro()
    ciclos = ciclos_simples(adj, 4) + ciclos_simples(adj, 6)
    cm = [mascara_ciclo(c, eidx) for c in ciclos]
    assert cm == G["cmasks"], "lista de ciclos diferente do cache"
    seqs = np.load(TOURS_NPY)
    masks = G["masks"]
    idx = {m: i for i, m in enumerate(masks)}
    assert len(idx) == 9862
    cvert = [int(x) for x in G["cvert"]]
    arestas_ciclo = [[(min(a, b), max(a, b)) for a, b in zip(c, c[1:] + c[:1])] for c in ciclos]
    indptr, nbr, lab = csr(G)

    tab = defaultdict(lambda: [0, 0])          # padrao completo -> [comuta, nao]
    tab_pal = defaultdict(lambda: [0, 0])      # palavra
    tab_pal_tipo = defaultdict(lambda: [0, 0])  # palavra + tipos isolados
    tab_tipo_par = defaultdict(lambda: [0, 0])  # (tamanho h1, tamanho h2)
    regra_ok = regra_erro = 0
    regra_assim = 0
    contagem = Counter()
    # familias
    hist_clique = Counter(); hist_comp = Counter(); hist_ncomp = Counter()
    pares_total = 0

    for t in range(len(masks)):
        T = masks[t]
        s = [int(v) for v in seqs[t]]
        pos = [0] * V
        for i, v in enumerate(s):
            pos[v] = i
        fl = [int(k) for k in lab[indptr[t]:indptr[t + 1]]]
        info = []
        for k in fl:
            rem, add = [], []
            for (a, b) in arestas_ciclo[k]:
                (rem if (T >> eidx[(a, b)]) & 1 else add).append((a, b))
            assert len(rem) == len(add)
            # sequencia de T ^ h e posicoes nela
            s2 = sequencia_de(T ^ cm[k], None, edges)
            pos2 = [0] * V
            for i, v in enumerate(s2):
                pos2[v] = i
            info.append((k, rem, add, pos2))
        nf = len(fl)
        viz_nc = [0] * nf
        viz_c = [0] * nf
        for i in range(nf):
            for j in range(i + 1, nf):
                ki, kj = fl[i], fl[j]
                if cvert[ki] & cvert[kj]:
                    continue
                pares_total += 1
                com = (T ^ cm[ki] ^ cm[kj]) in idx
                if com:
                    viz_c[i] |= 1 << j; viz_c[j] |= 1 << i
                else:
                    viz_nc[i] |= 1 << j; viz_nc[j] |= 1 << i
                cortes, adic = [], []
                for fid, (k, rem, add, _) in ((1, info[i]), (2, info[j])):
                    for (u, w) in rem:
                        p, a, d = corte(pos, u, w)
                        cortes.append((p, fid, a, d))
                    for (u, w) in add:
                        adic.append((fid, u, w))
                rep = canonico(cortes, adic)
                tab[rep][0 if com else 1] += 1
                pw = palavra(cortes)
                tab_pal[pw][0 if com else 1] += 1
                # tipo isolado de cada flip
                tipos = []
                for fid in (1, 2):
                    cc = [c for c in cortes if c[1] == fid]
                    aa = [a for a in adic if a[0] == fid]
                    tipos.append(fmt(canonico([(p, 1, a, d) for p, _, a, d in cc],
                                              [(1, u, w) for _, u, w in aa])))
                chave = (pw,) + tuple(sorted(tipos))
                tab_pal_tipo[chave][0 if com else 1] += 1
                tam = tuple(sorted((len(info[i][1]), len(info[j][1]))))
                tab_tipo_par[tam][0 if com else 1] += 1
                # regra de paridade, aplicada nas duas direcoes (h1 age em h2 e h2 age em h1)
                preds = []
                for (A, B) in ((info[i], info[j]), (info[j], info[i])):
                    pos2 = A[3]
                    remB = B[1]
                    trocas = 0
                    for (u, w) in remB:
                        o1 = (pos[w] - pos[u]) % V == 1
                        o2 = (pos2[w] - pos2[u]) % V == 1
                        trocas += o1 != o2
                    if len(remB) == 3:
                        def ordem_ciclica(P, rr):
                            ps = [min(P[u], P[w]) if {P[u], P[w]} != {0, V - 1} else V - 1 for u, w in rr]
                            a, b, c = ps
                            return (a < b < c) or (b < c < a) or (c < a < b)
                        if ordem_ciclica(pos, remB) != ordem_ciclica(pos2, remB):
                            trocas += 3
                    preds.append(trocas % 2 == 0)
                if preds[0] != preds[1]:
                    regra_assim += 1
                if preds[0] == com:
                    regra_ok += 1
                else:
                    regra_erro += 1
        # familias: componentes e clique maxima do grafo de nao-comutacao
        if nf:
            hist_clique[clique_max(nf, viz_nc)] += 1
            vistos = 0; tams = []
            for v in range(nf):
                if (vistos >> v) & 1 or viz_nc[v] == 0:
                    continue
                comp = 0; fila = 1 << v
                while fila:
                    b = fila & -fila; x = b.bit_length() - 1; fila &= ~b
                    if (comp >> x) & 1:
                        continue
                    comp |= b
                    fila |= viz_nc[x] & ~comp
                vistos |= comp
                tams.append(bin(comp).count("1"))
            hist_ncomp[len(tams)] += 1
            for tt in tams:
                hist_comp[tt] += 1

    misto = {fmt(k): v for k, v in tab.items() if v[0] and v[1]}
    misto_pal = {k: v for k, v in tab_pal.items() if v[0] and v[1]}
    misto_pt = {" ; ".join(k): v for k, v in tab_pal_tipo.items() if v[0] and v[1]}
    print(f"pares vertice-disjuntos: {pares_total} (esperado 321728)")
    tot_c = sum(v[0] for v in tab.values())
    print(f"comutam: {tot_c} ({tot_c/pares_total:.4f})")
    print(f"padroes completos: {len(tab)}; mistos: {len(misto)}")
    print(f"palavras: {len(tab_pal)}; mistas: {len(misto_pal)}")
    for k, v in sorted(tab_pal.items()):
        print(f"   {k:8s} comuta={v[0]:7d} nao={v[1]:7d}")
    print(f"palavra+tipos: {len(tab_pal_tipo)}; mistos: {len(misto_pt)}")
    print(f"por tamanho: " + ", ".join(f"{k}: {v}" for k, v in sorted(tab_tipo_par.items())))
    print(f"regra de paridade: acertos {regra_ok}, erros {regra_erro}, assimetrias {regra_assim}")
    print(f"clique max de nao-comutacao: {dict(sorted(hist_clique.items()))}")
    print(f"componentes de nao-comutacao (tamanho): {dict(sorted(hist_comp.items()))}")
    print(f"{time.time()-t0:.1f}s")

    out = {
        "pares_vertice_disjuntos": pares_total,
        "comutam": tot_c,
        "padroes_completos": len(tab),
        "padroes_completos_mistos": len(misto),
        "tabela_completa": {fmt(k): {"comuta": v[0], "nao_comuta": v[1]}
                            for k, v in sorted(tab.items(), key=lambda kv: -sum(kv[1]))},
        "palavras": {k: {"comuta": v[0], "nao_comuta": v[1]} for k, v in sorted(tab_pal.items())},
        "palavras_mistas": len(misto_pal),
        "palavra_mais_tipos": len(tab_pal_tipo),
        "palavra_mais_tipos_mistos": len(misto_pt),
        "palavra_mais_tipos_exemplos_mistos": dict(list(misto_pt.items())[:20]),
        "por_tamanho": {f"{a}x{b}": {"comuta": v[0], "nao_comuta": v[1]} for (a, b), v in sorted(tab_tipo_par.items())},
        "regra_paridade": {"acertos": regra_ok, "erros": regra_erro, "assimetrias_h1_h2": regra_assim},
        "familias": {
            "clique_max_nao_comutacao_hist": {str(k): v for k, v in sorted(hist_clique.items())},
            "componentes_nao_comutacao_tamanho_hist": {str(k): v for k, v in sorted(hist_comp.items())},
            "n_componentes_por_tour_hist": {str(k): v for k, v in sorted(hist_ncomp.items())},
        },
        "segundos": time.time() - t0,
    }
    json.dump(out, open(AQUI / "dados" / "m5_comutacao.json", "w"), indent=1, ensure_ascii=False)
    print("salvo em dados/m5_comutacao.json")


if __name__ == "__main__":
    main()
