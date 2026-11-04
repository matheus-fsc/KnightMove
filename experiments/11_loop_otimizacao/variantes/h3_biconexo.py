"""h3_biconexo.py — H3: poda por 2-conexidade (vértice de corte).

Motor: core/knight_tours.py (R2 + union-find + MRV + f∞), importado sem
alterações; só o laço de backtracking é reescrito aqui.

Poda: todo grafo hamiltoniano é 2-conexo. Seja G' o grafo das arestas ainda
possíveis (ACTIVE ou FREE). Se G' é desconexo ou tem vértice de corte, nenhum
ciclo hamiltoniano completa o estado atual e o ramo morre. A checagem é o
DFS de Tarjan/Hopcroft–Tarjan para articulações, O(V + E), em Python puro.

A poda é segura (só descarta ramos sem tour), então a enumeração exaustiva
continua completa. Os nós contados são os mesmos da referência: uma chamada
de fix_and_propagate por tentativa de valor numa aresta de ramificação.
A checagem roda depois de fix_and_propagate devolver OK, sem contar nó extra.

Frequência (parâmetro `periodo`):
  - G' só muda quando alguma aresta vira INACTIVE. Se a propagação não
    desativou nada, G' é igual ao do pai (que já passou) e a checagem é pulada.
  - periodo = k > 1: checa só em profundidades múltiplas de k (e acumula as
    mudanças pendentes). periodo = 1 checa em todo nó com mudança.
  - periodo = 0 desliga a poda (deve reproduzir a referência nó a nó).
"""

# --- bootstrap: torna core/ importavel a partir de qualquer subpasta ---
import sys as _sys, pathlib as _pathlib
for _anc in _pathlib.Path(__file__).resolve().parents:
    if (_anc / "core").is_dir() and (_anc / "pyproject.toml").exists():
        _sys.path.insert(0, str(_anc / "core"))
        break
# --- fim do bootstrap ---

import numpy as np
import knight_tours as kt

PERIODO_PADRAO = 1


def _vizinhanca(ctx):
    """Lista, por vértice, de pares (aresta, vizinho) em listas Python."""
    ep = ctx['edge_endpoints'].tolist()
    viz = [[] for _ in range(ctx['V'])]
    for ei, (u, w) in enumerate(ep):
        viz[u].append((ei, w))
        viz[w].append((ei, u))
    return viz


def biconexo(fixed_list, viz, V):
    """True sse o grafo das arestas não INACTIVE é conexo e sem articulação."""
    INACTIVE = kt.INACTIVE
    disc = [-1] * V
    low = [0] * V
    disc[0] = 0
    low[0] = 0
    t = 1
    filhos_raiz = 0
    # pilha de (vértice, aresta de entrada, iterador sobre vizinhos)
    pilha = [(0, -1, iter(viz[0]))]
    while pilha:
        v, e_pai, it = pilha[-1]
        avancou = False
        for ei, w in it:
            if ei == e_pai or fixed_list[ei] == INACTIVE:
                continue
            if disc[w] == -1:
                disc[w] = t
                low[w] = t
                t += 1
                pilha.append((w, ei, iter(viz[w])))
                avancou = True
                break
            if disc[w] < low[v]:
                low[v] = disc[w]
        if avancou:
            continue
        pilha.pop()
        if pilha:
            p = pilha[-1][0]
            if low[v] < low[p]:
                low[p] = low[v]
            if p == 0:
                filhos_raiz += 1
                if filhos_raiz > 1:
                    return False
            elif low[v] >= disc[p]:
                return False
    return t == V


def _backtrack(state, ctx, rng, tours, K, cont, viz, periodo, prof, pendente):
    if len(tours) >= K:
        return True

    e, first_val = kt._choose_next_edge(state, ctx, rng)

    if e == -1:
        if kt._is_complete_tour(state, ctx):
            tours.append(kt._extract_tour(state, ctx))
        return len(tours) >= K

    V = ctx['V']
    for val in (first_val, 1 - first_val):
        snap = state.snapshot()
        inat_antes = int(state.n_inactive.sum())
        cont[0] += 1
        status = kt.fix_and_propagate(state, ctx, e, val)
        if status == kt.OK:
            mudou = pendente or int(state.n_inactive.sum()) != inat_antes
            vivo = True
            if periodo and mudou and (prof + 1) % periodo == 0:
                vivo = biconexo(state.fixed.tolist(), viz, V)
                mudou = False
            if vivo and _backtrack(state, ctx, rng, tours, K, cont, viz,
                                   periodo, prof + 1, mudou):
                state.restore(snap)
                return True
        elif status == kt.COMPLETE_TOUR:
            if kt._is_complete_tour(state, ctx):
                tours.append(kt._extract_tour(state, ctx))
            if len(tours) >= K:
                state.restore(snap)
                return True
        state.restore(snap)

    return len(tours) >= K


def knight_tours_h3(n, K, seed=None, periodo=PERIODO_PADRAO):
    """Como kt.knight_tours, com poda por 2-conexidade. Devolve (tours, nos)."""
    if n < 6:
        raise ValueError("n deve ser ≥ 6")
    if K <= 0:
        return [], 0
    ctx = kt.build_graph(n)
    rng = np.random.default_rng(seed)
    state = kt.State(ctx['V'], ctx['E'])
    status = kt._propagate_initial(state, ctx)
    if status in (kt.CONTRADICTION, kt.SUBTOUR):
        return [], 0
    tours = []
    if status == kt.COMPLETE_TOUR:
        if kt._is_complete_tour(state, ctx):
            tours.append(kt._extract_tour(state, ctx))
        return tours[:K], 0
    viz = _vizinhanca(ctx)
    cont = [0]
    if periodo and not biconexo(state.fixed.tolist(), viz, ctx['V']):
        return [], 0
    _backtrack(state, ctx, rng, tours, K, cont, viz, periodo, 0, False)
    return tours, cont[0]


def resolver(n, K, seed):
    return knight_tours_h3(n, K, seed=seed)
