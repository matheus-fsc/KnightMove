"""h5_ordem_chalaturnyk.py — H5: regra de ramificação de Chalaturnyk (2008).

Motor copiado de h4_bitset_trail.py (bitset + trail, R2 + union-find); a ÚNICA
mudança é `_escolher` (vértice e aresta de ramificação). Propagação, contagem
de nós (uma chamada de `_fixar` numa aresta de ramificação) e extração de tours
são as de h4.

Regra (A. Chalaturnyk, *A Fast Algorithm for Finding Hamilton Cycles*, MSc,
U. Manitoba, 2008):

  1. Âncora por lista ESTÁTICA em ordem DECRESCENTE de grau em G (padrão da
     tese). §6.2 "Vertex Selection", p. 49–50: "by instead providing a
     presorted list of vertices in descending order with respect to degree,
     smaller search trees are generated [...] By default the implementation
     uses this ordering." Na Tabela 11.2 (p. 88) é a coluna t_desc.
  2. A âncora só muda quando sai de Gr, i.e. entra em Vin(S) (grau 2 em S).
     §6.2, p. 49: "only select new anchor points once the latest anchor point
     chosen has been added to Vin(S). This is accomplished by branching edges
     off of the latest anchor point until it is removed from Gr."
     No código (Apêndice A.3, `runTuringMachine` p. 62, `ensureConsistent`
     p. 111–112, `primeTape` p. 112): `do x = nv[x]; while (!d[x]);` — próximo
     vértice da lista ainda em Gr. Como todos os anteriores na lista já saíram
     de Gr quando a âncora atual foi escolhida (e o backtrack restaura esse
     estado), isso equivale a "primeiro vértice da lista com grau em S < 2".
  3. Aresta de ramificação: a primeira da lista de adjacência da âncora.
     §6.1.1 "Extending Segments from Anchor Points", p. 41: "the branching edge
     is the first one encountered in the adjacency list for v." (`extendAnchor`,
     Apêndice A.3 p. 108: `a = L[x]`). Listas de adjacência em ordem crescente
     de rótulo do vizinho (§11.1, p. 85: "sorting the adjacency lists in
     ascending order"); aqui o rótulo é v = linha*n + coluna.
  4. Valor: primeiro INCLUIR a aresta em S; esgotado o ramo, removê-la
     (`rotateAnchorPoint`, p. 110–111) — ramificação binária incluir/excluir.

Desvios/suposições (ver relatório da iteração):
  - Empate de grau na lista estática: a tese não especifica; usa-se ordenação
    estável por rótulo crescente (lista "one through n" de §11.1).
  - Sem os demais componentes da tese (poda por separadores, Cap. 9; redução
    de semi-bipartidos, Cap. 10): só a regra de seleção, como pede H5.
  - A regra é determinística: a semente não é usada (nenhum sorteio).
  - Variante `ordem='asc'` (t_asc da Tab. 11.2) existe no construtor, mas
    `resolver` usa 'desc', o padrão recomendado pela tese; não houve escolha
    por varredura de sementes.

--- docstring original de h4 (o motor herdado) ---

Mesma busca de core/knight_tours.py (R2 + union-find + MRV + f∞), reescrita
para baixar o custo por nó. A árvore de busca é a mesma da referência:
  - mesma ordem de fila na propagação (pilha LIFO, arestas livres de um
    vértice empilhadas em ordem crescente de índice, como em adj_edges);
  - mesma escolha de vértice (score = 100·grau − folga, candidatos em ordem
    crescente de v, sorteio com rng.integers(len) só quando há empate);
  - mesma escolha de aresta (primeira de maior |f∞(L) − 0.5| em adj_edges);
  - mesmo union-find (união por tamanho, sem compressão de caminho).
Logo, com a mesma semente, a contagem de nós deve ser idêntica.

O que muda (só representação):
  - arestas livres num bitset (int Python) `livre`; vizinhança de cada
    vértice como máscara `adjmask[v]`; enumeração das livres de um vértice
    por `m & -m`;
  - grau/disponibilidade/UF em listas Python (sem indexação escalar numpy);
  - no lugar de snapshot()/restore() (7 cópias de array por nó), um trail:
    cada fixação empilha a aresta e cada união empilha ~raiz; desfazer até
    a marca do nível restaura exatamente o estado anterior;
  - prioridades f∞ por aresta pré-calculadas; adjacências pré-ordenadas por
    prioridade (ordenação estável, preserva o desempate da referência).

Nós: uma chamada de `_fixar` numa aresta de ramificação (equivale a
fix_and_propagate da referência).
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

_sys.setrecursionlimit(10000)

LIVRE, ATIVA, INATIVA = 0, 1, 2
OK, CONTRADICAO, SUBCICLO, TOUR = 0, 1, 2, 3


class _Motor:
    def __init__(self, n, seed, ordem='desc'):
        ctx = kt.build_graph(n)
        self.n = n
        self.V = V = ctx['V']
        self.E = E = ctx['E']
        ep = ctx['edge_endpoints'].tolist()
        self.eu = [a for a, _ in ep]
        self.ev = [b for _, b in ep]
        adj = [[int(x) for x in a] for a in ctx['adj_edges']]
        self.adj = adj
        self.adjmask = [sum(1 << e for e in a) for a in adj]
        self.total = [len(a) for a in adj]
        # prioridade f∞ por aresta
        pri = []
        prim = []
        for a, b in ep:
            p, fv = kt.edge_priority(kt.edge_level(a, b, n))
            pri.append(p)
            prim.append(fv)
        self.prim = prim
        # adjacências ordenadas por prioridade decrescente (estável)
        self.adj_pri = [sorted(a, key=lambda e: -pri[e]) for a in adj]
        # H5: lista estática de âncoras (grau em G; empate por rótulo) e
        # adjacência em ordem crescente de rótulo do vizinho
        eu_, ev_ = self.eu, self.ev
        if ordem == 'desc':
            self.ordem_ancora = sorted(range(V), key=lambda v: (-self.total[v], v))
        elif ordem == 'asc':
            self.ordem_ancora = sorted(range(V), key=lambda v: (self.total[v], v))
        else:
            raise ValueError(f"ordem desconhecida: {ordem}")
        self.adj_rot = [sorted(a, key=lambda e, v=v: eu_[e] + ev_[e] - v)
                        for v, a in enumerate(adj)]

        self.rng = np.random.default_rng(seed)
        # estado
        self.fixed = [LIVRE] * E
        self.livre = (1 << E) - 1
        self.grau = [0] * V
        self.disp = list(self.total)          # total − n_inativas
        self.pai = list(range(V))
        self.tam = [1] * V
        self.n_ativas = 0
        self.trail = []
        self.nos = 0

    # -- desfazer ---------------------------------------------------------
    def _desfazer(self, marca):
        trail = self.trail
        fixed = self.fixed
        grau = self.grau
        disp = self.disp
        pai = self.pai
        tam = self.tam
        eu = self.eu
        ev = self.ev
        livre = self.livre
        while len(trail) > marca:
            x = trail.pop()
            if x < 0:
                rv = ~x
                ru = pai[rv]
                tam[ru] -= tam[rv]
                pai[rv] = rv
                continue
            u = eu[x]
            v = ev[x]
            if fixed[x] == ATIVA:
                grau[u] -= 1
                grau[v] -= 1
                self.n_ativas -= 1
            else:
                disp[u] += 1
                disp[v] += 1
            fixed[x] = LIVRE
            livre |= 1 << x
        self.livre = livre

    # -- propagação R2 + detector de subciclo ------------------------------
    def _propagar(self, fila):
        fixed = self.fixed
        grau = self.grau
        disp = self.disp
        pai = self.pai
        tam = self.tam
        eu = self.eu
        ev = self.ev
        adjmask = self.adjmask
        trail = self.trail
        V = self.V
        livre = self.livre
        status = OK
        while fila:
            e, val = fila.pop()
            cur = fixed[e]
            if cur != LIVRE:
                if (cur == ATIVA) == (val == 1):
                    continue
                status = CONTRADICAO
                break
            u = eu[e]
            v = ev[e]
            trail.append(e)
            livre ^= 1 << e
            if val == 1:
                fixed[e] = ATIVA
                self.n_ativas += 1
                du = grau[u] + 1
                dv = grau[v] + 1
                grau[u] = du
                grau[v] = dv
                if du > 2 or dv > 2:
                    status = CONTRADICAO
                    break
                ru = u
                while pai[ru] != ru:
                    ru = pai[ru]
                rv = v
                while pai[rv] != rv:
                    rv = pai[rv]
                if ru == rv:
                    status = TOUR if tam[ru] == V else SUBCICLO
                    break
                if tam[ru] < tam[rv]:
                    ru, rv = rv, ru
                pai[rv] = ru
                tam[ru] += tam[rv]
                trail.append(~rv)
            else:
                fixed[e] = INATIVA
                du = disp[u] - 1
                dv = disp[v] - 1
                disp[u] = du
                disp[v] = dv
                if du < 2 or dv < 2:
                    status = CONTRADICAO
                    break
            # R2 nos dois extremos (ordem u, v; arestas em ordem crescente)
            for w in (u, v):
                dw = grau[w]
                if dw == 2:
                    m = adjmask[w] & livre
                    while m:
                        b = m & -m
                        fila.append(((b.bit_length() - 1), 0))
                        m ^= b
                elif disp[w] == 2:
                    m = adjmask[w] & livre
                    while m:
                        b = m & -m
                        fila.append(((b.bit_length() - 1), 1))
                        m ^= b
        self.livre = livre
        return status

    def _fixar(self, e, val):
        self.nos += 1
        return self._propagar([(e, val)])

    def _propagar_inicial(self):
        fila = []
        for v in range(self.V):
            if self.disp[v] == 2 and self.grau[v] < 2:
                m = self.adjmask[v] & self.livre
                while m:
                    b = m & -m
                    fila.append((b.bit_length() - 1, 1))
                    m ^= b
        return self._propagar(fila)

    # -- escolha de variável ----------------------------------------------
    def _escolher(self):
        """H5 (Chalaturnyk 2008, §6.2 e §6.1.1): primeira âncora da lista
        estática ainda em Gr (grau em S < 2); aresta = primeira livre na
        adjacência por rótulo; valor inicial = incluir (1)."""
        grau = self.grau
        disp = self.disp
        fixed = self.fixed
        for v in self.ordem_ancora:
            if grau[v] < 2 and disp[v] != grau[v]:
                for e in self.adj_rot[v]:
                    if fixed[e] == LIVRE:
                        return e, 1
        return -1, 0

    def _escolher_h4(self):
        """Regra de h4 (MRV + f∞), mantida só como referência; não usada."""
        grau = self.grau
        disp = self.disp
        melhor = -10**9
        cand = []
        for v in range(self.V):
            g = grau[v]
            d = disp[v]
            if d == g:          # sem arestas livres
                continue
            s = g * 100 - d
            if s > melhor:
                melhor = s
                cand = [v]
            elif s == melhor:
                cand.append(v)
        if not cand:
            return -1, 0
        if len(cand) == 1:
            vs = cand[0]
        else:
            vs = cand[int(self.rng.integers(len(cand)))]
        fixed = self.fixed
        for e in self.adj_pri[vs]:
            if fixed[e] == LIVRE:
                return e, self.prim[e]
        return -1, 0  # inalcançável (vs tem aresta livre)

    # -- tour --------------------------------------------------------------
    def _completo(self):
        if self.n_ativas != self.V:
            return False
        if any(g != 2 for g in self.grau):
            return False
        r = 0
        pai = self.pai
        while pai[r] != r:
            r = pai[r]
        return self.tam[r] == self.V

    def _extrair(self):
        V = self.V
        nb = [[] for _ in range(V)]
        fixed = self.fixed
        eu = self.eu
        ev = self.ev
        for e in range(self.E):
            if fixed[e] == ATIVA:
                nb[eu[e]].append(ev[e])
                nb[ev[e]].append(eu[e])
        tour = [0] * V
        nxt = min(nb[0])
        tour[1] = nxt
        prev, cur = 0, nxt
        for i in range(2, V):
            a, b = nb[cur]
            nxt = a if a != prev else b
            tour[i] = nxt
            prev, cur = cur, nxt
        return tour

    # -- backtracking ------------------------------------------------------
    def _bt(self, tours, K):
        if len(tours) >= K:
            return True
        e, first = self._escolher()
        if e == -1:
            if self._completo():
                tours.append(self._extrair())
            return len(tours) >= K
        for val in (first, 1 - first):
            marca = len(self.trail)
            st = self._fixar(e, val)
            if st == OK:
                if self._bt(tours, K):
                    self._desfazer(marca)
                    return True
            elif st == TOUR:
                if self._completo():
                    tours.append(self._extrair())
                if len(tours) >= K:
                    self._desfazer(marca)
                    return True
            self._desfazer(marca)
        return len(tours) >= K


def resolver(n, K, seed):
    if n < 6:
        raise ValueError("n deve ser ≥ 6")
    if K <= 0:
        return [], 0
    m = _Motor(n, seed)
    st = m._propagar_inicial()
    if st in (CONTRADICAO, SUBCICLO):
        return [], m.nos
    tours = []
    if st == TOUR:
        if m._completo():
            tours.append(m._extrair())
        return tours[:K], m.nos
    m._bt(tours, K)
    return tours, m.nos
