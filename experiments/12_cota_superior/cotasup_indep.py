# Implementação INDEPENDENTE do certificado da cota superior (não reaproveita código do cotasup.c).
# Monta, para cada linha r da faixa e cada δ (arestas do corte de cima no vértice que sai), a matriz esparsa
# da transição de um passo de vértice; o operador de coluna é G = P_{m-1} ∘ … ∘ P_0 com
#   P_r(x) = max_δ  A_{r,δ} x      (máximo entrada a entrada).
# Fase 1: iteração de potência em float -> w.  Fase 2 (opcional, --exato): G(w) e λ = max G(w)/w em
# frações EXATAS (fractions.Fraction), com θ racional.  Uso:
#   python3 cotasup_indep.py m colunas a/64 b/64 g/64 [--exato]
import sys, numpy as np, scipy.sparse as sp
from fractions import Fraction as Fr

m = int(sys.argv[1]); cols = int(sys.argv[2])
th = [Fr(t) for t in sys.argv[3:6]]          # θα, θβ, θγ como frações (ex.: 43/64)
exato = '--exato' in sys.argv
W = 2 * m + 1                                # janela: últimos W vértices em ordem coluna-maior
S = 3 ** W

# Vizinhos anteriores do vértice (c, r) dentro da janela: posição k = distância para trás (1..W).
# (c-1, r±2) está a m∓2 posições; (c-2, r±1) está a 2m∓1 posições.
def anteriores(r):
    out = []
    for dc, dr in ((1, 2), (1, -2), (2, 1), (2, -1)):
        rr = r - dr
        if 0 <= rr < m:
            out.append(dc * m + (r - rr))     # distância em posições na ordem coluna-maior
    return out

# Arestas de corte de cada linha: baixo (somadas, peso θ) e cima (maximizadas, peso 1/θ).
def baixo(r):
    return [th[0], th[0], th[1], th[1]] if r == 0 else [th[2], th[2]] if r == 1 else []
def cima(r):
    return [1/th[0], 1/th[0], 1/th[2], 1/th[2]] if r == m-1 else [1/th[1], 1/th[1]] if r == m-2 else []
def esim(L, d):                               # soma dos produtos de d elementos distintos (multiconjunto)
    from itertools import combinations
    return sum((np.prod(c) if c else Fr(1)) for c in combinations(L, d)) if d <= len(L) else Fr(0)
def maxprod(L, d):                            # maior produto de d elementos
    if d > len(L): return Fr(0)
    L = sorted(L, reverse=True); p = Fr(1)
    for x in L[:d]: p *= x
    return p

pot = 3 ** np.arange(W)                       # dígito j (0-based) = grau do vértice a j+1 posições atrás
dig = (np.arange(S)[:, None] // pot[None, :]) % 3   # S x W

def matrizes(r):
    """Para o passo que adiciona um vértice na linha r: dict δ -> (linhas, colunas, peso Fraction)."""
    nb = anteriores(r)
    sai = (r - W) % m                          # linha do vértice que sai da janela
    ent = {}
    for mask in range(1 << len(nb)):
        esc = [nb[b] for b in range(len(nb)) if mask >> b & 1]
        if len(esc) > 2: continue
        d2 = dig.copy()
        for k in esc: d2[:, k - 1] += 1
        ok = (d2 <= 2).all(axis=1)
        k_int = d2[:, W - 1]                   # grau interno final do vértice que sai
        novo = len(esc) + 0 * k_int
        ns = novo + 3 * (d2[:, :W - 1] @ pot[:W - 1])   # desloca: novo vértice na posição 1
        for delta in range(3):
            for dd in range(3):
                kk = 2 - dd - delta
                sel = ok & (k_int == kk)
                if not sel.any(): continue
                wgt = esim(baixo(sai), dd) * maxprod(cima(sai), delta)
                if wgt == 0: continue
                src = np.nonzero(sel)[0]
                ent.setdefault(delta, []).append((ns[src], src, wgt))
    return ent

M = [matrizes(r) for r in range(m)]
def mat_float(lst):
    rows = np.concatenate([a for a, b, w in lst]); cl = np.concatenate([b for a, b, w in lst])
    val = np.concatenate([np.full(len(a), float(w)) for a, b, w in lst])
    return sp.csr_matrix((val, (rows, cl)), shape=(S, S))
MF = [{d: mat_float(l) for d, l in Mr.items()} for Mr in M]
def G(x):
    for r in range(m):
        x = np.max(np.vstack([MF[r][d] @ x for d in MF[r]]), axis=0)
    return x

fant = S - 1                                   # janela fantasma: todos com grau 2
x = np.zeros(S); x[fant] = 1.0
lam = 0
for c in range(cols):
    y = G(x); lam = y.max(); x = y / lam
print(f"m={m} theta={tuple(map(str, th))} lam_float={lam:.6f} por_casa={lam ** (1/m):.6f} suporte={int((x > 0).sum())}")

if exato:
    # w racional = x arredondado para 2^-40 (qualquer w >= 0 serve); G(w) exato com frações.
    w = [Fr(int(round(v * 2**40)), 2**40) for v in x]
    cur = w
    for r in range(m):
        out = [Fr(0)] * S
        for d, lst in M[r].items():
            acc = {}
            for ns, src, wgt in lst:
                for a, b in zip(ns.tolist(), src.tolist()):
                    if cur[b]: acc[a] = acc.get(a, 0) + wgt * cur[b]
            for a, v in acc.items():
                if v > out[a]: out[a] = v
        cur = out
    viol = sum(1 for s in range(S) if cur[s] > 0 and w[s] == 0)
    lam_ex = max(cur[s] / w[s] for s in range(S) if w[s] > 0)
    print(f"EXATO: w(fantasma)>0: {w[fant] > 0}  violacoes={viol}  lambda_exato={float(lam_ex):.9f}"
          f"  (<= {float(lam_ex) + 1e-9:.9f})  por_casa={float(lam_ex) ** (1/m):.6f}")
