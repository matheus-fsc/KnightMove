# a3_cavalo.py — teste infinitesimal de comutação (o mesmo de lin2.py) na base de CONECTIVIDADE, peso de laço n fixo.
# Parâmetros: 4 pesos de aresta (direções) + 3 pesos de vértice (casas da coluna nova com 0/1/2 arestas para trás)
# + 4 gauges diagonais (nº de casas de grau 1 e 2 em cada coluna da janela). Nulos triviais esperados: 3 (como em A1).
# Uso: python3 -I a3_cavalo.py base n [ensaios]
import sys, numpy as np
base, n = sys.argv[1], float(sys.argv[2]); ens = int(sys.argv[3]) if len(sys.argv) > 3 else 3
f = open(base + '.bin', 'rb'); nt = np.frombuffer(f.read(8), np.int64)[0]; S, h = map(int, np.frombuffer(f.read(8), np.int32))
rec = np.frombuffer(f.read(), np.dtype([('s', '<i4'), ('sp', '<i4'), ('k', 'u1', 8)]))
R = rec['sp'].copy(); C = rec['s'].copy(); K5 = rec['k'][:, :5].copy(); del rec      # M[novo, velho]: linha = novo
cod = np.fromfile(base + '.est', np.uint8).reshape(S, 2 * h)
grau = np.where(cod >= 3, 1, cod)                                                      # 0/1/2
Vc = np.stack([(grau[:, h:] == v).sum(1) for v in range(3)], 1).astype(np.uint8)       # coluna nova (j=1 do estado novo)
Gs = [(grau[:, :h] == v).sum(1).astype(float) for v in (1, 2)] + [(grau[:, h:] == v).sum(1).astype(float) for v in (1, 2)]
def mv(d, X):
    Y = np.empty_like(X)
    for j in range(X.shape[1]): Y[:, j] = np.bincount(R, weights=d * X[C, j], minlength=S)
    return Y
def feat(i):
    return K5[:, i].astype(float) if i < 4 else Vc[R, i - 4].astype(float)
rng = np.random.default_rng(11); X = rng.normal(size=(S, 3))
for trial in range(ens):
    p = np.exp(rng.normal(0, 0.4, 7)) if trial else np.ones(7)
    lw = np.log(n) * K5[:, 4].astype(float)
    for i in range(7): lw += np.log(p[i]) * feat(i)
    d = np.exp(lw); del lw
    T = lambda Y: mv(d, Y); TX = T(X); TTX = T(TX); nrm = np.linalg.norm(TTX); cols = []
    for i in range(7):
        di = d * feat(i); TiX = mv(di, X)
        cols.append((T(TiX) - mv(di, TX)).ravel() / nrm); del di
    for g in Gs:
        g = g[:, None]; cols.append((2 * T(g * TX) - T(T(g * X)) - g * TTX).ravel() / nrm)
    A = np.array(cols).T; U, sv, Vt = np.linalg.svd(A, full_matrices=False)
    print('n=%g ensaio %d  sv: %s' % (n, trial, ' '.join('%.1e' % x for x in sv)), flush=True)
