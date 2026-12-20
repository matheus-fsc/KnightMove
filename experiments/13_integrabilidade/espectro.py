# espectro.py — Teste C: estatística de espaçamentos complexos (Sá–Ribeiro–Prosen, PRX 10, 021019, 2020)
# da matriz de transferência de 2-fatores num cilindro, num único setor de simetria.
# Uso: python3 -I espectro.py arquivo.bin h P k [pesos por direção separados por vírgula]
#   arquivo.bin: saída de gen_cil.c;  P: colunas na janela (cavalo 2, quadrada/rei 1);  k: momento.
# Passos (mesmo código para cavalo e controles):
#   1. T esparsa (S×S), peso = Π w_dir^cnt.
#   2. Componente fortemente conexa (CFC) maior: remove estados transientes e separa conservações diagonais
#      (qualquer função dos estados preservada por T aparece como CFCs distintas).
#   3. Período d da CFC: se d>1, usa T^d numa classe cíclica (senão o espectro tem cópias giradas por e^{2πi/d}).
#   4. Rotação das linhas do cilindro: menor passo t que preserva a classe; setor de momento k (base V ortonormal,
#      H_k = V^H T V). Para 2k ≢ 0 mod L não há reflexão residual no setor.
#   5. Autovalores densos; descarta |λ| < 1e-9 max, 10% maiores e 10% menores em módulo, e degenerescências exatas.
#   6. z = (λ_NN − λ)/(λ_NNN − λ); reporta ⟨|z|⟩, ⟨cos arg z⟩ e N. Espectro real -> razão r de Oganesyan–Huse.
import sys, time, math, json, resource, os
import numpy as np, scipy.sparse as sp
from scipy.sparse.csgraph import connected_components, breadth_first_order
from scipy.spatial import cKDTree

arq, h, P, k = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
t0 = time.time()
with open(arq, 'rb') as f:
    nb = int(np.frombuffer(f.read(8), np.int64)[0]); ndir = int(np.frombuffer(f.read(4), np.int32)[0])
    rec = np.frombuffer(f.read(), np.dtype([('s', '<i4'), ('sp', '<i4'), ('k', 'u1', 8)]), count=nb)
pesos = np.array([float(x) for x in sys.argv[5].split(',')]) if len(sys.argv) > 5 else np.ones(ndir)
S = 3 ** (P * h)
K = rec['k'][:, :ndir].astype(float)
w = np.exp(K @ np.log(pesos))
TWIST = os.environ.get('TWIST')        # controle integrável complexo: 6-vértices com torção φ (só rede quadrada, h par)
ij = (rec['s'].astype(np.int64), rec['sp'].astype(np.int64))
if TWIST:
    # torção φ distribuída: fase e^{±iφ/h} por seta vertical; no mapa bipartido 2-fator ↔ 6-vértices a seta de uma
    # aresta vertical depende da paridade de (coluna + linha) e da presença da aresta. Por coluna o fator é
    # exp(2iα s_c (Pe − Po)), α = φ/h, s_c = ±1 alternando; usamos M = T(+)·T(−) (duas colunas).
    alfa = float(TWIST) / h; dP = rec['k'][:, 6].astype(float) - rec['k'][:, 7].astype(float)
    fz = np.exp(2 * alfa * dP) if os.environ.get('TWIST_IMAG') else np.exp(2j * alfa * dP)   # torção imaginária: e^{±α} real
    Tp = sp.csr_matrix((w * fz, ij), shape=(S, S)); Tm = sp.csr_matrix((w * np.conj(fz), ij), shape=(S, S))
    T = (Tp @ Tm).tocsr(); T.sum_duplicates(); T.eliminate_zeros()
else:
    T = sp.csr_matrix((w, ij), shape=(S, S)); T.sum_duplicates()
del rec, K, w

# 2. CFC
Tpad = T.copy(); Tpad.data = np.ones(len(Tpad.data))
nc, lab = connected_components(Tpad, directed=True, connection='strong')
tam = np.bincount(lab)
# só CFCs com aresta interna
ordem = np.argsort(-tam)
for c in ordem:
    idx = np.nonzero(lab == c)[0]
    sub = T[idx][:, idx]
    if sub.nnz > 0: break
subpad = Tpad[idx][:, idx]
info = dict(S=S, n_cfc=int(nc), cfc=len(idx), cfc_seguinte=int(tam[ordem[1]]) if nc > 1 else 0)
# 3. período
order, pred = breadth_first_order(subpad, 0, directed=True, return_predecessors=True)
lvl = -np.ones(len(idx), np.int64); lvl[0] = 0
for v in order[1:]: lvl[v] = lvl[pred[v]] + 1
co = subpad.tocoo(); g = 0
for a, b in zip(co.row, co.col): g = math.gcd(g, int(lvl[a] + 1 - lvl[b]))
d = abs(g) if g else 1
info['periodo'] = d
if d > 1:
    cls = np.nonzero(lvl % d == 0)[0]
    A = sub
    for _ in range(d - 1): A = A @ sub
    sub = A[cls][:, cls]; idx = idx[cls]
info['dim_classe'] = len(idx)

# 4. rotação
pot = 3 ** np.arange(P * h)
def rot(x, t):
    D = (x[:, None] // pot) % 3
    D = D.reshape(len(x), P, h)
    D = np.roll(D, t, axis=2).reshape(len(x), P * h)
    return D @ pot
conj = set(idx.tolist())
passos = range(2, h + 1, 2) if TWIST else range(1, h + 1)   # com torção só a rotação por 2 linhas é simetria
tpasso = next(t for t in passos if t == h or set(rot(idx, t).tolist()) == conj)
L = h // math.gcd(h, tpasso) if tpasso < h else 1
pos = {s: i for i, s in enumerate(idx.tolist())}
# órbitas sob R = rotação por tpasso
imgs = [idx]
for j in range(1, L): imgs.append(rot(idx, j * tpasso))
imgs = np.array(imgs)                         # L × n
rep = imgs.min(axis=0)                         # representante = menor estado da órbita
reps, rep_id = np.unique(rep, return_inverse=True)
# coluna de V para cada representante cujo momento k é compatível com a órbita
cols_r, cols_c, vals = [], [], []
ncol = 0
fase = np.exp(-2j * np.pi * k / L) if L > 1 else 1.0
for ri, r in enumerate(reps):
    orb = [int(r)]
    x = np.array([r])
    for j in range(1, L):
        y = int(rot(x, j * tpasso)[0])
        if y == int(r): break
        orb.append(y)
    o = len(orb)
    if L > 1 and (k * o) % L != 0: continue
    # |r,k> = Σ_{j<o} e^{-2πi k j/L} R^j |r> (normalizado); o divide L
    v = np.array([fase ** j for j in range(o)]) / math.sqrt(o)
    for j, s in enumerate(orb):
        cols_r.append(pos[s]); cols_c.append(ncol); vals.append(v[j])
    ncol += 1
V = sp.csr_matrix((vals, (cols_r, cols_c)), shape=(len(idx), ncol))
Hk = (V.conj().T @ (sub.T.astype(complex) @ V)).toarray()      # operador v -> T^T v no setor
info.update(passo_rotacao=tpasso, L=L, k=k, dim_setor=ncol)
# conferência: V^H V = I e comutação (erro de setor)
err_orto = abs((V.conj().T @ V - sp.identity(ncol)).toarray()).max()
info['err_orto'] = float(err_orto)

# 5. autovalores
ev = np.linalg.eigvals(Hk)
a = np.abs(ev); mx = a.max()
ev = ev[a > 1e-9 * mx]
ordem = np.argsort(np.abs(ev)); n = len(ev)
ev = ev[ordem[int(0.1 * n): int(0.9 * n)]]
# degenerescências exatas
tr = cKDTree(np.c_[ev.real, ev.imag])
dd, ii = tr.query(np.c_[ev.real, ev.imag], k=2)
esc = np.abs(ev).mean()
deg = dd[:, 1] < 1e-9 * esc
info['degenerados_removidos'] = int(deg.sum())
ev = ev[~deg]
imag_rel = np.abs(ev.imag).max() / np.abs(ev).max()
info['N'] = len(ev); info['imag_rel_max'] = float(imag_rel)
# 6. razões
if imag_rel < 1e-8:
    x = np.sort(ev.real); s_ = np.diff(x); r = np.minimum(s_[1:], s_[:-1]) / np.maximum(s_[1:], s_[:-1])
    info.update(tipo='real', r_medio=float(r.mean()))
else:
    tr = cKDTree(np.c_[ev.real, ev.imag]); dd, ii = tr.query(np.c_[ev.real, ev.imag], k=3)
    z = (ev[ii[:, 1]] - ev) / (ev[ii[:, 2]] - ev)
    info.update(tipo='complexo', z_abs=float(np.abs(z).mean()), cos_arg=float(np.cos(np.angle(z)).mean()))
info['twist'] = TWIST; info['twist_imag'] = bool(os.environ.get('TWIST_IMAG'))
info['tempo_s'] = round(time.time() - t0, 1)
info['pico_GB'] = round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1e6, 2)
info['arquivo'] = arq; info['pesos'] = pesos.tolist()
print(json.dumps(info))
