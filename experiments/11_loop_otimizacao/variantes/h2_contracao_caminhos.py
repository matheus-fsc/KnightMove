"""h2_contracao_caminhos.py — H2: contração de caminhos forçados (segmentos + aresta virtual).

Base: variantes/h4_bitset_trail.py (commit 75ad568), copiado e alterado só onde
indicado abaixo. A ordem de ramificação (MRV + f∞, mesmo consumo do RNG) e a
regra R2 são as de h4.

Referência: multi-path method de Kocay 1992, na descrição de Chalaturnyk 2008
(tese, PDF em knight_tour_papers/paper/referencia_algoritmo/):
  - §3.3–3.4, p. 13–17: segmentos (caminhos disjuntos formados pelas arestas
    escolhidas), Vin(S)/Vex(S), vértice forçado, condições de parada (1A), (1B), (2);
  - §3.5.1, p. 18–20, "Reducing G" / "Ensuring a Simple Graph": cada segmento
    vira uma aresta virtual {u, v} entre os extremos; uma aresta real {u, v}
    paralela à virtual fecharia um ciclo e, se esse ciclo não for hamiltoniano,
    é removida ("its removal would reduce the size of the tree", p. 20);
  - §6.1.1, p. 36–42: extensão de segmentos; na p. 39 a mesma checagem de grafo
    simples é feita a cada segmento novo {u', v'}, e a remoção pode tornar u' ou
    v' forçados e continuar a propagação.

O que a contração vira na representação de h4, e o que é novo:

  (a) Grafo reduzido Gr — NÃO é novo. Em h4, quando um vértice atinge grau 2
      a R2 já desativa todas as suas arestas livres; o bitset `livre` é
      exatamente E(M) da tese (§3.4, eq. 3.2), os vértices internos não têm
      aresta livre e o MRV já os pula. Não há o que "encolher" além disso.

  (b) Aresta virtual = mapa de extremos `outro[]` — reorganização. O
      union-find de h4 (união por tamanho, sem compressão) é trocado pelo
      mapa clássico de extremos de segmento: para v com grau ≤ 1, outro[v] é
      o outro extremo do segmento que termina em v (v, se isolado). Fixar
      {u, v} com outro[u] == v é a condição de parada (2) (§3.4, p. 15):
      TOUR se n_ativas == V, senão SUBCICLO. Detecta exatamente o que o
      union-find detectava (mesma árvore se a regra (c) for desligada), em
      O(1) e com 2 entradas no trail por fixação ativa.

  (c) Regra do grafo simples — NOVO em relação a h4. Ao criar/estender um
      segmento com extremos a ≠ b, se a aresta real {a, b} existe e está
      livre, ela é desativada na hora (empilhada com valor 0 na fila da
      propagação), a menos que o segmento já seja hamiltoniano
      (n_ativas == V − 1; com grau ≤ 2 e sem ciclo, V − 1 arestas = um só
      caminho). Em h4 essa aresta continua livre até ser fixada em 1, e só
      então o union-find acusa subciclo: ela conta em disp[a] e disp[b],
      atrasa a R2 e pode ser escolhida como aresta de ramificação (um nó
      gasto só para descobrir o subciclo). Aqui a remoção baixa disp dos
      extremos, pode disparar R2 mais cedo e muda a árvore — e, com ela, os
      empates do MRV e o consumo do RNG.

  Não implementado: o crescimento de caminhos alternando Pu/Pv (§6.1.1,
  p. 37–39) é só uma ordem de processamento da propagação; o ponto fixo é o
  mesmo da pilha LIFO de h4, então não muda a árvore e não foi copiado.

Parâmetro: `simples` (padrão True) liga a regra (c). Com simples=False a
variante deve dar os mesmos nós de h4 semente a semente (só (b)), o que serve
de controle para separar ganho de árvore de ganho de custo por nó.

Nós: uma chamada de `_fixar` numa aresta de ramificação (equivale a
fix_and_propagate da referência). As remoções da regra (c) acontecem dentro da
propagação e não contam nó, como as fixações da R2.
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
    def __init__(self, n, seed, simples=True):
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
        pri = []
        prim = []
        for a, b in ep:
            p, fv = kt.edge_priority(kt.edge_level(a, b, n))
            pri.append(p)
            prim.append(fv)
        self.prim = prim
        self.adj_pri = [sorted(a, key=lambda e: -pri[e]) for a in adj]
        # aresta real entre dois vértices (−1 se não há): consulta O(1) da regra (c)
        self.simples = simples
        aresta = [-1] * (V * V)
        for e, (a, b) in enumerate(ep):
            aresta[a * V + b] = e
            aresta[b * V + a] = e
        self.aresta = aresta

        self.rng = np.random.default_rng(seed)
        # estado
        self.fixed = [LIVRE] * E
        self.livre = (1 << E) - 1
        self.grau = [0] * V
        self.disp = list(self.total)
        self.outro = list(range(V))          # extremo oposto do segmento (aresta virtual)
        self.n_ativas = 0
        # trail: e >= 0 → fixação da aresta e; e < 0 → ~(a*V + valor antigo de outro[a])
        self.trail = []
        self.nos = 0

    # -- desfazer ---------------------------------------------------------
    def _desfazer(self, marca):
        trail = self.trail
        fixed = self.fixed
        grau = self.grau
        disp = self.disp
        outro = self.outro
        eu = self.eu
        ev = self.ev
        V = self.V
        livre = self.livre
        while len(trail) > marca:
            x = trail.pop()
            if x < 0:
                a, old = divmod(~x, V)
                outro[a] = old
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

    # -- propagação R2 + segmentos ----------------------------------------
    def _propagar(self, fila):
        fixed = self.fixed
        grau = self.grau
        disp = self.disp
        outro = self.outro
        aresta = self.aresta
        simples = self.simples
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
                na = self.n_ativas + 1
                self.n_ativas = na
                du = grau[u] + 1
                dv = grau[v] + 1
                grau[u] = du
                grau[v] = dv
                if du > 2 or dv > 2:
                    status = CONTRADICAO
                    break
                a = outro[u]
                if a == v:                       # parada (2): fecha ciclo
                    status = TOUR if na == V else SUBCICLO
                    break
                b = outro[v]
                # novo segmento a … u — v … b ; a e b são os extremos
                trail.append(~(a * V + outro[a]))
                trail.append(~(b * V + outro[b]))
                outro[a] = b
                outro[b] = a
                if simples and na < V - 1:
                    f = aresta[a * V + b]
                    if f >= 0 and fixed[f] == LIVRE:
                        fila.append((f, 0))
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

    # -- escolha de variável (idêntica a h4) -------------------------------
    def _escolher(self):
        grau = self.grau
        disp = self.disp
        melhor = -10**9
        cand = []
        for v in range(self.V):
            g = grau[v]
            d = disp[v]
            if d == g:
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
        return -1, 0

    # -- tour --------------------------------------------------------------
    def _completo(self):
        # Invariante: com status OK não há ciclo fixado (todo fechamento de
        # ciclo devolve TOUR ou SUBCICLO). Logo V arestas ativas com grau 2 em
        # todo vértice só ocorre logo após um TOUR, e o ciclo é único.
        if self.n_ativas != self.V:
            return False
        return all(g == 2 for g in self.grau)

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

    # -- backtracking (idêntico a h4) -------------------------------------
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


def resolver(n, K, seed, simples=True):
    """simples=True: H2 completa (segmentos + regra do grafo simples).
    simples=False: só a troca union-find → mapa de extremos (mesma árvore de h4)."""
    if n < 6:
        raise ValueError("n deve ser ≥ 6")
    if K <= 0:
        return [], 0
    m = _Motor(n, seed, simples)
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
