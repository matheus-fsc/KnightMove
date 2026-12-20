# espectro_lacos.py — Teste C para o modelo de laços O(n) do cavalo (base de conectividade, 0 defeitos),
# setor de momento k=0 com reflexão par (adendo). Também fornece estat() / calibração usadas pelo controle MNR.
# Uso: python3 -I espectro_lacos.py base n [--cresc] [--max_dim D]
import sys, time, json, math, resource
import numpy as np, scipy.sparse as sp
from scipy.sparse.csgraph import connected_components, breadth_first_order
from scipy.spatial import cKDTree

def pico(): return round(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2 ** 20, 2)

def estat(ev, real_mat):
    """estatística de razões complexas; se a matriz é real, só o semiplano Im>0 (os pares conjugados são espelhos)"""
    ev = ev[np.abs(ev) > 1e-9 * np.abs(ev).max()]
    o = np.argsort(np.abs(ev)); m = len(ev); ev = ev[o[int(.1 * m):int(.9 * m)]]
    escala = np.abs(ev).max(); nreal = int((np.abs(ev.imag) <= 1e-8 * escala).sum())
    if real_mat: ev = ev[ev.imag > 1e-8 * escala]
    tr = cKDTree(np.c_[ev.real, ev.imag]); d, i = tr.query(np.c_[ev.real, ev.imag], k=2)
    deg = d[:, 1] < 1e-9 * np.abs(ev).mean(); ndeg = int(deg.sum()); ev = ev[~deg]
    tr = cKDTree(np.c_[ev.real, ev.imag]); d, i = tr.query(np.c_[ev.real, ev.imag], k=3)
    z = (ev[i[:, 1]] - ev) / (ev[i[:, 2]] - ev)
    return dict(N=len(ev), reais_no_corte=nreal, degenerados_removidos=ndeg,
                z_abs=float(np.abs(z).mean()), cos_arg=float(np.cos(np.angle(z)).mean()),
                erro_cos=float(np.cos(np.angle(z)).std() / math.sqrt(len(z))))

def calibra(N=4000, seed=0):
    rng = np.random.default_rng(seed); out = {}
    A = rng.normal(size=(N, N)); out['Ginibre real'] = estat(np.linalg.eigvals(A), True)
    ev = []                                      # Poisson real: soma direta de blocos 2×2 reais independentes
    while len(ev) < N:
        a = rng.normal(size=(2, 2)); e = np.linalg.eigvals(a)
        ev.extend(e * rng.uniform(0.2, 1))       # módulos espalhados
    out['Poisson real (blocos 2x2)'] = estat(np.array(ev[:N]), True)
    return out

def carrega(base, n, pesos=(1, 1, 1, 1)):
    f = open(base + '.bin', 'rb'); nt = np.frombuffer(f.read(8), np.int64)[0]; S, h = np.frombuffer(f.read(8), np.int32)
    dt = np.dtype([('s', '<i4'), ('sp', '<i4'), ('k', 'u1', 8)]); M = None; lp = np.log(np.array(pesos, float))
    while True:
        rec = np.frombuffer(f.read(dt.itemsize * 4_000_000), dt)
        if len(rec) == 0: break
        k = rec['k'].astype(float); w = np.exp(k[:, :4] @ lp) * n ** k[:, 4]
        B = sp.csr_matrix((w, (rec['sp'].astype(np.int64), rec['s'].astype(np.int64))), shape=(S, S))  # M[novo, velho]
        M = B if M is None else M + B
    cod = np.fromfile(base + '.est', np.uint8).reshape(S, 2 * h)
    return M.tocsr(), cod, int(h)

def simetrias(cod, h):
    """mapas de estado por rotação r->r+1 e reflexão r->-r (mod h), nas duas colunas da janela"""
    ix = {c.tobytes(): i for i, c in enumerate(cod)}
    def aplica(fr):
        nova = np.empty_like(cod)
        for j in range(2):
            for r in range(h):
                c = cod[:, j * h + r]; p = c.astype(int) - 3
                pj, pr = p // h, p % h
                novo_p = np.where(c >= 3, 3 + pj * h + fr(pr), c)
                nova[:, j * h + fr(r)] = novo_p
        return np.array([ix.get(x.tobytes(), -1) for x in nova])
    return aplica(lambda r: (r + 1) % h), aplica(lambda r: (-r) % h)

def main():
    base, n = sys.argv[1], float(sys.argv[2]); t0 = time.time()
    max_dim = int(sys.argv[sys.argv.index('--max_dim') + 1]) if '--max_dim' in sys.argv else 15000
    M, cod, h = carrega(base, n); S = M.shape[0]; info = dict(base=base, n=n, h=h, S=S)
    if '--cresc' in sys.argv:
        v = np.ones(S)
        for it in range(3000):
            u = M @ v; lam = u.sum() / v.sum(); v = u / np.abs(u).max()
        info['lambda'] = float(lam); info['por_casa'] = float(lam ** (1 / h)); print(json.dumps(info)); return
    pad = M.copy(); pad.data[:] = 1
    nc, lab = connected_components(pad, directed=True, connection='strong')
    tam = np.bincount(lab); ordem = np.argsort(-tam)
    for c in ordem:
        idx = np.flatnonzero(lab == c)
        if pad[idx][:, idx].nnz > 0: break
    info.update(n_cfc=int(nc), cfc=int(len(idx)))
    sub = pad[idx][:, idx]
    order, pred = breadth_first_order(sub, 0, directed=True, return_predecessors=True)
    nivel = np.full(len(idx), -1); nivel[0] = 0
    for v in order[1:]: nivel[v] = nivel[pred[v]] + 1
    co = sub.tocoo()     # csgraph: aresta linha -> coluna; nível(filho) = nível(pai)+1; período = mdc de nível[a]+1-nível[b]
    g = int(np.gcd.reduce(np.abs(nivel[co.row] + 1 - nivel[co.col])))
    info['periodo'] = g if g else 1
    rot, ref = simetrias(cod, h)
    conj = np.zeros(S, bool); conj[idx] = True
    info['rot_preserva'] = bool(conj[rot[idx]].all()); info['ref_preserva'] = bool(conj[ref[idx]].all())
    # órbitas do grupo diedral dentro da CFC
    orb = -np.ones(S, np.int64); norb = 0
    for x in idx:
        if orb[x] >= 0: continue
        fila = [x]; orb[x] = norb
        while fila:
            y = fila.pop()
            for z in (rot[y], ref[y]):
                if orb[z] < 0: orb[z] = norb; fila.append(z)
        norb += 1
    info['dim_setor'] = int(norb); info['mem_densa_GB_est'] = round(norb ** 2 * 8 * 4 / 2 ** 30, 2)
    if norb > max_dim: info['abortado'] = 'setor grande demais'; print(json.dumps(info)); return
    tam_o = np.bincount(orb[idx], minlength=norb).astype(float)
    Ms = M[idx][:, idx].tocoo(); a = orb[idx][Ms.row]; b = orb[idx][Ms.col]
    H = sp.csr_matrix((Ms.data / np.sqrt(tam_o[a] * tam_o[b]), (a, b)), shape=(norb, norb)).toarray()
    del Ms, M, pad
    ev = np.linalg.eigvals(H)
    info['lambda_max_setor'] = float(np.abs(ev).max())
    info.update(estat(ev, True)); info['tempo_s'] = round(time.time() - t0, 1); info['pico_GB'] = pico()
    print(json.dumps(info), flush=True)

if __name__ == '__main__': main()
