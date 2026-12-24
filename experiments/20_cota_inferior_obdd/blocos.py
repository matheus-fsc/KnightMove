"""Utilitarios do exp. 20: portas, chamadas ao hc, verificacao independente de ciclos."""
import subprocess, os, itertools
HC = os.environ.get("HC_BIN", "/tmp/claude-1000/s/148765434146/scratchpad/e20/hc")
MOV = [(1,2),(2,1),(2,-1),(1,-2),(-1,-2),(-2,-1),(-2,1),(-1,2)]

def portas(a, b):
    """Portas locais (arestas) de um bloco a x b: esquerda, direita, topo, base."""
    return {"esq": ((1,1),(3,0)), "dir": ((0,b-1),(2,b-2)),
            "topo": ((1,b-2),(0,b-4)), "base": ((a-1,b-1),(a-2,b-3))}

def eh_cavalo(p, q):
    return (abs(p[0]-q[0]), abs(p[1]-q[1])) in ((1,2),(2,1))

def entrada(a, b, forcadas=(), proibidas=()):
    s = f"{a} {b}\n{len(forcadas)}\n"
    s += "".join(f"{p[0]} {p[1]} {q[0]} {q[1]}\n" for p,q in forcadas)
    s += f"{len(proibidas)}\n" + "".join(f"{p[0]} {p[1]} {q[0]} {q[1]}\n" for p,q in proibidas)
    return s

def acha(a, b, forcadas=(), proibidas=(), tentativas=30, lim=200000, semente0=0):
    inp = entrada(a, b, forcadas, proibidas)
    for s in range(semente0+1, semente0+tentativas+1):
        res = subprocess.run([HC, "find", str(s), str(lim)], input=inp, capture_output=True, text=True)
        if res.returncode != 0: return None   # restricoes inconsistentes (ex.: grau forcado > 2)
        out = res.stdout.split()
        if out and out[0] == "NONE": return None
        if out and out[0] != "ABORT":
            seq = [int(x) for x in out]
            return [(v//b, v % b) for v in seq]
    return "ABORT"

def arestas_ciclo(seq):
    return {frozenset((seq[i], seq[(i+1) % len(seq)])) for i in range(len(seq))}

def eh_ciclo_hamiltoniano(arestas, vertices):
    """Verificacao independente: todo vertice grau 2, conexo, so arestas de cavalo."""
    vertices = set(vertices)
    adj = {v: [] for v in vertices}
    for e in arestas:
        p, q = tuple(e)
        if p not in vertices or q not in vertices or not eh_cavalo(p, q): return False
        adj[p].append(q); adj[q].append(p)
    if any(len(l) != 2 for l in adj.values()): return False
    v0 = next(iter(vertices)); vistos = {v0}; pilha = [v0]
    while pilha:
        u = pilha.pop()
        for w in adj[u]:
            if w not in vistos: vistos.add(w); pilha.append(w)
    return len(vistos) == len(vertices)

# ---------------------------------------------------------------- montagem global
def junta_blocos(ciclos, lims_lin, lims_col):
    """ciclos[(i,j)] = lista de vertices LOCAIS do ciclo do bloco (i,j); blocos dados pelos
    limites de linhas/colunas.  Junta pela arvore 'pente': horizontais em cada faixa e
    verticais na primeira coluna de blocos (Lema A).  Devolve o conjunto de arestas globais."""
    E = set()
    ni, nj = len(lims_lin)-1, len(lims_col)-1
    def g(i, j, p): return (lims_lin[i]+p[0], lims_col[j]+p[1])
    def dim(i, j): return (lims_lin[i+1]-lims_lin[i], lims_col[j+1]-lims_col[j])
    for (i, j), seq in ciclos.items():
        for e in arestas_ciclo(seq):
            p, q = tuple(e); E.add(frozenset((g(i,j,p), g(i,j,q))))
    def troca(rem1, rem2, add):
        for e in (rem1, rem2):
            assert e in E, "porta ausente"
            E.remove(e)
        for e in add:
            assert eh_cavalo(*tuple(e)); E.add(e)
    for i in range(ni):
        for j in range(nj-1):
            a, b = dim(i, j); a2, b2 = dim(i, j+1)
            PX, PY = portas(a, b)["dir"], portas(a2, b2)["esq"]
            x0, x1 = g(i,j,PX[0]), g(i,j,PX[1]); y0, y1 = g(i,j+1,PY[0]), g(i,j+1,PY[1])
            troca(frozenset((x0,x1)), frozenset((y0,y1)), [frozenset((x0,y0)), frozenset((x1,y1))])
    for i in range(ni-1):
        a, b = dim(i, 0); a2, b2 = dim(i+1, 0)
        PX, PY = portas(a, b)["base"], portas(a2, b2)["topo"]
        x0, x1 = g(i,0,PX[0]), g(i,0,PX[1]); y0, y1 = g(i+1,0,PY[0]), g(i+1,0,PY[1])
        troca(frozenset((x0,x1)), frozenset((y0,y1)), [frozenset((x0,y0)), frozenset((x1,y1))])
    return E
