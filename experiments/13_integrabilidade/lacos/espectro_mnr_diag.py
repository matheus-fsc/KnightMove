# espectro_mnr_diag.py — item 2 ("teste de direção"): mesmo modelo de MNR, MESMOS pesos integráveis
# (Ř(λ) = (k−λ) Id + λ E + λ(k−λ) P, λ = k/2, k = 1 − n/2), mas pela matriz DIAGONAL (rede a 45°)
# T = Π_{i ímpar} Ř_i · Π_{i par} Ř_i, que NÃO pertence à família comutante (teste_mnr_comuta.log).
# Mesmo pipeline: 0 defeitos, momento 0 (translação por 2), reflexão par (i -> 1−i), estat().
# Uso: python3 -I espectro_mnr_diag.py L n [--max_dim D]
import sys, time, json
import numpy as np, scipy.sparse as sp
sys.path.insert(0, '.')
from espectro_lacos import estat, pico
from espectro_mnr import BaseV, R

def main():
    L, n = int(sys.argv[1]), float(sys.argv[2]); t0 = time.time(); k = 1 - n / 2; lam = k / 2
    max_dim = int(sys.argv[sys.argv.index('--max_dim') + 1]) if '--max_dim' in sys.argv else 15000
    B = BaseV(L); S = B.S
    Rs = [R(B, B.ops(i, (i + 1) % L), k - lam, lam, lam * (k - lam), n) for i in range(L)]
    def aplica(X):                    # sem formar o produto (o produto esparso enche: OOM em L=14)
        for i in list(range(0, L, 2)) + list(range(1, L, 2)): X = Rs[i] @ X
        return X
    class _M:
        def __matmul__(self, X): return aplica(X)
    M = _M(); st = B.st
    rot = np.empty_like(st); ref = np.empty_like(st)
    for i in range(L):
        rot[:, (i + 2) % L] = (st[:, i] + 2) % L; ref[:, (1 - i) % L] = (1 - st[:, i]) % L
    rot = B.busca(rot); ref = B.busca(ref)
    info = dict(modelo='MNR diagonal (não comutante)', L=L, n=n, S=S)
    X = np.random.default_rng(1).normal(size=(S, 2)); MX = M @ X
    info['err_rot'] = float(np.abs(M @ X[rot] - MX[rot]).max() / np.abs(MX).max())
    info['err_ref'] = float(np.abs(M @ X[ref] - MX[ref]).max() / np.abs(MX).max())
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
    tam = np.bincount(orb, minlength=norb).astype(float); H = np.zeros((norb, norb)); bl = 256
    for c0 in range(0, norb, bl):
        cols = np.arange(c0, min(norb, c0 + bl)); X = np.zeros((S, len(cols)))
        m = (orb >= c0) & (orb < c0 + len(cols)); X[np.flatnonzero(m), orb[m] - c0] = 1 / np.sqrt(tam[orb[m]])
        Y = aplica(X); Hc = np.zeros((norb, len(cols))); np.add.at(Hc, orb, Y); H[:, cols] = Hc / np.sqrt(tam)[:, None]
    ev = np.linalg.eigvals(H)
    info['lambda_max_setor'] = float(np.abs(ev).max()); info.update(estat(ev, True))
    info['tempo_s'] = round(time.time() - t0, 1); info['pico_GB'] = pico(); print(json.dumps(info), flush=True)

if __name__ == '__main__': main()
