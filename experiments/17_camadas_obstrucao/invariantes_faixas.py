"""invariantes_faixas.py — interpreta os invariantes lineares extras em 3×n e 4×n.

Testa funcionais 'naturais' y_S = paridade do nº de arestas em S, com S = arestas
de um tipo (H+,H-,V+,V-) cuja linha mais baixa é l (faixa de linhas l..l+1 para H,
l..l+2 para V). Fica com os que anulam todos os losangos e mede a dimensão do
seu span módulo o espaço de cortes (funcionais nulos no espaço de ciclos).
Se essa dimensão = codim(losangos), os invariantes são descritos por faixas.
"""
import itertools, json, sys
COLUNAS = True  # também faixas de colunas
from camada_linear import grafo, ciclos, Base

def faixas(R, C):
    V, adj, E, tipo = grafo(R, C)
    nE = len(E); ends = {i: e for e, i in E.items()}
    C4 = ciclos(V, adj, E, 4)
    b = Base(); [b.ins(c) for c in C4]
    beta1 = nE - V + 1
    eid = lambda u, w: E[(min(u, w), max(u, w))]
    cortes = Base()
    for v in range(V): cortes.ins(sum(1 << eid(v, w) for w in adj[v]))
    cand = {}
    for i in range(nE):
        u, w = ends[i]; l = min(u // C, w // C)
        cand.setdefault(f"{tipo[i]}@lin{l}", 0)
        cand[f"{tipo[i]}@lin{l}"] |= 1 << i
        if COLUNAS:
            cc = min(u % C, w % C)
            cand.setdefault(f"{tipo[i]}@col{cc}", 0)
            cand[f"{tipo[i]}@col{cc}"] |= 1 << i
    par = lambda x, m: bin(x & m).count("1") & 1
    ks = sorted(cand)
    # kernel: combinações de faixas cujo valor em todo losango é 0
    sindrome = {k: sum(par(c, cand[k]) << j for j, c in enumerate(C4)) for k in ks}
    # eliminação gaussiana carregando a combinação (como conjunto de nomes)
    linhas = [(sindrome[k], 1 << i) for i, k in enumerate(ks)]
    piv = {}; kernel = []
    for s_, comb in linhas:
        while s_:
            h = s_.bit_length()
            if h in piv: s_ ^= piv[h][0]; comb ^= piv[h][1]
            else: piv[h] = (s_, comb); break
        if not s_: kernel.append(comb)
    def funcional(comb):
        m = 0
        for i, k in enumerate(ks):
            if comb >> i & 1: m ^= cand[k]
        return m
    base = Base(); base.piv = dict(cortes.piv); escolhidos = []
    for comb in sorted(kernel, key=lambda c: bin(c).count("1")):
        if base.ins(funcional(comb)):
            escolhidos.append("+".join(ks[i] for i in range(len(ks)) if comb >> i & 1))
    bons = []
    return dict(tab=f"{R}x{C}", codim_losangos=beta1 - len(b.piv),
                faixas_que_anulam=sorted(bons), dim_span_faixas_mod_cortes=len(escolhidos),
                base_escolhida=escolhidos)

if __name__ == "__main__":
    out = [faixas(R, C) for R, C in [(3, 8), (3, 12), (4, 8), (4, 12), (5, 8), (6, 6), (8, 8)]]
    for r in out: print(json.dumps(r, ensure_ascii=False))
    json.dump(out, open("invariantes_faixas.json", "w"), ensure_ascii=False, indent=1)
