"""variantes.py — heurística de vértice atual vs. MRV (fail-first), lado a lado.

Não altera `core/` nem `solvers/`. Gera uma cópia fiel de `_choose_next_edge`
com dois parâmetros:

    sinal = +1  → score = grau*100 + folga   (atual: MAIOR folga desempata)
    sinal = -1  → score = grau*100 - folga   (MRV: MENOR folga desempata)
    piso        → valor inicial de best_score (-1 no core, -10**9 no optimized)

`folga = total_inc[v] - n_inactive[v] - alvo[v]` (alvo = 2 em tours fechados).

A troca é feita substituindo o nome global no módulo do motor, dentro de um
context manager (`trocar`). Como `_backtrack` busca `_choose_next_edge` e
`fix_and_propagate` por nome global a cada chamada, a troca vale para a busca
inteira e é desfeita na saída.

Instrumentação (`Contador`): chamadas de fix_and_propagate (a métrica de nós
das duas variantes), arestas fixadas por chamada, (grau, folga) do vértice
escolhido e número de decisões no caminho até cada tour.
"""

import contextlib
from collections import Counter


ATUAL = 'atual'
MRV = 'mrv'


def fazer_escolha(edge_priority, edge_level, FREE, sinal, piso,
                  usa_alvo=False, contador=None):
    """Devolve uma função (state, ctx, rng) -> (edge, first_val).

    Corpo idêntico a core/knight_tours.py::_choose_next_edge, exceto o sinal
    da folga e o piso. Com usa_alvo=True usa state.degree_target (optimized).
    """
    def escolha(state, ctx, rng):
        V = ctx['V']
        n = ctx['n']
        total_inc = ctx['total_incident']
        adj_edges = ctx['adj_edges']
        edge_endpoints = ctx['edge_endpoints']
        alvo = state.degree_target if usa_alvo else None

        best_score = piso
        candidates = []
        for v in range(V):
            free_v = int(total_inc[v]) - int(state.degree[v]) - int(state.n_inactive[v])
            if free_v == 0:
                continue
            a = int(alvo[v]) if usa_alvo else 2
            score = int(state.degree[v]) * 100 + \
                sinal * int(total_inc[v] - state.n_inactive[v] - a)
            if score > best_score:
                best_score = score
                candidates = [v]
            elif score == best_score:
                candidates.append(v)

        if not candidates:
            if contador is not None:
                contador.ultimo = 'folha'
            return -1, 0

        if len(candidates) == 1:
            v_star = candidates[0]
        else:
            v_star = int(candidates[int(rng.integers(len(candidates)))])

        if contador is not None:
            a = int(alvo[v_star]) if usa_alvo else 2
            contador.escolhas[(int(state.degree[v_star]),
                               int(total_inc[v_star] - state.n_inactive[v_star] - a))] += 1

        best_pri = -1.0
        best_edge = -1
        best_first = 0
        for ei in adj_edges[v_star]:
            ei_i = int(ei)
            if state.fixed[ei_i] != FREE:
                continue
            a_ = int(edge_endpoints[ei_i, 0])
            b_ = int(edge_endpoints[ei_i, 1])
            L = edge_level(a_, b_, n)
            pri, fv = edge_priority(L)
            if pri > best_pri:
                best_pri = pri
                best_edge = ei_i
                best_first = fv

        return best_edge, best_first

    return escolha


class Contador:
    """Instrumentação compartilhada pelas variantes."""

    def __init__(self):
        self.fixacoes = 0            # chamadas de fix_and_propagate
        self.fixadas_ok = 0          # arestas fixadas somadas, só status OK
        self.chamadas_ok = 0
        self.escolhas = Counter()    # (grau, folga) do vértice escolhido
        self.prof = 0                # frames de _backtrack ativos
        self.decisoes_por_tour = []
        self.ultimo = None           # 'fix' | 'folha'

    def resumo(self):
        tot = sum(self.escolhas.values())
        g1f1 = self.escolhas.get((1, 1), 0)
        d = self.decisoes_por_tour
        return {
            'fixacoes': self.fixacoes,
            'decisoes': tot,
            'frac_grau1_folga1': g1f1 / tot if tot else None,
            'decisoes_ate_tour': sum(d) / len(d) if d else None,
            'fixadas_por_chamada_ok': (self.fixadas_ok / self.chamadas_ok
                                       if self.chamadas_ok else None),
            'escolhas_top': {f'{k[0]},{k[1]}': v
                             for k, v in self.escolhas.most_common(8)},
        }


# ---------------------------------------------------------------------------
# Descrição de cada motor: nomes globais a trocar e como ler n_free
# ---------------------------------------------------------------------------

def _motor(mod):
    """Mapeia um módulo de motor para os nomes que a busca usa."""
    nome = mod.__name__.rsplit('.', 1)[-1]
    if nome in ('knight_tours', 'knight_tours_hybrid'):
        return dict(choose='_choose_next_edge', fix='fix_and_propagate',
                    bt='_backtrack', ext='_extract_tour', usa_alvo=False,
                    piso_original=-1, prio_mod=mod)
    if nome == 'tours':          # knight_tours_optimized.tours
        from knight_tours_optimized import core as oc
        return dict(choose='choose_next_edge', fix='fix_and_propagate',
                    bt='_backtrack', ext='_extract_tour', usa_alvo=True,
                    piso_original=-10**9, prio_mod=oc)
    if nome == 'core_numba':
        from knight_tours_optimized import core as oc
        return dict(choose='choose_next_edge', fix='fix_and_propagate_nb',
                    bt='_backtrack_nb', ext='_extract_tour_nb', usa_alvo=True,
                    piso_original=-10**9, prio_mod=oc)
    raise ValueError(f'motor desconhecido: {mod.__name__}')


def _n_free(state):
    nf = state.n_free
    return int(nf[0]) if hasattr(nf, '__len__') else int(nf)


@contextlib.contextmanager
def trocar(mod, variante, piso=None, instrumentar=False):
    """Troca a heurística de vértice do motor `mod` durante o bloco.

    variante: ATUAL | MRV. piso: None usa -10**9 no MRV (obrigatório, o score
    fica negativo) e o piso original do motor no ATUAL.
    Rende um Contador (sempre conta fixações; o resto só com instrumentar).
    """
    m = _motor(mod)
    if piso is None:
        piso = -10**9 if variante == MRV else m['piso_original']
    sinal = -1 if variante == MRV else +1
    cont = Contador()
    pm = m['prio_mod']

    orig = {k: getattr(mod, m[k]) for k in ('choose', 'fix', 'bt', 'ext')}
    escolha = fazer_escolha(pm.edge_priority, pm.edge_level, pm.FREE, sinal,
                            piso, usa_alvo=m['usa_alvo'],
                            contador=cont if instrumentar else None)
    fix0 = orig['fix']

    if instrumentar:
        def fix(state, ctx, e, val, *a, **kw):
            cont.fixacoes += 1
            antes = _n_free(state)
            st = fix0(state, ctx, e, val, *a, **kw)
            if st == 0:
                cont.chamadas_ok += 1
                cont.fixadas_ok += antes - _n_free(state)
            cont.ultimo = 'fix'
            return st

        bt0 = orig['bt']

        def bt(*a, **kw):
            cont.prof += 1
            try:
                return bt0(*a, **kw)
            finally:
                cont.prof -= 1

        ext0 = orig['ext']

        def ext(state, ctx):
            # tour via COMPLETE no frame d: d decisões; via folha: d-1
            d = cont.prof if cont.ultimo == 'fix' else cont.prof - 1
            cont.decisoes_por_tour.append(d)
            return ext0(state, ctx)

        novos = dict(choose=escolha, fix=fix, bt=bt, ext=ext)
    else:
        def fix(state, ctx, e, val, *a, **kw):
            cont.fixacoes += 1
            return fix0(state, ctx, e, val, *a, **kw)
        novos = dict(choose=escolha, fix=fix)

    try:
        for k, f in novos.items():
            setattr(mod, m[k], f)
        yield cont
    finally:
        for k, f in orig.items():
            setattr(mod, m[k], f)
