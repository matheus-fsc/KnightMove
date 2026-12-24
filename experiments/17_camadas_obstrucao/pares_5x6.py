"""pares_5x6.py — por que os 8 tours do 5×6 ficam em 2 componentes mesmo com ciclos de até 12?

Enumera os 2-fatores do 5×6 (adaptação de fat2_original_6x6.py para R×C), separa os
tours, acha as componentes por losangos+hexágonos e, para CADA par de tours em
componentes diferentes, decompõe T ⊕ T' em ciclos (T ⊕ T' tem grau 0, 2 ou 4 em
cada vértice; num vértice de grau 4 a decomposição não é única, então reportamos
o grau máximo e o número de componentes conexas de T ⊕ T').

Se nenhum par entre componentes tem T ⊕ T' igual a UM ciclo simples, então
nenhum conjunto de flips de ciclo único (de qualquer comprimento) conecta os
tours: a desconexão é estrutural, não de "faltar movimento".
"""
import itertools, collections, json, sys

R, C = (int(a) for a in sys.argv[1:3]) if len(sys.argv) > 2 else (5, 6)
V = R * C
M = [(1, 2), (2, 1), (-1, 2), (-2, 1), (1, -2), (2, -1), (-1, -2), (-2, -1)]
adj = [[] for _ in range(V)]
for r in range(R):
    for c in range(C):
        for dr, dc in M:
            a, b = r + dr, c + dc
            if 0 <= a < R and 0 <= b < C:
                adj[r * C + c].append(a * C + b)
E = {}
for u in range(V):
    for w in adj[u]:
        if u < w:
            E[(u, w)] = len(E)
ends = {i: e for e, i in E.items()}
eid = lambda u, w: E[(min(u, w), max(u, w))]

deg = [0] * V; cur = []; F = []
def rec(v):
    if v == V:
        F.append(sum(1 << eid(*e) for e in cur)); return
    need = 2 - deg[v]
    later = [w for w in adj[v] if w > v and deg[w] < 2]
    for ch in itertools.combinations(later, need):
        for w in ch: deg[w] += 1; cur.append((v, w))
        deg[v] += need
        ok = all(deg[u] == 2 or deg[u] + sum(1 for x in adj[u] if x > v and deg[x] < 2) >= 2 for u in range(v + 1, V))
        if ok: rec(v + 1)
        deg[v] -= need
        for w in ch: deg[w] -= 1; cur.pop()
rec(0)

def componentes_arestas(mask):
    a = collections.defaultdict(list)
    for i in range(len(E)):
        if mask >> i & 1:
            u, w = ends[i]; a[u].append(w); a[w].append(u)
    vis = set(); comps = []
    for s in a:
        if s in vis: continue
        st = [s]; vis.add(s); cc = [s]
        while st:
            x = st.pop()
            for y in a[x]:
                if y not in vis: vis.add(y); st.append(y); cc.append(y)
        comps.append(cc)
    return a, comps

def eh_tour(f):
    a, comps = componentes_arestas(f)
    return len(comps) == 1 and len(comps[0]) == V

tours = [f for f in F if eh_tour(f)]
idx = {f: i for i, f in enumerate(tours)}

def ciclos(k):
    S = set()
    for s in range(V):
        def dfs(p):
            if len(p) == k:
                if p[0] in adj[p[-1]]:
                    S.add(sum(1 << eid(p[i], p[(i + 1) % k]) for i in range(k)))
                return
            for w in adj[p[-1]]:
                if w > s and w not in p: dfs(p + [w])
        dfs([s])
    return list(S)

movs = ciclos(4) + ciclos(6)
pai = list(range(len(tours)))
def acha(x):
    while pai[x] != x: pai[x] = pai[pai[x]]; x = pai[x]
    return x
for i, t in enumerate(tours):
    for m in movs:
        j = idx.get(t ^ m)
        if j is not None: pai[acha(i)] = acha(j)
comp = [acha(i) for i in range(len(tours))]

pares = collections.Counter(); ciclo_unico = 0; exemplos = []
for i in range(len(tours)):
    for j in range(i + 1, len(tours)):
        if comp[i] == comp[j]: continue
        d = tours[i] ^ tours[j]
        a, comps = componentes_arestas(d)
        gmax = max(len(v) for v in a.values())
        nare = bin(d).count("1")
        um_ciclo = (len(comps) == 1 and gmax == 2)
        ciclo_unico += um_ciclo
        pares[(nare, len(comps), gmax)] += 1
saida = {
    "tab": f"{R}x{C}", "n_2fatores": len(F), "n_tours": len(tours),
    "tamanhos_componentes_4+6": sorted(collections.Counter(comp).values()),
    "pares_entre_componentes": sum(pares.values()),
    "pares_com_TxorT_ciclo_unico": ciclo_unico,
    "distribuicao_(|TxorT|,n_comp_conexas,grau_max)": {str(k): v for k, v in sorted(pares.items())},
}
print(json.dumps(saida, ensure_ascii=False, indent=1))
