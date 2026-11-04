"""referencia.py — variante `baseline`: o motor de core/knight_tours.py, intocado.

Conta nós como chamadas de `fix_and_propagate` (uma por tentativa de valor
numa aresta de ramificação), a mesma definição de experiments/08_heuristicas/mrv.
A troca do nome global é desfeita ao final, então o módulo do core não fica
alterado para quem o importar depois.
"""

import knight_tours as kt


def resolver(n, K, seed):
    original = kt.fix_and_propagate
    contador = [0]

    def contado(state, ctx, e, val):
        contador[0] += 1
        return original(state, ctx, e, val)

    kt.fix_and_propagate = contado
    try:
        tours = kt.knight_tours(n, K, seed=seed)
    finally:
        kt.fix_and_propagate = original
    return tours, contador[0]
