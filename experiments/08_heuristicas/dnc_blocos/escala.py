"""escala.py — quanto custa o DnC completo em tabuleiros maiores?

Mede a FASE 1 (catálogo por bloco) e, quando cabe, a FASE 2, para:
  - 8×8 em 4 blocos 4×4 (contagem conhecida: 13 267 364 410 532, McKay 1997,
    Löbbing & Wegener 1996), a validação forte;
  - 10×10 na partição mista 6×6 + 6×4 + 4×6 + 4×4.
Os blocos vão do menor para o maior; cada medição roda em subprocesso com
teto de memória e tempo e registra se estourou.

Uso: escala.py [teto_gb] [teto_s]
Saída: data/escala.json
"""

import json
import multiprocessing as mp
import pathlib
import resource
import sys
import time

AQUI = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))

TETO_GB = float(sys.argv[1]) if len(sys.argv) > 1 else 8.0
TETO_S = float(sys.argv[2]) if len(sys.argv) > 2 else 1800.0

CASOS = {
    '8x8_4x4': (8, 8, [(0, 0, 4, 4), (0, 4, 4, 4), (4, 0, 4, 4), (4, 4, 4, 4)]),
    '10x10_misto': (10, 10, [(6, 6, 4, 4), (0, 6, 6, 4), (6, 0, 4, 6), (0, 0, 6, 6)]),
}


def _fase1(args, fila):
    import blocos as bl
    from collections import defaultdict
    n, m, partes, b = args
    resource.setrlimit(resource.RLIMIT_AS, (int(TETO_GB * (1 << 30)),) * 2)
    try:
        dono = bl.validar_particao(n, m, partes)
        vert = [v for v in range(n * m) if dono[v] == b]
        r0, c0, h, w = partes[b]
        if w > h:
            vert.sort(key=lambda v: (v % m, v // m))
        internas, x = [], defaultdict(int)
        for u, ww in bl.grafo(n, m):
            if dono[u] == b and dono[ww] == b:
                internas.append((u, ww))
            elif dono[u] == b:
                x[u] += 1
            elif dono[ww] == b:
                x[ww] += 1
        t0 = time.perf_counter()
        cat, info = bl.catalogo_bloco(vert, internas, x)
        info['t_s'] = time.perf_counter() - t0
        info['total_florestas'] = sum(cat.values())
        info['n_fronteira'] = len(info.pop('fronteira'))
        info['rss_gb'] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / (1 << 20)
        fila.put(('ok', info))
    except MemoryError:
        fila.put(('memoria', {'rss_gb': resource.getrusage(
            resource.RUSAGE_SELF).ru_maxrss / (1 << 20)}))


def _completo(args, fila):
    import blocos as bl
    n, m, partes = args
    resource.setrlimit(resource.RLIMIT_AS, (int(TETO_GB * (1 << 30)),) * 2)
    try:
        t0 = time.perf_counter()
        N, st = bl.contar(n, m, partes, verbose=True)
        fila.put(('ok', {'N': N, 't_s': time.perf_counter() - t0,
                         'fase2': st['fase2'],
                         'rss_gb': resource.getrusage(
                             resource.RUSAGE_SELF).ru_maxrss / (1 << 20)}))
    except MemoryError:
        fila.put(('memoria', {}))


def _rodar(alvo, args):
    fila = mp.Queue()
    p = mp.get_context('fork').Process(target=alvo, args=(args, fila))
    t0 = time.perf_counter()
    p.start()
    p.join(TETO_S)
    if p.is_alive():
        p.kill()
        p.join()
        return 'tempo', {'t_s': time.perf_counter() - t0}
    if fila.empty():
        return 'morreu', {'exitcode': p.exitcode}
    return fila.get()


def main():
    saida = AQUI / 'data' / 'escala.json'
    res = json.loads(saida.read_text()) if saida.exists() else {}
    res['tetos'] = {'gb': TETO_GB, 's': TETO_S}
    for nome, (n, m, partes) in CASOS.items():
        r = res.setdefault(nome, {'n': n, 'm': m, 'blocos': partes})
        r['fase1'] = []
        tudo_ok = True
        for b in range(len(partes)):
            status, info = _rodar(_fase1, (n, m, partes, b))
            info.update(status=status, bloco=partes[b])
            r['fase1'].append(info)
            print(nome, partes[b], status,
                  {k: (round(v, 2) if isinstance(v, float) else v)
                   for k, v in info.items() if k != 'bloco'}, flush=True)
            saida.write_text(json.dumps(res, indent=1, ensure_ascii=False))
            if status != 'ok':
                tudo_ok = False
                break
        if tudo_ok:
            status, info = _rodar(_completo, (n, m, partes))
            info['status'] = status
            r['completo'] = info
            print(nome, 'completo', status, info.get('N'),
                  round(info.get('t_s', 0), 1), flush=True)
            saida.write_text(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == '__main__':
    main()
