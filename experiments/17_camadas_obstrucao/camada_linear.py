"""camada_linear.py — só a camada linear, sem enumerar nada, em tabuleiros grandes.

Para cada R×C: beta1, dim span(losangos), dim span(losangos+hexágonos) sobre F2,
se os funcionais #H+ e #V+ (mod 2) anulam todos os losangos, e se eles são
independentes como funcionais no espaço de ciclos (isto é, se nenhuma
combinação não nula deles é uma cobordo / soma de estrelas de vértices).

Convenção de tipos (a mesma de KnightMove-cadeia/.../cadeia_numba.py, Grafo.modo):
  H = aresta que anda 1 linha e 2 colunas; V = 2 linhas e 1 coluna;
  sinal '+' se dlin·dcol > 0.
Se codim(losangos) == 2 e H+, V+ anulam losangos e são independentes no espaço
de ciclos, então (#H+ mod 2, #V+ mod 2) É o invariante linear completo.

Uso: camada_linear.py [saida.json]
"""
import json, sys

M = [(1, 2), (2, 1), (-1, 2), (-2, 1), (1, -2), (2, -1), (-1, -2), (-2, -1)]


def grafo(R, C):
    V = R * C
    adj = [[] for _ in range(V)]
    E = {}
    tipo = []
    for r in range(R):
        for c in range(C):
            u = r * C + c
            for dr, dc in M:
                a, b = r + dr, c + dc
                if 0 <= a < R and 0 <= b < C:
                    w = a * C + b
                    adj[u].append(w)
                    if u < w:
                        E[(u, w)] = len(E)
                        tipo.append(("H" if abs(dr) == 1 else "V") + ("+" if dr * dc > 0 else "-"))
    return V, adj, E, tipo


def ciclos(V, adj, E, k):
    eid = lambda u, w: E[(min(u, w), max(u, w))]
    S = set()
    for s in range(V):
        pilha = [(s, (s,))]
        while pilha:
            x, p = pilha.pop()
            if len(p) == k:
                if s in adj[x] and p[1] < p[-1]:
                    S.add(sum(1 << eid(p[i], p[(i + 1) % k]) for i in range(k)))
                continue
            for y in adj[x]:
                if y > s and y not in p:
                    pilha.append((y, p + (y,)))
    return list(S)


class Base:
    def __init__(self):
        self.piv = {}

    def red(self, x):
        while x:
            h = x.bit_length()
            if h in self.piv:
                x ^= self.piv[h]
            else:
                return x
        return 0

    def ins(self, x):
        x = self.red(x)
        if x:
            self.piv[x.bit_length()] = x
            return True
        return False


def analisa(R, C):
    V, adj, E, tipo = grafo(R, C)
    nE = len(E)
    # componentes
    vis = [False] * V; comp = 0
    for s in range(V):
        if vis[s]: continue
        comp += 1; st = [s]; vis[s] = True
        while st:
            x = st.pop()
            for y in adj[x]:
                if not vis[y]: vis[y] = True; st.append(y)
    beta1 = nE - V + comp
    C4 = ciclos(V, adj, E, 4)
    C6 = ciclos(V, adj, E, 6)
    b = Base()
    for c in C4: b.ins(c)
    d4 = len(b.piv)
    for c in C6: b.ins(c)
    d46 = len(b.piv)
    mask = {t: sum(1 << i for i in range(nE) if tipo[i] == t) for t in ("H+", "H-", "V+", "V-")}
    par = lambda x, m: bin(x & m).count("1") & 1
    anula = all(par(c, mask["H+"]) == 0 and par(c, mask["V+"]) == 0 for c in C4)
    # independência de H+, V+ como funcionais no espaço de ciclos:
    # um funcional (vetor y em F2^E) é nulo no espaço de ciclos sse y está no
    # espaço de cortes (span das estrelas). Testa y = H+, V+, H+ + V+.
    eid = lambda u, w: E[(min(u, w), max(u, w))]
    cortes = Base()
    for v in range(V):
        cortes.ins(sum(1 << eid(v, w) for w in adj[v]))
    indep = all(cortes.red(y) != 0 for y in (mask["H+"], mask["V+"], mask["H+"] ^ mask["V+"]))
    # relações esperadas: H+ + H- e V+ + V- são cortes (nulos em ciclos)
    rel = cortes.red(mask["H+"] ^ mask["H-"]) == 0 and cortes.red(mask["V+"] ^ mask["V-"]) == 0
    return dict(tab=f"{R}x{C}", V=V, E=nE, beta1=beta1, n_losangos=len(C4), n_hexagonos=len(C6),
                dim_losangos=d4, codim_losangos=beta1 - d4, dim_los_hex=d46, codim_los_hex=beta1 - d46,
                losangos_anulam_HpVp=anula, HpVp_independentes_em_ciclos=indep,
                Hp_mais_Hm_e_Vp_mais_Vm_sao_cortes=rel)


if __name__ == "__main__":
    tabs = [(3, n) for n in (4, 6, 8, 10, 12, 14, 16, 20, 30)] + [(4, n) for n in (5, 6, 8, 10, 16, 30)] + \
           [(5, n) for n in (5, 6, 8, 10, 16, 30)] + [(6, n) for n in (6, 7, 8, 10, 16, 30)] + \
           [(7, 7), (7, 8), (8, 8), (10, 10), (12, 12), (16, 16), (20, 20)]
    out = []
    for R, C in tabs:
        r = analisa(R, C)
        out.append(r)
        print(json.dumps(r, ensure_ascii=False), flush=True)
    if len(sys.argv) > 1:
        json.dump(out, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
