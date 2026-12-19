# Contagem exata e independente de 2-fatores do grafo do cavalo m x n (inteiros Python).
# Método diferente do fmaxtest: ordem LINHA-maior (o fmaxtest usa coluna-maior), estado = dict
# {tupla de graus dos vértices ativos: contagem}, aresta por aresta. Uso: python3 conta2f.py m n
import sys, math
m, n = int(sys.argv[1]), int(sys.argv[2])
V = [(r, c) for r in range(m) for c in range(n)]           # linha-maior
idx = {v: i for i, v in enumerate(V)}
nb = {i: [] for i in range(len(V))}
for (r, c), i in idx.items():
    for dr, dc in ((1,2),(2,1),(2,-1),(1,-2),(-1,2),(-2,1),(-2,-1),(-1,-2)):
        j = idx.get((r+dr, c+dc))
        if j is not None: nb[i].append(j)
last = {i: max(nb[i] + [i]) for i in nb}                    # vértice finalizado após processar last[i]
dp = {(): 1}; act = []                                       # act = lista de vértices ativos (ordem)
for v in range(len(V)):
    prev = sorted(u for u in nb[v] if u < v)
    act2 = act + [v]; pos = {u: k for k, u in enumerate(act2)}
    new = {}
    for st, cnt in dp.items():
        st = list(st) + [0]
        def rec(k, st):
            if k == len(prev):
                key = tuple(st); new[key] = new.get(key, 0) + cnt; return
            rec(k+1, st)
            a, b = pos[prev[k]], pos[v]
            if st[a] < 2 and st[b] < 2:
                st2 = st[:]; st2[a] += 1; st2[b] += 1; rec(k+1, st2)
        rec(0, st)
    # finaliza vértices cujos vizinhos já foram todos processados (exige grau 2)
    keep = [k for k, u in enumerate(act2) if last[u] > v]
    fin = [k for k, u in enumerate(act2) if last[u] <= v]
    dp = {}
    for st, cnt in new.items():
        if all(st[k] == 2 for k in fin):
            key = tuple(st[k] for k in keep); dp[key] = dp.get(key, 0) + cnt
    act = [act2[k] for k in keep]
tot = dp.get((), 0)
print(f"{m}x{n}: #2F = {tot}  ln = {math.log(tot):.6f}")
