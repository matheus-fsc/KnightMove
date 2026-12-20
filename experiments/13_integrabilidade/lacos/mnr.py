# mnr.py — controle positivo do item 3: modelo de laços COM cruzamento de Martins–Nienhuis–Rietman
# (PRL 81, 504, 1998; arXiv cond-mat/9709051, eq. (2), p. 3 do PDF do arXiv):
#     w_a(µ) = 1 − µ,  w_b(µ) = µ,  w_c(µ) = (1 − q/2) µ (1 − µ),   fugacidade de laço q (= nosso n).
# w_a, w_b = os dois espelhos (as duas maneiras de os fios se evitarem), w_c = passagem livre (cruzamento).
# Rede a 45°, cilindro de largura L (par), base de conectividades = emparelhamentos perfeitos dos L pontos
# (setor de 0 defeitos; com cruzamento os emparelhamentos não precisam ser planares).
# Operador local nos fios (i, i+1):  Ř_i = x·Id + y·E_i + z·P_i  (Id: os fios seguem, E_i: contração, P_i: cruzamento).
# T = Π_{i ímpar} Ř_i(camada 2) · Π_{i par} Ř_i(camada 1).
import itertools, sys, json, time, os
import numpy as np, scipy.sparse as sp

def emparelhamentos(L):
    def rec(livres):
        if not livres: yield (); return
        a = livres[0]
        for k in range(1, len(livres)):
            b = livres[k]; resto = livres[1:k] + livres[k + 1:]
            for m in rec(resto): yield ((a, b),) + m
    out = []
    for m in rec(list(range(L))):
        p = [0] * L
        for a, b in m: p[a] = b; p[b] = a
        out.append(tuple(p))
    return out

class Base:
    def __init__(self, L):
        self.L = L; self.st = emparelhamentos(L); self.ix = {s: i for i, s in enumerate(self.st)}; self.S = len(self.st)
    def ops(self, i, j=None):
        """matrizes esparsas (Id não precisa) de E (com contagem de laços) e P para os pontos i, j (padrão j=i+1 mod L)"""
        L = self.L; j = (i + 1) % L if j is None else j
        rE, cE, laco, rP, cP = [], [], [], [], []
        for c, s in enumerate(self.st):
            p = list(s)
            if p[i] == j:
                rE.append(c); cE.append(c); laco.append(1); rP.append(c); cP.append(c)
            else:
                a, b = p[i], p[j]
                q = p[:]; q[a] = b; q[b] = a; q[i] = j; q[j] = i
                rE.append(self.ix[tuple(q)]); cE.append(c); laco.append(0)
                q = p[:]; q[i] = b; q[b] = i; q[j] = a; q[a] = j
                rP.append(self.ix[tuple(q)]); cP.append(c)
        return (np.array(rE), np.array(cE), np.array(laco)), (np.array(rP), np.array(cP))

def montar_camadas(B):
    return [B.ops(i) for i in range(B.L)]

def Rloc(B, opi, x, y, z, n):
    (rE, cE, laco), (rP, cP) = opi; S = B.S
    M = x * sp.identity(S, format='csr') + sp.csr_matrix((y * n ** laco, (rE, cE)), shape=(S, S)) \
        + sp.csr_matrix((z * np.ones(len(rP)), (rP, cP)), shape=(S, S))
    return M

def T(B, ops, w1, w2, n):
    """w1 = (x,y,z) da camada par, w2 da camada ímpar"""
    M = sp.identity(B.S, format='csr')
    for i in range(0, B.L, 2): M = Rloc(B, ops[i], *w1, n) @ M
    for i in range(1, B.L, 2): M = Rloc(B, ops[i], *w2, n) @ M
    return M.tocsr()

def pesos_int(mu, n):
    """(Id, E, P) para as duas camadas, escalonados: na camada 2 os espelhos trocam (cruzamento µ -> 1-µ)"""
    c = (1 - n / 2) * mu * (1 - mu)
    return (mu, 1 - mu, c), (1 - mu, mu, c)

# ---- matriz linha-a-linha (a da eq. (8) do artigo): fio auxiliar horizontal que dá a volta no cilindro ----
# Pontos 0..L-1 = fios verticais, L = ponta corrente do fio auxiliar (X), L+1 = entrada do auxiliar (W0).
# Vértice i, operador L_{X,i}(λ) do artigo: I (cruza, peso λ(k−λ)) = identidade nos emparelhamentos;
# b (peso k−λ) = troca dos parceiros de i e X = P; E (peso λ) = contração de i com X.  k = 1 − n/2.
class LinhaALinha:
    def __init__(self, L):
        self.L = L; self.B = Base(L); self.BB = Base(L + 2)
        self.opsX = [self.BB.ops(i, L) for i in range(L)]
        S, SS = self.B.S, self.BB.S
        emb = [self.BB.ix[tuple(list(s) + [L + 1, L])] for s in self.B.st]
        self.Emb = sp.csr_matrix((np.ones(S), (emb, np.arange(S))), shape=(SS, S))
        r, c, lc = [], [], []
        for cc, s in enumerate(self.BB.st):
            p = list(s)
            if p[L] == L + 1: q = p[:L]; lc.append(1)
            else:
                a, b = p[L], p[L + 1]; q = p[:L]; q[a] = b; q[b] = a; lc.append(0)
            r.append(self.B.ix[tuple(q)]); c.append(cc)
        self.glue_rc = (np.array(r), np.array(c), np.array(lc))
    def t(self, wI, wb, wE, n):
        """t = Cola · L_{X,L-1} ··· L_{X,0} · Emb   (pesos genéricos: wI cruzamento, wb e wE os dois espelhos)"""
        r, c, lc = self.glue_rc
        G = sp.csr_matrix((n ** lc.astype(float), (r, c)), shape=(self.B.S, self.BB.S))
        M = self.Emb
        for i in range(self.L): M = Rloc(self.BB, self.opsX[i], wI, wE, wb, n) @ M
        return (G @ M).tocsr()
    def t_int(self, lam, n):
        k = 1 - n / 2
        return self.t(lam * (k - lam), k - lam, lam, n)
