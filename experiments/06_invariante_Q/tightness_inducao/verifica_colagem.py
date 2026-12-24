"""Lema 1 de prova_passo.md, ponta a ponta: para cada um dos 4 sub-tabuleiros de canto
X in {A,B,C,D} (lado m=n-6), todo passeio t de X vira um passeio do n x n
  g(t) = t + sigma(T_L) + {e, q, ax, by}     (sigma = simetria do tabuleiro que leva A em X)
e g(t)+g(t') = t+t'. Usa o T_L uniforme de certificado_L.json (verifica_L.py).
"""
import sys, os, random, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib_passo import E, adj, box, ham
from verifica_L import des, monta, tour_req


def sims(n):
    f = n - 1
    return [lambda v: v, lambda v: (v[0], f - v[1]), lambda v: (f - v[0], v[1]),
            lambda v: (f - v[0], f - v[1])]          # A, B, C, D


if __name__ == "__main__":
    t0 = time.time()
    C = des(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "certificado_L.json"))))
    rng = random.Random(3)
    for n in (16, 18, 20, 22, 24):
        m = n - 6
        TL, q = monta(m, C)
        a, b, x, y = (0, m - 1), (2, m - 2), (1, m + 1), (3, m)
        e = E(a, b)
        assert q == E(y, x) and adj(a, x) and adj(b, y)
        full = box(0, n, 0, n); ok = True; dif = True
        ts = [tour_req(box(0, m, 0, m), [e], rng) for _ in range(4)]
        for s in sims(n):
            S = lambda Es: {frozenset(map(s, z)) for z in Es}
            gl = [S(t) ^ S(TL) ^ S({e, q, E(a, x), E(b, y)}) for t in ts]
            ok &= all(ham(full, g) for g in gl)
            dif &= all((gl[0] ^ g) == S(ts[0] ^ t) for g, t in zip(gl, ts))
        print("n=%d: colados hamiltonianos nos 4 cantos: %s; diferencas preservadas: %s" % (n, ok, dif), flush=True)
    print("tempo %.1fs" % (time.time() - t0))
