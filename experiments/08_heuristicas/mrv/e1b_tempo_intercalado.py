"""e1b_tempo_intercalado.py — item 1 (tempo): 6×6 exaustivo, atual e MRV intercalados.

O e1 mostrou que execuções idênticas (mesma assinatura de tours) variam até
~25% de tempo conforme a carga e o turbo. Aqui as variantes se alternam
(A B A B ...) no mesmo núcleo P, para que a deriva térmica afete as duas
igualmente, e reporta a razão MRV/atual por par.

Saída: data/e1b_tempo_intercalado.json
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
import time
from statistics import median, quantiles

import knight_tours as kt
from knight_tours_optimized import core_numba as ktn
import variantes as va
from ambiente import ambiente

N = 6
PARES = 12
SEMENTES = [0, 1, 2]
SAIDA = _pathlib.Path(__file__).resolve().parent / 'data' / 'e1b_tempo_intercalado.json'


def main():
    ktn.knight_tours_numba(N, 5, seed=0)
    motores = {'core': (kt, lambda s: kt.knight_tours(N, 10**6, seed=s)),
               'numba': (ktn, lambda s: ktn.knight_tours_numba(N, 10**6, seed=s))}
    res = {'ambiente': ambiente(), 'pares': PARES, 'sementes': SEMENTES,
           'motores': {}}
    for nome, (mod, rodar) in motores.items():
        razoes, ta, tm = [], [], []
        for i in range(PARES):
            s = SEMENTES[i % len(SEMENTES)]
            par = {}
            ordem = (va.ATUAL, va.MRV) if i % 2 == 0 else (va.MRV, va.ATUAL)
            for var in ordem:
                with va.trocar(mod, var):
                    t0 = time.perf_counter()
                    tours = rodar(s)
                    par[var] = time.perf_counter() - t0
                assert len(tours) == 9862
            ta.append(par[va.ATUAL])
            tm.append(par[va.MRV])
            razoes.append(par[va.MRV] / par[va.ATUAL])
            print(f"{nome} par {i} s={s} atual={par[va.ATUAL]:.3f} "
                  f"mrv={par[va.MRV]:.3f} razao={razoes[-1]:.3f}", flush=True)
        q = quantiles(razoes, n=4)
        res['motores'][nome] = {
            't_atual_s': ta, 't_mrv_s': tm, 'razoes': razoes,
            'razao_mediana': median(razoes), 'razao_q1_q3': [q[0], q[2]],
            'razao_min_max': [min(razoes), max(razoes)],
        }
        print(nome, res['motores'][nome]['razao_mediana'], q)
    SAIDA.parent.mkdir(exist_ok=True)
    SAIDA.write_text(json.dumps(res, indent=1, ensure_ascii=False))
    print(f'-> {SAIDA}')


if __name__ == '__main__':
    main()
