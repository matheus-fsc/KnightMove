# A1 no controle: direções δ=(dI,db,dE) com [t(w), ∂t(w)·δ] = 0 (derivada exata, soma sobre vértices).
# Nulos esperados: 1 trivial (escala); +1 (tangente da curva integrável) nos pesos de MNR.
import sys; sys.path.insert(0, '.')
from mnr import *
def deriv(M, w, n):
    r, c, lc = M.glue_rc; G = sp.csr_matrix((n ** lc.astype(float), (r, c)), shape=(M.B.S, M.BB.S))
    Ls = [Rloc(M.BB, M.opsX[i], w[0], w[2], w[1], n) for i in range(M.L)]
    out = []
    for j in range(3):
        e = [0, 0, 0]; e[j] = 1; D = None
        for i in range(M.L):
            X = M.Emb
            for kk in range(M.L): X = (Rloc(M.BB, M.opsX[kk], e[0], e[2], e[1], n) if kk == i else Ls[kk]) @ X
            D = X if D is None else D + X
        out.append((G @ D).toarray())
    return (G @ eval_prod(Ls, M)).toarray(), out
def eval_prod(Ls, M):
    X = M.Emb
    for Lk in Ls: X = Lk @ X
    return X
for L in (8, 10):
    M = LinhaALinha(L)
    for n in (0.001, 0.5, 1.0, 2 ** 0.5):
        k = 1 - n / 2
        for nome, w in (('integrável λ=k/2', (k * k / 4, k / 2, k / 2)), ('integrável λ=0,3k', (0.3 * k * 0.7 * k, 0.7 * k, 0.3 * k)),
                        ('w_c×0,8 (não int.)', (0.8 * k * k / 4, k / 2, k / 2))):
            t, D = deriv(M, w, n); nt = np.linalg.norm(t @ t)
            A = np.array([(t @ Dj - Dj @ t).ravel() / nt for Dj in D]).T
            sv = np.linalg.svd(A, compute_uv=False)
            print('L=%2d n=%.3f %-20s sv: %s' % (L, n, nome, ' '.join('%.1e' % x for x in sv)), flush=True)
