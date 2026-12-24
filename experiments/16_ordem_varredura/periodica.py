"""Busca de ordens PERIODICAS para faixas h x L (a mesma receita em toda coluna).
Familia: vertice (r, c) tem chave (c + s[r], p[r]) com s[r] in DEGRAUS = {0, 1, 2} (degrau da frente de varredura) e
p uma permutacao das linhas (ordem dentro da coluna); regra das arestas: 'tras' (cada vertice novo decide
suas arestas para tras) ou 'frente' (cada vertice decide suas arestas para a frente, como o tmE).
Custo barato: soma de 3^largura (largura de fronteira de vertices) nos passos do meio da faixa.
uso: python periodica.py h [L] [n_top]  -> imprime e grava periodica_h{h}.json com os melhores
"""
import itertools, json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ordens as O

AQUI = os.path.dirname(os.path.abspath(__file__))
DEGRAUS = (0, 1, 2)


def ordem_v(h, L, s, p):
    vs = [(c + s[r], p[r], O.vid(h, r, c)) for c in range(L) for r in range(h)]
    return [v for _, _, v in sorted(vs)]


class Avaliador:
    def __init__(self, h, L):
        self.h, self.L, self.N = h, L, h * L
        E = np.array(O.arestas(h, L))
        self.a, self.b = E[:, 0], E[:, 1]
        self.M = len(E)

    def perfil(self, ordem, regra):
        pos = np.empty(self.N, dtype=np.int64)
        pos[np.array(ordem)] = np.arange(self.N)
        pa, pb = pos[self.a], pos[self.b]
        mx, mn = np.maximum(pa, pb), np.minimum(pa, pb)
        key = mx * self.N + mn if regra == 'tras' else mn * self.N + mx
        idx = np.argsort(key, kind='stable')
        A, B = self.a[idx], self.b[idx]
        t = np.arange(self.M)
        first = np.full(self.N, self.M, dtype=np.int64); last = np.full(self.N, -1, dtype=np.int64)
        np.minimum.at(first, A, t); np.minimum.at(first, B, t)
        np.maximum.at(last, A, t); np.maximum.at(last, B, t)
        d = np.zeros(self.M + 1, dtype=np.int64)
        np.add.at(d, first, 1); np.add.at(d, last, -1)
        w = np.cumsum(d)[:self.M]
        return w, [(int(x), int(y)) for x, y in zip(A, B)]

    def custo(self, ordem, regra, ini=0.4, fim=0.7):
        w, _ = self.perfil(ordem, regra)
        j = w[int(ini * self.M):int(fim * self.M)]
        return int(j.max()), float((3.0 ** j).sum())


def busca(h, L=10, ntop=12):
    av = Avaliador(h, L)
    res = []
    perms = list(itertools.permutations(range(h)))
    for s in itertools.product(DEGRAUS, repeat=h):
        if min(s) != 0:   # deslocamento global nao muda a ordem
            continue
        for p in perms:
            o = ordem_v(h, L, s, p)
            for regra in ('tras', 'frente'):
                mx, sm = av.custo(o, regra)
                res.append((sm, mx, s, p, regra))
    res.sort()
    # remove reflexoes r -> h-1-r (mesma ordem espelhada)
    vistos, uniq = set(), []
    for x in res:
        sm, mx, s_, p_, regra = x
        ref = (tuple(reversed(s_)), tuple(reversed(p_)), regra)
        if ref in vistos:
            continue
        vistos.add((tuple(s_), tuple(p_), regra))
        uniq.append(x)
        if len(uniq) >= ntop:
            break
    return uniq, len(res)


if __name__ == '__main__':
    h = int(sys.argv[1]); L = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    ntop = int(sys.argv[3]) if len(sys.argv) > 3 else 12
    top, n = busca(h, L, ntop)
    # referencias
    av = Avaliador(h, L)
    ref = {'coluna tras (p=id, s=0)': av.custo(ordem_v(h, L, (0,) * h, tuple(range(h))), 'tras'),
           'coluna frente (p=id, s=0)': av.custo(ordem_v(h, L, (0,) * h, tuple(range(h))), 'frente')}
    print(f"h={h} L={L}: {n} candidatos; referencias {ref}")
    for sm, mx, s, p, regra in top:
        print(f"  soma3^w={sm:.3g} maxw={mx} s={s} p={p} regra={regra}")
    json.dump({'h': h, 'L': L, 'n_candidatos': n, 'referencias': ref,
               'top': [{'soma_3w': sm, 'largura_max': mx, 's': list(s), 'p': list(p), 'regra': regra}
                       for sm, mx, s, p, regra in top]},
              open(os.path.join(AQUI, f'periodica_h{h}.json'), 'w'), indent=1)
