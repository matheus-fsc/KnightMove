# espectro_mnr.py — Teste C no controle positivo (laços com cruzamento de MNR, pesos integráveis eq. (2)),
# matriz linha-a-linha t(λ) no ponto isotrópico λ = k/2 (k = 1 − n/2), setor 0 defeitos, k=0, reflexão par.
# Mesma estatística (estat) do cavalo. Base vetorizada (emparelhamentos codificados em 4 bits por ponto).
# Uso: python3 -I espectro_mnr.py L n [--max_dim D] [--confere]
import sys, time, json, math
import numpy as np, scipy.sparse as sp
sys.path.insert(0, '.')
from espectro_lacos import estat, pico

def emparelhamentos(L):
    out = []
    def rec(livres, p):
        if not livres: out.append(p[:]); return
        a = livres[0]
        for kk in range(1, len(livres)):
            b = livres[kk]; p[a] = b; p[b] = a; rec(livres[1:kk] + livres[kk + 1:], p)
    rec(list(range(L)), [0] * L)
    return np.array(out, dtype=np.int64)

def chave(st):
    k = np.zeros(len(st), np.uint64)
    for i in range(st.shape[1]): k |= st[:, i].astype(np.uint64) << np.uint64(4 * i)
    return k

class BaseV:
    def __init__(self, L):
        self.L = L; self.st = emparelhamentos(L); self.S = len(self.st)
        k = chave(self.st); o = np.argsort(k); self.st = self.st[o]; self.k = k[o]
    def busca(self, st):
        i = np.searchsorted(self.k, chave(st)); assert (self.k[i] == chave(st)).all(); return i
    def ops(self, i, j):
        st = self.st; S = self.S; c = np.arange(S); a, b = st[:, i], st[:, j]; fech = a == j
        q = st.copy(); r = np.arange(S); nf = ~fech
        q[nf, a[nf]] = b[nf]; q[nf, b[nf]] = a[nf]; q[nf, i] = j; q[nf, j] = i
        rE = self.busca(q)
        q = st.copy(); q[nf, i] = b[nf]; q[nf, b[nf]] = i; q[nf, j] = a[nf]; q[nf, a[nf]] = j
        rP = self.busca(q)
        return rE, fech.astype(float), rP

def R(B, op, x, y, z, n):        # x·Id + y·E + z·P
    rE, laco, rP = op; S = B.S; c = np.arange(S)
    return (x * sp.identity(S, format='csr') + sp.csr_matrix((y * n ** laco, (rE, c)), shape=(S, S))
            + sp.csr_matrix((z * np.ones(S), (rP, c)), shape=(S, S))).tocsr()

class T:
    def __init__(self, L, n, lam=None):
        k = 1 - n / 2; lam = k / 2 if lam is None else lam
        self.B = BaseV(L); self.BB = BaseV(L + 2); self.L = L
        st = self.B.st; ext = np.hstack([st, np.full((len(st), 1), L + 1), np.full((len(st), 1), L)])
        self.emb = self.BB.busca(ext)
        self.Ls = [R(self.BB, self.BB.ops(i, L), lam * (k - lam), lam, k - lam, n) for i in range(L)]
        p = self.BB.st; fech = p[:, L] == L + 1; q = p[:, :L].copy(); nf = ~fech
        a, b = p[nf, L], p[nf, L + 1]; idx = np.flatnonzero(nf); q[idx, a] = b; q[idx, b] = a
        self.cola = self.B.busca(q); self.colap = np.where(fech, n, 1.0)
    def aplica(self, X):             # t·X, X: S × b
        Y = np.zeros((self.BB.S, X.shape[1])); Y[self.emb] = X
        for Lk in self.Ls: Y = Lk @ Y
        Z = np.zeros((self.B.S, X.shape[1])); np.add.at(Z, self.cola, Y * self.colap[:, None]); return Z

def simetrias(B):
    L = B.L; st = B.st
    rot = np.empty_like(st); ref = np.empty_like(st)
    for i in range(L): rot[:, (i + 1) % L] = (st[:, i] + 1) % L; ref[:, (-i) % L] = (-st[:, i]) % L
    return B.busca(rot), B.busca(ref)

def main():
    L, n = int(sys.argv[1]), float(sys.argv[2]); t0 = time.time()
    max_dim = int(sys.argv[sys.argv.index('--max_dim') + 1]) if '--max_dim' in sys.argv else 15000
    tt = T(L, n); B = tt.B; S = B.S; rot, ref = simetrias(B)
    info = dict(modelo='MNR', L=L, n=n, S=S, S_aux=tt.BB.S)
    if '--confere' in sys.argv:       # t comuta com rotação e reflexão; e com t(λ') (integrabilidade)
        X = np.random.default_rng(1).normal(size=(S, 2)); P = lambda perm, Y: Y[np.argsort(perm)]
        tX = tt.aplica(X)
        info['err_rot'] = float(np.abs(tt.aplica(X[rot]) - tX[rot]).max() / np.abs(tX).max())
        info['err_ref'] = float(np.abs(tt.aplica(X[ref]) - tX[ref]).max() / np.abs(tX).max())
        t2 = T(L, n, lam=0.3 * (1 - n / 2)); a = tt.aplica(t2.aplica(X)); b = t2.aplica(tt.aplica(X))
        info['err_comuta'] = float(np.abs(a - b).max() / np.abs(a).max())
    orb = -np.ones(S, np.int64); norb = 0
    for x in range(S):
        if orb[x] >= 0: continue
        fila = [x]; orb[x] = norb
        while fila:
            y = fila.pop()
            for z in (rot[y], ref[y]):
                if orb[z] < 0: orb[z] = norb; fila.append(z)
        norb += 1
    info['dim_setor'] = norb; info['mem_densa_GB_est'] = round(norb ** 2 * 8 * 4 / 2 ** 30, 2)
    if norb > max_dim: info['abortado'] = 'setor grande demais'; print(json.dumps(info)); return
    tam = np.bincount(orb, minlength=norb).astype(float); H = np.zeros((norb, norb)); bl = 64
    for c0 in range(0, norb, bl):
        cols = np.arange(c0, min(norb, c0 + bl)); X = np.zeros((S, len(cols)))
        m = (orb >= c0) & (orb < c0 + len(cols)); X[np.flatnonzero(m), orb[m] - c0] = 1 / np.sqrt(tam[orb[m]])
        Y = tt.aplica(X); Hc = np.zeros((norb, len(cols))); np.add.at(Hc, orb, Y); H[:, cols] = Hc / np.sqrt(tam)[:, None]
    ev = np.linalg.eigvals(H)
    info['lambda_max_setor'] = float(np.abs(ev).max()); info.update(estat(ev, True))
    info['tempo_s'] = round(time.time() - t0, 1); info['pico_GB'] = pico(); print(json.dumps(info), flush=True)

if __name__ == '__main__': main()
