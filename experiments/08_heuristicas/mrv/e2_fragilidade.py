"""e2_fragilidade.py — itens 4 e 5: fragilidade ao seed no 18×18 e 24×24.

Protocolo da Tabela 12 (paper complete_v3, tab:scaling): K = 20 tours,
timeout de 60 s por semente. Aqui com sementes 0..49 (as 15 primeiras
reproduzem o tamanho de amostra da nuvem).

Cada execução roda num processo próprio, preso a um núcleo P, com timeout
por setitimer. Reporta taxa de timeout com IC de Wilson 95%, mediana e pior
caso (entre os que terminaram) e as fixações até o fim ou até o timeout.

Uso: e2_fragilidade.py [motor ...]   motor ∈ {core, numba} (padrão: core)
Saída: data/e2_fragilidade_<motor>.json
"""

# --- bootstrap: torna core/ importavel a partir de qualquer subpasta ---
import sys as _sys, pathlib as _pathlib
for _anc in _pathlib.Path(__file__).resolve().parents:
    if (_anc / "core").is_dir() and (_anc / "pyproject.toml").exists():
        _sys.path.insert(0, str(_anc / "core"))
        break
# --- fim do bootstrap ---
_sys.path.insert(0, str(_anc / "solvers"))
_sys.path.insert(0, str(_pathlib.Path(__file__).resolve().parent))

import json
import math
import multiprocessing as mp
import os
import signal
import time
from statistics import median

K = 20
TIMEOUT_S = 60.0
SEMENTES = list(range(50))
NS = (18, 24)
NUCLEOS = [0, 2, 8, 10]   # um hyperthread por núcleo P (i7-13620H); 4 e 6 ficam para o e4
DATA = _pathlib.Path(__file__).resolve().parent / 'data'


class Estouro(Exception):
    pass


def _init(fila):
    os.sched_setaffinity(0, {fila.get()})


def _uma(args):
    motor, var, n, semente = args
    import variantes as va
    import knight_tours as kt
    if motor == 'core':
        mod, rodar = kt, lambda: kt.knight_tours(n, K, seed=semente)
    elif motor == 'hibrida':
        import knight_tours_hybrid as kth
        mod, rodar = kth, lambda: kth.knight_tours(n, K, seed=semente)[0]
    else:
        from knight_tours_optimized import core_numba as ktn
        ktn.knight_tours_numba(6, 2, seed=0)  # JIT fora do relógio
        mod, rodar = ktn, lambda: ktn.knight_tours_numba(n, K, seed=semente)

    def _h(sig, frame):
        raise Estouro()
    signal.signal(signal.SIGALRM, _h)

    with va.trocar(mod, var) as c:
        t0 = time.perf_counter()
        signal.setitimer(signal.ITIMER_REAL, TIMEOUT_S)
        try:
            tours = rodar()
            signal.setitimer(signal.ITIMER_REAL, 0)
            dt = time.perf_counter() - t0
            ok = len(tours) == K and all(kt.verify_tour(t, n) for t in tours)
            ntours = len(tours)
        except Estouro:
            dt, ok, ntours = None, False, None
    return {'motor': motor, 'variante': var, 'n': n, 'semente': semente,
            't_s': dt, 'timeout': dt is None, 'valido': ok,
            'tours': ntours, 'fixacoes': c.fixacoes}


def wilson(k, n, z=1.96):
    if n == 0:
        return (None, None)
    p = k / n
    den = 1 + z * z / n
    centro = (p + z * z / (2 * n)) / den
    meia = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return (max(0.0, centro - meia), min(1.0, centro + meia))


def resumir(linhas, sementes):
    sel = [r for r in linhas if r['semente'] in sementes]
    to = sum(r['timeout'] for r in sel)
    ts = [r['t_s'] for r in sel if not r['timeout']]
    lo, hi = wilson(to, len(sel))
    return {'n_sementes': len(sel), 'timeouts': to,
            'taxa': to / len(sel), 'ic95_wilson': [lo, hi],
            'mediana_s': median(ts) if ts else None,
            'pior_s': max(ts) if ts else None,
            'sementes_timeout': [r['semente'] for r in sel if r['timeout']],
            'todos_validos': all(r['valido'] for r in sel if not r['timeout'])}


def main():
    from ambiente import ambiente
    import variantes as va
    motores = _sys.argv[1:] or ['core']
    for motor in motores:
        tarefas = [(motor, var, n, s) for n in NS
                   for var in (va.ATUAL, va.MRV) for s in SEMENTES]
        fila = mp.Queue()
        for c in NUCLEOS:
            fila.put(c)
        t0 = time.time()
        with mp.get_context('fork').Pool(len(NUCLEOS), initializer=_init,
                                         initargs=(fila,)) as pool:
            linhas = []
            for r in pool.imap_unordered(_uma, tarefas):
                linhas.append(r)
                t = 'TIMEOUT' if r['timeout'] else f"{r['t_s']:.3f}s"
                print(f"{motor} {r['variante']:5s} n={r['n']} "
                      f"s={r['semente']:2d} {t} fix={r['fixacoes']}",
                      flush=True)
        resumo = {}
        for n in NS:
            for var in (va.ATUAL, va.MRV):
                ls = [r for r in linhas if r['n'] == n and r['variante'] == var]
                resumo[f'{n}_{var}'] = {
                    'todas_50': resumir(ls, set(SEMENTES)),
                    'primeiras_15': resumir(ls, set(range(15))),
                }
                print(n, var, resumo[f'{n}_{var}']['todas_50'])
        DATA.mkdir(exist_ok=True)
        saida = DATA / f'e2_fragilidade_{motor}.json'
        saida.write_text(json.dumps(
            {'ambiente': ambiente(), 'K': K, 'timeout_s': TIMEOUT_S,
             'nucleos': NUCLEOS, 'parede_s': time.time() - t0,
             'resumo': resumo,
             'linhas': sorted(linhas, key=lambda r: (r['n'], r['variante'],
                                                     r['semente']))},
            indent=1, ensure_ascii=False))
        print(f'-> {saida}')


if __name__ == '__main__':
    main()
