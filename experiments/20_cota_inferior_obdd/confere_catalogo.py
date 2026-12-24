"""Exp. 20: reconfere catalogo.json de forma independente do hc.c (so Python puro):
 - cada forma a x b: ciclo hamiltoniano do bloco que contem as 4 portas (e as 4 portas sao
   arestas distintas);
 - cada troca do 8x8: C e C' hamiltonianos, ambos com as 4 portas, C delta C' = E(Q), Q 4-ciclo,
   C contem um par de arestas opostas de Q e C' o outro;
 - Gamma_S conexo e E' = uniao dos Q; sobreposicoes E' inter (E'+delta) para delta em {+-4}^2."""
import sys, os, json, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blocos import *
c = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "catalogo.json")))
ok = True
for k, seq in c["formas"].items():
    a, b = map(int, k.split("x")); seq = [tuple(v) for v in seq]
    E = arestas_ciclo(seq); P = [frozenset(e) for e in portas(a, b).values()]
    ok &= eh_ciclo_hamiltoniano(E, [(r, q) for r in range(a) for q in range(b)]) and all(p in E for p in P) and len(set(P)) == 4
print("formas:", len(c["formas"]), "ok" if ok else "FALHA")
V8 = [(r, q) for r in range(8) for q in range(8)]; P8 = [frozenset(e) for e in portas(8, 8).values()]
Ep = set(); comp = list(range(len(c["troca8"])))
def f(x):
    while comp[x] != x: x = comp[x]
    return x
dono = {}
for i, s in enumerate(c["troca8"]):
    Q = [tuple(v) for v in s["Q"]]; EQ = {frozenset((Q[j], Q[(j+1) % 4])) for j in range(4)}
    C = arestas_ciclo([tuple(v) for v in s["C"]]); Cl = arestas_ciclo([tuple(v) for v in s["Cl"]])
    ok &= eh_ciclo_hamiltoniano(C, V8) and eh_ciclo_hamiltoniano(Cl, V8)
    ok &= all(p in C and p in Cl for p in P8) and (C ^ Cl) == EQ and len(EQ) == 4
    ok &= all(eh_cavalo(Q[j], Q[(j+1) % 4]) for j in range(4))
    for e in EQ:
        Ep.add(e)
        if e in dono: comp[f(i)] = f(dono[e])
        else: dono[e] = i
print("trocas:", len(c["troca8"]), "ok" if ok else "FALHA")
print("componentes Gamma_S:", len({f(i) for i in range(len(comp))}), " |E'|:", len(Ep))
for dr, dc in itertools.product((4, -4), repeat=2):
    D = {frozenset(((p[0]+dr, p[1]+dc), (q[0]+dr, q[1]+dc))) for p, q in map(tuple, Ep)}
    print("delta", (dr, dc), "|E' inter (E'+delta)| =", len(D & Ep))
