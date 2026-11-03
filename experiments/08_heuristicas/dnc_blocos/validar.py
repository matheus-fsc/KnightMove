"""validar.py — o DnC por blocos contra contagens conhecidas.

1. Contador independente (DFS de ciclo hamiltoniano a partir do vértice 0,
   sem nada em comum com blocos.py além do grafo) em retângulos pequenos.
2. 6×6 = 9862 (canônico) com várias partições, inclusive mista 4/2, que
   imita a partição 6/4 do 10×10 em escala menor.

Saída: data/validacao.json
"""

import json
import pathlib
import resource
import sys
import time

sys.setrecursionlimit(100000)
AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))

import blocos as bl


def contar_dfs(n, m):
    """Ciclos hamiltonianos não orientados, por DFS simples a partir de 0."""
    V = n * m
    viz = [[] for _ in range(V)]
    for u, w in bl.grafo(n, m):
        viz[u].append(w)
        viz[w].append(u)
    if V < 3 or not viz[0]:
        return 0
    visit = [False] * V
    visit[0] = True
    total = 0

    def dfs(v, prof):
        nonlocal total
        if prof == V:
            if 0 in viz[v]:
                total += 1
            return
        for w in viz[v]:
            if not visit[w]:
                # poda: vizinho não visitado de grau livre 0 (exceto o último)
                visit[w] = True
                dfs(w, prof + 1)
                visit[w] = False

    dfs(0, 1)
    return total // 2


def particoes_6x6():
    return {
        'inteiro': [(0, 0, 6, 6)],
        '2 faixas 3x6': [(0, 0, 3, 6), (3, 0, 3, 6)],
        '2 faixas 6x3': [(0, 0, 6, 3), (0, 3, 6, 3)],
        '3 faixas 2x6': [(0, 0, 2, 6), (2, 0, 2, 6), (4, 0, 2, 6)],
        '4 blocos 3x3': [(0, 0, 3, 3), (0, 3, 3, 3), (3, 0, 3, 3), (3, 3, 3, 3)],
        'misto 4/2': [(0, 0, 4, 4), (0, 4, 4, 2), (4, 0, 2, 4), (4, 4, 2, 2)],
        'misto 4/2 ordem trocada': [(4, 4, 2, 2), (0, 0, 4, 4), (4, 0, 2, 4), (0, 4, 4, 2)],
        '9 blocos 2x2': [(r, c, 2, 2) for r in (0, 2, 4) for c in (0, 2, 4)],
    }


def main():
    # teto de 6 GB: estoura com MemoryError em vez de travar a máquina
    resource.setrlimit(resource.RLIMIT_AS, (6 << 30, 6 << 30))
    res = {'retangulos': [], 'particoes_6x6': []}
    for n, m in [(3, 10), (3, 12), (5, 6), (4, 7), (5, 8)]:
        t0 = time.perf_counter()
        ref = contar_dfs(n, m) if n * m <= 30 else None
        t_ref = time.perf_counter() - t0
        partes = [(0, 0, n, m // 2), (0, m // 2, n, m - m // 2)]
        t0 = time.perf_counter()
        N, _ = bl.contar(n, m, partes)
        t_dnc = time.perf_counter() - t0
        N1, _ = bl.contar(n, m, [(0, 0, n, m)])
        ok = (ref is None or ref == N) and N == N1
        res['retangulos'].append({'n': n, 'm': m, 'dfs': ref, 'dnc_2_blocos': N,
                                  'bloco_unico': N1, 'ok': ok,
                                  't_dfs_s': t_ref, 't_dnc_s': t_dnc})
        print(f"{n}x{m}: dfs={ref} dnc={N} bloco_unico={N1} "
              f"{'OK' if ok else 'DIVERGE'} ({t_dnc:.2f}s)", flush=True)

    for nome, partes in particoes_6x6().items():
        t0 = time.perf_counter()
        N, st = bl.contar(6, 6, partes)
        dt = time.perf_counter() - t0
        pico2 = max((x['estados'] for x in st['fase2']), default=0)
        assin = [x['assinaturas'] for x in st['fase1']]
        res['particoes_6x6'].append({'particao': nome, 'blocos': partes, 'N': N,
                                     'ok': N == 9862, 't_s': dt,
                                     'assinaturas_por_bloco': assin,
                                     'pico_estados_fase2': pico2})
        print(f"6x6 {nome:26s}: N={N} {'OK' if N == 9862 else 'DIVERGE'} "
              f"assinaturas={assin} pico_fase2={pico2} ({dt:.2f}s)", flush=True)

    (AQUI / 'data').mkdir(exist_ok=True)
    (AQUI / 'data' / 'validacao.json').write_text(
        json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == '__main__':
    main()
