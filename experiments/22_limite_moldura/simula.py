"""Colagem de verdade: passeio sorteado em cada peca, fusoes da arvore BFS, e
checagem de que o resultado e um ciclo hamiltoniano do grafo do cavalo n x n.
uso: simula.py h L n1 n2 [repeticoes]"""
import os, sys, subprocess, random, json
from construcao import constroi
from moldura import fusoes, arvore, arestas_canto, norm
EXE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'passeio')  # gcc -O3 -o passeio passeio.c
_pool = {}


def passeios(hh, ww, k):
    chave = (hh, ww)
    if chave not in _pool:
        _pool[chave] = []
    while len(_pool[chave]) < k:
        s = len(_pool[chave]) + 1
        out = subprocess.run([EXE, str(hh), str(ww), str(s)], capture_output=True, text=True, timeout=120).stdout.split()
        p = [int(x) for x in out]
        assert len(p) == hh * ww
        _pool[chave].append([((p[i] // ww, p[i] % ww), (p[(i + 1) % len(p)] // ww, p[(i + 1) % len(p)] % ww)) for i in range(len(p))])
    return _pool[chave]


def verifica_ciclo(n, E):
    deg = {}
    adj = {}
    for (a, b) in E:
        d = (abs(a[0] - b[0]), abs(a[1] - b[1]))
        if d not in ((1, 2), (2, 1)):
            return 'aresta nao-cavalo'
        for x, y in ((a, b), (b, a)):
            adj.setdefault(x, []).append(y)
    if len(adj) != n * n or any(len(v) != 2 for v in adj.values()):
        return 'grau'
    start = (0, 0); prev = None; cur = start; cnt = 0
    while True:
        nx = adj[cur][0] if adj[cur][0] != prev else adj[cur][1]
        prev, cur = cur, nx
        cnt += 1
        if cur == start:
            break
    return 'ok' if cnt == n * n else f'subciclo {cnt}'


def roda(n, h, L, rng, K=12):
    R, bl = constroi(n, h, L)
    F = fusoes(R)
    ordem, con, dist, _ = arvore(len(R), F)
    assert con and dist
    E = set()
    for (r0, r1, c0, c1) in R:
        t = rng.choice(passeios(r1 - r0, c1 - c0, K))
        ed = {norm(((a[0] + r0, a[1] + c0), (b[0] + r0, b[1] + c0))) for a, b in t}
        for e in arestas_canto((r0, r1, c0, c1)):
            assert norm(e) in ed, 'aresta de canto ausente?!'
        E |= ed
    for (_, _, f) in ordem:
        i, j, ne, nb, a1, a2, b1, b2 = f
        assert ne in E and nb in E, 'porta ja removida'
        E.remove(ne); E.remove(nb)
        E.add(norm((a1, b1))); E.add(norm((a2, b2)))
    return verifica_ciclo(n, E), len(R), len(bl)


if __name__ == '__main__':
    h, L, n1, n2 = map(int, sys.argv[1:5])
    rep = int(sys.argv[5]) if len(sys.argv) > 5 else 3
    rng = random.Random(2026)
    res = {}
    for n in range(n1, n2 + 1, 2):
        for _ in range(rep):
            try:
                r, np_, nb = roda(n, h, L, rng)
            except AssertionError as e:
                r = "construcao indefinida"
            res[r] = res.get(r, 0) + 1
            if r != 'ok':
                print('FALHA', n, r)
    print(f'h={h} L={L} n={n1}..{n2} rep={rep}: {res}')
