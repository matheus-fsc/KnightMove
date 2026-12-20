# Teste independente do passo "max ao finalizar" (item 4 do PROMPT): para uma faixa m x n pequena,
# com as MESMAS arestas de corte fictícias do programa (4/2 por vértice em toda coluna), calcula por força bruta
#   Bglob = max_{du-vetor} Σ_{preenchimentos internos} Π_v Bw[r][2-k_v-du_v] Tw[r][du_v]   (a quantidade real)
#   Bsum  = Σ_{du-vetor}   (mesma soma)                                                  (sem max)
# e compara com o valor do DP (fmaxtest modo 0 = max por vértice, modo 1 = soma), que tem que satisfazer
#   Bglob <= DP_max <= DP_sum = Bsum.   Uso: python3 sanduiche_bruto.py m n ta tb tg
import sys, math, itertools, subprocess
m, n = int(sys.argv[1]), int(sys.argv[2]); ta, tb, tg = map(float, sys.argv[3:6])
V = [(c, r) for c in range(n) for r in range(m)]
idx = {v: i for i, v in enumerate(V)}
E = []
for (c, r), i in idx.items():
    for dc, dr in ((1,2),(1,-2),(2,1),(2,-1)):
        j = idx.get((c+dc, r+dr))
        if j is not None: E.append((i, j))
def esym(L):
    e = [1.0, 0, 0, 0, 0]
    for x in L:
        for d in range(4, 0, -1): e[d] += e[d-1]*x
    return e[:3]
Bw, Tw = [], []
for r in range(m):
    L = [ta, ta, tb, tb] if r == 0 else [tg, tg] if r == 1 else []
    Bw.append(esym(L))
    U = sorted(([1/ta, 1/ta, 1/tg, 1/tg] if r == m-1 else [1/tb, 1/tb] if r == m-2 else []), reverse=True)
    Tw.append([1.0, U[0] if len(U) > 0 else 0, U[0]*U[1] if len(U) > 1 else 0])
# enumera preenchimentos internos com grau <= 2, agrupando por vetor de graus
cnt = {}
deg = [0]*len(V)
def dfs(k):
    if k == len(E):
        key = tuple(deg); cnt[key] = cnt.get(key, 0) + 1; return
    dfs(k+1); a, b = E[k]
    if deg[a] < 2 and deg[b] < 2:
        deg[a] += 1; deg[b] += 1; dfs(k+1); deg[a] -= 1; deg[b] -= 1
dfs(0)
top = [i for i, (c, r) in enumerate(V) if r >= m-2]
def val(du):
    s = 0.0
    for key, ct in cnt.items():
        p = ct
        for i, (c, r) in enumerate(V):
            u = du.get(i, 0); dd = 2 - key[i] - u
            if dd < 0 or dd > 2: p = 0; break
            p *= Bw[r][dd]*Tw[r][u]
            if p == 0: break
        s += p
    return s
vals = [val(dict(zip(top, ch))) for ch in itertools.product(range(3), repeat=len(top))]
Bglob, Bsum = max(vals), sum(vals)
def dp(modo):
    o = subprocess.run(['./fmaxtest', str(m), str(n), str(modo), str(ta), str(tb), str(tg)], capture_output=True, text=True).stdout
    return math.exp(float(o.split('ln(valor final)=')[1].split()[0]))
Dmax, Dsum = dp(0), dp(1)
print(f"m={m} n={n} theta=({ta},{tb},{tg}) preench_grau<=2={sum(cnt.values())}")
print(f"  Bglob={Bglob:.6e}  DP_max={Dmax:.6e}  DP_sum={Dsum:.6e}  Bsum={Bsum:.6e}")
ok = Bglob <= Dmax*(1+1e-9) and Dmax <= Dsum*(1+1e-9) and abs(Dsum-Bsum) <= 2e-5*Bsum
print("  OK" if ok else "  FALHA")
