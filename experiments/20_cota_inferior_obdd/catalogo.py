"""Exp. 20, passo 1: catalogo de blocos.
(a) para cada forma a x b usada nas montagens, um ciclo hamiltoniano do bloco contendo as
    4 portas (verificado de forma independente);
(b) para o bloco 8x8: o conjunto S de 4-ciclos Q 'trocaveis' -- existem ciclos C, C' do bloco,
    ambos com as 4 portas, com C delta C' = E(Q) -- com testemunhas; conectividade do grafo
    Gamma_S sobre E' = uniao das arestas dos Q em S; e o teste de sobreposicao
    E' inter (E' + delta) != vazio para delta em {+-4}^2.
Saida: catalogo.json (pequeno)."""
import sys, os, json, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blocos import *

FORMAS = [(a, b) for a in (5,6,7,8,9,10,11,12,14) for b in (6,8,10,12,14)]

def ciclo_com_portas(a, b, extra=(), proib=(), tentativas=40):
    P = portas(a, b)
    r = acha(a, b, list(P.values()) + list(extra), proib, tentativas=tentativas)
    return r if isinstance(r, list) else None

def confere_bloco(a, b, seq):
    V = [(r, c) for r in range(a) for c in range(b)]
    E = arestas_ciclo(seq)
    ok = eh_ciclo_hamiltoniano(E, V)
    for p, q in portas(a, b).values(): ok = ok and frozenset((p, q)) in E
    return ok

def quatro_ciclos(a, b):
    V = [(r, c) for r in range(a) for c in range(b)]
    viz = {v: [(v[0]+dr, v[1]+dc) for dr, dc in MOV if 0 <= v[0]+dr < a and 0 <= v[1]+dc < b] for v in V}
    Qs = set()
    for v1 in V:
        for v2 in viz[v1]:
            for v3 in viz[v2]:
                if v3 == v1: continue
                for v4 in viz[v3]:
                    if v4 in (v1, v2): continue
                    if v1 in viz[v4]:
                        cyc = (v1, v2, v3, v4)
                        # forma canonica
                        rots = []
                        for k in range(4):
                            r = cyc[k:] + cyc[:k]; rots += [r, (r[0],) + tuple(reversed(r[1:]))]
                        Qs.add(min(rots))
    return sorted(Qs), viz

def main():
    cat = {"formas": {}, "troca8": []}
    for a, b in FORMAS:
        seq = ciclo_com_portas(a, b)
        assert seq is not None and confere_bloco(a, b, seq), (a, b)
        cat["formas"][f"{a}x{b}"] = [list(v) for v in seq]
    print("formas ok:", len(cat["formas"]), flush=True)
    a = b = 8
    Qs, viz = quatro_ciclos(a, b)
    P = portas(a, b)
    portas_E = {frozenset(e) for e in P.values()}
    cantos = [v for v in viz if len(viz[v]) == 2]
    forc = {frozenset((v, w)) for v in cantos for w in viz[v]}
    V = list(viz)
    S = []
    for Q in Qs:
        es = [frozenset((Q[k], Q[(k+1) % 4])) for k in range(4)]
        if any(e in portas_E or e in forc for e in es): continue
        ach = None
        for par in ((0, 2), (1, 3)):
            em = [tuple(es[k]) for k in par]; fora = [tuple(es[k]) for k in range(4) if k not in par]
            for t in range(12):
                try:
                    r = acha(a, b, list(P.values()) + em, fora, tentativas=1, lim=300000, semente0=1000*t)
                except Exception:
                    r = None
                if not isinstance(r, list):
                    # semente diferente: acha usa sementes 1..tentativas; varia via lim
                    continue
                E = arestas_ciclo(r)
                E2 = (E - {frozenset(x) for x in em}) | {frozenset(x) for x in fora}
                if confere_bloco(a, b, r) and eh_ciclo_hamiltoniano(E2, V) and all(frozenset(p) in E2 for p in P.values()):
                    seq2 = ordena(E2)
                    ach = {"Q": [list(v) for v in Q], "C": [list(v) for v in r], "Cl": [list(v) for v in seq2]}
                    break
            if ach: break
        if ach: S.append(ach)
    cat["troca8"] = S
    print("4-ciclos no 8x8:", len(Qs), " trocaveis:", len(S), flush=True)
    # E' e Gamma_S
    Ep = {}
    for k, s in enumerate(S):
        Q = [tuple(v) for v in s["Q"]]
        for i in range(4): Ep.setdefault(frozenset((Q[i], Q[(i+1) % 4])), []).append(k)
    # componentes de Gamma_S (arestas ligadas se estao num mesmo Q)
    pai = list(range(len(S)))
    def f(x):
        while pai[x] != x: pai[x] = pai[pai[x]]; x = pai[x]
        return x
    for e, ks in Ep.items():
        for k in ks[1:]: pai[f(k)] = f(ks[0])
    comps = len({f(k) for k in range(len(S))})
    todas = {frozenset((v, w)) for v in V for w in viz[v]}
    print("|E'| =", len(Ep), "de", len(todas), "arestas internas; componentes de Gamma_S:", comps)
    sob = {}
    for dr, dc in itertools.product((4, -4), repeat=2):
        desl = {frozenset(((p[0]+dr, p[1]+dc), (q[0]+dr, q[1]+dc))) for p, q in map(tuple, Ep)}
        sob[f"{dr},{dc}"] = len(desl & set(Ep))
    print("sobreposicao E' x (E'+delta):", sob)
    cat["Elinha"] = sorted([sorted(list(map(list, e))) for e in Ep])
    cat["componentes_GammaS"] = comps
    cat["sobreposicao"] = sob
    cat["n_4ciclos_8x8"] = len(Qs)
    json.dump(cat, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "catalogo.json"), "w"))

def ordena(E):
    adj = {}
    for e in E:
        p, q = tuple(e); adj.setdefault(p, []).append(q); adj.setdefault(q, []).append(p)
    v0 = (0, 0); seq = [v0]; prev = None; cur = v0
    while True:
        nx = adj[cur][0] if adj[cur][0] != prev else adj[cur][1]
        if nx == v0: break
        seq.append(nx); prev, cur = cur, nx
    return seq

if __name__ == "__main__":
    main()
