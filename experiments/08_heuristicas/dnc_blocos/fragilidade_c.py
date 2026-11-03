"""fragilidade_c.py — protocolo da Tabela 12 nos binários C: bt vs dnc, ± poda.

K = 20 tours, timeout de 60 s, sementes 0..49, um processo por execução,
preso a um núcleo P. Taxa de timeout com IC de Wilson 95%, mediana e pior
caso entre os que terminaram.

Uso: fragilidade_c.py [n ...]      (padrão: 18 24 30 40)
Saída: data/fragilidade_c.json
"""

import json
import math
import pathlib
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from queue import Queue
from statistics import median

AQUI = pathlib.Path(__file__).resolve().parent
BIN = AQUI / 'c2008' / 'gerador'
K = 20
TIMEOUT = 60.0
SEMENTES = range(50)
NUCLEOS = [0, 2, 4, 6, 8, 10]
CONFIGS = [('bt', []), ('bt', ['poda']), ('dnc', ['6,4']), ('dnc', ['6,4', 'poda'])]


def wilson(k, n, z=1.96):
    p = k / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return [max(0.0, c - h), min(1.0, c + h)]


def main():
    ns = [int(x) for x in sys.argv[1:]] or [18, 24, 30, 40, 50]
    nucleos = Queue()
    for c in NUCLEOS:
        nucleos.put(c)

    def rodar(tarefa):
        n, modo, extra, s = tarefa
        c = nucleos.get()
        try:
            cmd = ['taskset', '-c', str(c), str(BIN), str(n), str(K), str(s),
                   str(TIMEOUT), modo] + extra
            out = subprocess.run(cmd, capture_output=True, text=True,
                                 timeout=TIMEOUT + 30).stdout
        finally:
            nucleos.put(c)
        d = dict(kv.split('=', 1) for kv in out.split() if '=' in kv)
        return {'n': n, 'config': modo + ('+' + '+'.join(extra) if extra else ''),
                'semente': s, 'tours': int(d['tours']), 't_s': float(d['t']),
                'timeout': d['timeout'] == '1' or int(d['tours']) < K,
                'nos': int(d['nos']), 'podas': int(d['podas'])}

    tarefas = [(n, m, e, s) for n in ns for (m, e) in CONFIGS for s in SEMENTES]
    t0 = time.time()
    linhas = []
    with ThreadPoolExecutor(len(NUCLEOS)) as ex:
        for r in ex.map(rodar, tarefas):
            linhas.append(r)
            if r['timeout']:
                print(f"TIMEOUT n={r['n']} {r['config']} s={r['semente']}", flush=True)

    resumo = {}
    for n in ns:
        for m, e in CONFIGS:
            cfg = m + ('+' + '+'.join(e) if e else '')
            ls = [r for r in linhas if r['n'] == n and r['config'] == cfg]
            to = sum(r['timeout'] for r in ls)
            ts = [r['t_s'] for r in ls if not r['timeout']]
            resumo[f'{n}_{cfg}'] = {
                'timeouts': to, 'n_sementes': len(ls), 'ic95': wilson(to, len(ls)),
                'mediana_s': median(ts) if ts else None,
                'pior_s': max(ts) if ts else None,
                'podas_total': sum(r['podas'] for r in ls)}
            print(n, cfg, {k: (round(v, 4) if isinstance(v, float) else v)
                           for k, v in resumo[f'{n}_{cfg}'].items()}, flush=True)
    (AQUI / 'data').mkdir(exist_ok=True)
    (AQUI / 'data' / 'fragilidade_c.json').write_text(json.dumps(
        {'K': K, 'timeout_s': TIMEOUT, 'parede_s': time.time() - t0,
         'resumo': resumo, 'linhas': linhas}, indent=1))


if __name__ == '__main__':
    main()
