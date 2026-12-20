# asep.py — controle integrável COM espectro complexo para o Teste C: ASEP no anel (Bethe ansatz) e, como controle
# não integrável, ASEP com saltos de segundos vizinhos. Mesma estatística do espectro.py (setor de momento k,
# corte de 10% nas bordas, degenerescências exatas removidas, razão complexa z).
# Uso: python3 -I asep.py L N k p q [p2 q2]
import sys, math, itertools, json, time
import numpy as np
from scipy.spatial import cKDTree
L, N, k = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]); p, q = float(sys.argv[4]), float(sys.argv[5])
p2, q2 = (float(sys.argv[6]), float(sys.argv[7])) if len(sys.argv) > 7 else (0.0, 0.0)
t0 = time.time()
estados = [sum(1 << i for i in c) for c in itertools.combinations(range(L), N)]
rot = lambda x, t: ((x << t) | (x >> (L - t))) & ((1 << L) - 1)
reps, orb_of = {}, {}
for x in estados:
    o = [x]; y = rot(x, 1)
    while y != x: o.append(y); y = rot(y, 1)
    r = min(o)
    if r not in reps:                       # órbita começando NO representante: o[j] = R^j r
        oo = [r]; y = rot(r, 1)
        while y != r: oo.append(y); y = rot(y, 1)
        reps[r] = oo
    orb_of[x] = (r, o.index(x) if False else None)
# base do setor k: |r,k> = Σ_j e^{-2πikj/L} R^j r / sqrt(o)
cols = [r for r, o in reps.items() if (k * len(o)) % L == 0]
ind = {r: i for i, r in enumerate(cols)}
pos_in_orb = {}
for r, o in reps.items():
    for j, y in enumerate(o): pos_in_orb[y] = (r, j)
n = len(cols); H = np.zeros((n, n), complex)
saltos = [(1, p), (-1, q), (2, p2), (-2, q2)]
def aplica(x):            # W x = Σ taxas (x -> y) - (Σ taxas) x
    out = []; tot = 0.0
    for i in range(L):
        if not (x >> i) & 1: continue
        for d, taxa in saltos:
            if taxa == 0: continue
            j = (i + d) % L
            if (x >> j) & 1: continue
            if abs(d) == 2 and (x >> ((i + d // 2) % L)) & 1 and False: pass
            out.append((x ^ (1 << i) ^ (1 << j), taxa)); tot += taxa
    return out, tot
for b in cols:
    ob = reps[b]; nb = len(ob)
    # H|b,k> = Σ_j c_j R^j (W b), usando W comuta com R
    out, tot = aplica(b)
    H[ind[b], ind[b]] -= tot
    for y, taxa in out:
        r, j = pos_in_orb[y]
        if r not in ind: continue
        na = len(reps[r])
        H[ind[r], ind[b]] += taxa * np.exp(2j * np.pi * k * j / L) * math.sqrt(nb / na)
ev = np.linalg.eigvals(H)
a = np.abs(ev); o = np.argsort(a); m = len(ev); ev = ev[o[int(.1 * m):int(.9 * m)]]
tr = cKDTree(np.c_[ev.real, ev.imag]); d, ii = tr.query(np.c_[ev.real, ev.imag], k=2)
deg = d[:, 1] < 1e-9 * np.abs(ev).mean(); ev = ev[~deg]
tr = cKDTree(np.c_[ev.real, ev.imag]); d, ii = tr.query(np.c_[ev.real, ev.imag], k=3)
z = (ev[ii[:, 1]] - ev) / (ev[ii[:, 2]] - ev)
print(json.dumps(dict(modelo='ASEP' + ('+2os vizinhos' if p2 or q2 else ''), L=L, N=N, k=k, p=p, q=q, p2=p2, q2=q2,
      dim_setor=n, N_usados=len(ev), degenerados=int(deg.sum()), z_abs=float(np.abs(z).mean()),
      cos_arg=float(np.cos(np.angle(z)).mean()), imag_rel=float(np.abs(ev.imag).max() / np.abs(ev).max()),
      tempo_s=round(time.time() - t0, 1))))
