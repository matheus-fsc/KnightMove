"""e4_tabela9.py — item 6 (Tabela 9): 10×10, 300 s por método, tours/s.

A Tabela 9 do paper (complete_v3, tab:benchmark-z3) não usa core/: as linhas
"BT theory" e "BT uniforme" vêm de TheoryHeuristicV2
(experiments/08_heuristicas/local_phase_heuristic/theory_heuristic.py), que
tem a mesma fórmula de pressão, mas com argmax determinístico (sem desempate
aleatório). Este script roda:

  tab9_theory   TheoryHeuristicV2, f∞ por nível       atual | MRV
  tab9_uniforme TheoryHeuristicV2, f = 0,25 ∀L        atual | MRV
  core          core/knight_tours.py                  atual | MRV
  numba         knight_tours_optimized.core_numba     atual | MRV

Cada par atual/MRV roda simultaneamente em dois núcleos P distintos, para
que as duas variantes vejam as mesmas condições térmicas.

Uso: e4_tabela9.py [metodo ...]
Saída: data/e4_tabela9.json (acumula entre execuções)
"""

# --- bootstrap: torna core/ importavel a partir de qualquer subpasta ---
import sys as _sys, pathlib as _pathlib
for _anc in _pathlib.Path(__file__).resolve().parents:
    if (_anc / "core").is_dir() and (_anc / "pyproject.toml").exists():
        _sys.path.insert(0, str(_anc / "core"))
        break
# --- fim do bootstrap ---
_sys.path.insert(0, str(_anc / "solvers"))
_sys.path.insert(0, str(_anc / "solvers" / "incremental_subtour"))
_sys.path.insert(0, str(_anc / "experiments" / "08_heuristicas" / "local_phase_heuristic"))
_sys.path.insert(0, str(_pathlib.Path(__file__).resolve().parent))

import json
import multiprocessing as mp
import os
import signal
import time

import numpy as np

N = 10
T = 300.0
SEED = 42
PAR_NUCLEOS = (4, 6)
SAIDA = _pathlib.Path(__file__).resolve().parent / 'data' / 'e4_tabela9.json'
METODOS = ('tab9_theory', 'tab9_uniforme', 'core', 'numba', 'hibrida',
           'core_uniforme')


class Estouro(Exception):
    pass


def _tab9(var, uniforme):
    from theory_heuristic import TheoryHeuristicV2, FREE

    class TheoryMRV(TheoryHeuristicV2):
        """escolher_var com o sinal da folga trocado (MRV)."""
        def escolher_var(self):
            s = self.estado
            mat = self.v2e_mat
            vmask = mat >= 0
            idx = np.where(vmask, mat, 0)
            vals = np.where(vmask, s[idx], 99)
            n_um = (vals == 1).sum(axis=1)
            n_zero = (vals == 0).sum(axis=1)
            n_free_v = (vals == -1).sum(axis=1)
            pressao = n_um.astype(np.int64) * 100 - (self.grau_arr - n_zero - 2)
            pressao = np.where(n_free_v > 0, pressao, -10**9)
            if pressao.max() <= -10**8:
                return -1
            v_alvo = int(np.argmax(pressao))
            row = mat[v_alvo, : self.v2e_len[v_alvo]]
            livres = [int(e) for e in row if self.estado[e] == FREE]
            if not livres:
                return -1
            score = [(abs(float(self.freq[e]) - 0.5), e) for e in livres]
            score.sort(reverse=True)
            return score[0][1]

    cls = TheoryMRV if var == 'mrv' else TheoryHeuristicV2
    kw = {'f_inf': {L: 0.25 for L in range(10)}} if uniforme else {}
    bt = cls(n=N, alvo=999_999_999, timeout=T, **kw)
    t0 = time.perf_counter()
    r = bt.executar()
    dt = time.perf_counter() - t0
    return {'tours': r['n_tours'], 'nos': r['n_nos'], 't_s': dt,
            'nos_por_tour': r['nos_por_tour']}


def _motor(var, numba=False, hibrida=False, uniforme=False):
    """Chama as internas do motor para não perder a lista de tours no timeout."""
    import variantes as va
    if hibrida:
        import knight_tours_hybrid as m
        ctx = m.build_graph(N)
        st = m.State(ctx['V'], ctx['E'])
        m._propagate_initial(st, ctx)
        bt = lambda rng, tours: m._backtrack(st, ctx, rng, tours, 10**12)
    elif numba:
        from knight_tours_optimized import core_numba as m
        m.knight_tours_numba(6, 2, seed=0)  # JIT fora do relógio
        ctx = m.build_graph_numba(N)
        st = m.StateNumba(ctx['V'], ctx['E'])
        m.propagate_initial_nb(st, ctx)
        bt = lambda rng, tours: m._backtrack_nb(st, ctx, rng, tours, 10**12)
    else:
        import knight_tours as m
        if uniforme:
            # f = 0,25 ∀L, como a linha "BT uniforme" da Tabela 9
            m.edge_priority = lambda L: (0.25, 0)
        ctx = m.build_graph(N)
        st = m.State(ctx['V'], ctx['E'])
        m._propagate_initial(st, ctx)
        bt = lambda rng, tours: m._backtrack(st, ctx, rng, tours, 10**12)

    def _h(sig, frame):
        raise Estouro()
    signal.signal(signal.SIGALRM, _h)
    tours = []
    rng = np.random.default_rng(SEED)
    with va.trocar(m, var) as c:
        t0 = time.perf_counter()
        signal.setitimer(signal.ITIMER_REAL, T)
        try:
            bt(rng, tours)
        except Estouro:
            pass
        signal.setitimer(signal.ITIMER_REAL, 0)
        dt = time.perf_counter() - t0
    import knight_tours as kt
    amostra = tours[:: max(1, len(tours) // 200)]
    return {'tours': len(tours), 'nos': c.fixacoes, 't_s': dt,
            'nos_por_tour': c.fixacoes / max(1, len(tours)),
            'distintos': len({t.tobytes() for t in tours}),
            'amostra_valida': all(kt.verify_tour(t, N) for t in amostra)}


def _rodar(args):
    metodo, var, nucleo = args
    os.sched_setaffinity(0, {nucleo})
    if metodo == 'tab9_theory':
        r = _tab9(var, uniforme=False)
    elif metodo == 'tab9_uniforme':
        r = _tab9(var, uniforme=True)
    else:
        r = _motor(var, numba=(metodo == 'numba'),
                   hibrida=(metodo == 'hibrida'),
                   uniforme=(metodo == 'core_uniforme'))
    r.update(metodo=metodo, variante=var, nucleo=nucleo,
             tours_por_s=r['tours'] / r['t_s'])
    return r


def main():
    from ambiente import ambiente
    metodos = _sys.argv[1:] or list(METODOS)
    res = json.loads(SAIDA.read_text()) if SAIDA.exists() else {'linhas': []}
    res['ambiente'] = ambiente()
    res.update(N=N, T_s=T, seed=SEED)
    for metodo in metodos:
        tarefas = [(metodo, 'atual', PAR_NUCLEOS[0]), (metodo, 'mrv', PAR_NUCLEOS[1])]
        with mp.get_context('fork').Pool(2) as pool:
            for r in pool.map(_rodar, tarefas):
                print({k: (round(v, 3) if isinstance(v, float) else v)
                       for k, v in r.items()}, flush=True)
                res['linhas'] = [x for x in res['linhas']
                                 if (x['metodo'], x['variante']) != (metodo, r['variante'])]
                res['linhas'].append(r)
        SAIDA.parent.mkdir(exist_ok=True)
        SAIDA.write_text(json.dumps(res, indent=1, ensure_ascii=False))
    print(f'-> {SAIDA}')


if __name__ == '__main__':
    main()
