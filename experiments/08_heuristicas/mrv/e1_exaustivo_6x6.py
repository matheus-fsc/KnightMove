"""e1_exaustivo_6x6.py — itens 1, 2 e 3: busca exaustiva 6×6, atual vs. MRV.

Para cada motor (core, híbrida, optimized-numpy, optimized-numba), cada
variante (atual, MRV) e cada semente:
  - conta tours, tours distintos e chamadas de fix_and_propagate
  - mede tempo (mediana de REPS execuções, sem instrumentação pesada)
  - numa execução instrumentada à parte, registra o mecanismo:
    (grau, folga) do vértice escolhido, decisões até cada tour, arestas
    fixadas por chamada OK.
Também roda o MRV com piso -1 (a "armadilha") para ver se perde tours.

Saída: data/e1_exaustivo_6x6.json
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
from statistics import median

import numpy as np

import knight_tours as kt
import knight_tours_hybrid as kth
from knight_tours_optimized import tours as kto
from knight_tours_optimized import core_numba as ktn
import variantes as va
from ambiente import ambiente

N = 6
K_INF = 10**6
SEMENTES = [0, 1, 2, 42]
REPS = 3
SAIDA = _pathlib.Path(__file__).resolve().parent / 'data' / 'e1_exaustivo_6x6.json'

MOTORES = {
    'core': (kt, lambda s: kt.knight_tours(N, K_INF, seed=s)),
    'hibrida': (kth, lambda s: kth.knight_tours(N, K_INF, seed=s)[0]),
    'optimized': (kto, lambda s: kto.knight_tours(N, K_INF, seed=s)),
    'numba': (ktn, lambda s: ktn.knight_tours_numba(N, K_INF, seed=s)),
}


def assinatura(tours):
    return hash(tuple(tuple(int(x) for x in t) for t in tours))


def main():
    ktn.knight_tours_numba(N, 5, seed=0)  # warmup do JIT
    res = {'ambiente': ambiente(), 'N': N, 'sementes': SEMENTES,
           'reps': REPS, 'linhas': []}

    for nome, (mod, rodar) in MOTORES.items():
        for var in (va.ATUAL, va.MRV):
            for s in SEMENTES:
                tempos = []
                for _ in range(REPS):
                    with va.trocar(mod, var) as c:
                        t0 = time.perf_counter()
                        tours = rodar(s)
                        tempos.append(time.perf_counter() - t0)
                fix = c.fixacoes
                with va.trocar(mod, var, instrumentar=True) as ci:
                    tours_i = rodar(s)
                assert len(tours_i) == len(tours)
                distintos = len({tuple(int(x) for x in t) for t in tours})
                validos = all(kt.verify_tour(t, N) for t in tours)
                linha = {
                    'motor': nome, 'variante': var, 'semente': s,
                    'tours': len(tours), 'distintos': distintos,
                    'validos': validos, 'fixacoes': fix,
                    't_mediana_s': median(tempos), 't_todos_s': tempos,
                    'assinatura': assinatura(tours),
                    **{k: v for k, v in ci.resumo().items() if k != 'fixacoes'},
                }
                res['linhas'].append(linha)
                print(f"{nome:9s} {var:5s} s={s:<3d} tours={len(tours)} "
                      f"dist={distintos} fix={fix} t={median(tempos):.3f}s "
                      f"g1f1={linha['frac_grau1_folga1']:.3f} "
                      f"dec/tour={linha['decisoes_ate_tour']:.2f} "
                      f"fix/ok={linha['fixadas_por_chamada_ok']:.2f}",
                      flush=True)

    # Referência sem troca nenhuma (mede o overhead do wrapper)
    res['sem_troca_core'] = []
    for s in SEMENTES:
        tempos = []
        for _ in range(REPS):
            t0 = time.perf_counter()
            tours = kt.knight_tours(N, K_INF, seed=s)
            tempos.append(time.perf_counter() - t0)
        res['sem_troca_core'].append({'semente': s, 'tours': len(tours),
                                      't_mediana_s': median(tempos),
                                      'assinatura': assinatura(tours)})

    # Armadilha: MRV com best_score = -1
    res['armadilha_piso_menos1'] = []
    for nome in ('core', 'hibrida'):
        mod, rodar = MOTORES[nome]
        for s in SEMENTES:
            with va.trocar(mod, va.MRV, piso=-1) as c:
                tours = rodar(s)
            res['armadilha_piso_menos1'].append(
                {'motor': nome, 'semente': s, 'tours': len(tours),
                 'fixacoes': c.fixacoes})
            print(f"armadilha {nome} s={s}: tours={len(tours)} fix={c.fixacoes}")

    SAIDA.parent.mkdir(exist_ok=True)
    SAIDA.write_text(json.dumps(res, indent=1, ensure_ascii=False))
    print(f"-> {SAIDA}")


if __name__ == '__main__':
    main()
