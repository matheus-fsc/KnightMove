"""h1_simetria_d4.py — H1: quebra de simetria D₄ durante a busca (lex-leader).

Construída sobre h4_bitset_trail (motor copiado abaixo, inalterado na parte
de propagação/escolha/desfazer). O que muda:

Quebra de simetria
------------------
Seja S um conjunto de arestas fechado sob D₄ (união de órbitas inteiras de
arestas, escolhidas perto dos cantos; ver `_conjunto_s`), em ordem fixa
s_0, ..., s_{m-1}. O padrão de um tour T é x_T = ([s_j ∈ T])_j ∈ {0,1}^m.
Para g ∈ D₄, x_{gT}(s) = x_T(g⁻¹ s), então {x_{gT} : g} = {x_T ∘ g : g}.

Restrição lex-leader (máximo): só se aceita um ramo cujo padrão satisfaça
x ≥_lex x ∘ g para todo g ∈ D₄.

  * Durante a busca: antes da busca principal, uma fase de ramificação
    percorre as arestas de S na ordem fixa (cada tentativa de valor conta
    como nó, igual a fix_and_propagate). Após cada fixação + propagação, a
    checagem parcial compara x e x∘g posição a posição enquanto ambas as
    posições estão decididas; se aparece x_j < (x∘g)_j antes de qualquer
    x_j > (x∘g)_j, nenhuma completação é lex-leader e o ramo é podado.
    Quando todo S está decidido, a checagem é completa e a busca principal
    (idêntica a h4) roda naquele sub-problema.
  * Completude: para todo tour T, escolha g* que maximiza x_T ∘ g; então
    T' = g*·T (que é tour, pois D₄ preserva o grafo do cavalo) tem padrão
    x_T ∘ g* e, para todo h, x_{T'} ∘ h = x_T ∘ (g* h) ≤ x_{T'}. Logo T' é
    lex-leader, nunca é podado (a poda parcial só corta prefixos já
    violados; a propagação é sólida) e é encontrado. T está entre as 8
    imagens de T'.
  * Expansão: cada tour encontrado gera suas 8 imagens, deduplicadas como
    conjunto de arestas (ciclo não direcionado). Isso cobre os tours
    autossimétricos (órbita < 8) e os casos em que o padrão tem
    estabilizador não trivial (dois representantes da mesma órbita).

K limita o número de tours DISTINTOS devolvidos; a busca para assim que a
expansão atinge K.

Nós: uma chamada de `_fixar` numa aresta de ramificação (fase S ou busca
principal); mesma definição de fix_and_propagate da referência.

Parâmetro: `orbitas` (número de órbitas de arestas em S, padrão 3).
`resolver(n, K, seed)` usa o padrão; `resolver_param(n, K, seed, orbitas)`
expõe o parâmetro. Com orbitas=0 não há quebra (S vazio), apenas expansão.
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

ORBITAS_PADRAO = 3


def _simetrias(n):
    """As 8 simetrias do tabuleiro como permutações de vértices."""
    m = n - 1
    fs = [
        lambda r, c: (r, c),
        lambda r, c: (c, m - r),
        lambda r, c: (m - r, m - c),
        lambda r, c: (m - c, r),
        lambda r, c: (r, m - c),
        lambda r, c: (m - r, c),
        lambda r, c: (c, r),
        lambda r, c: (m - c, m - r),
    ]
    perms = []
    for f in fs:
        p = [0] * (n * n)
        for r in range(n):
            for c in range(n):
                rr, cc = f(r, c)
                p[r * n + c] = rr * n + cc
        perms.append(p)
    return perms


class _Motor:
    def __init__(self, n, seed):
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

        # simetrias: permutação de arestas por elemento de D₄
        idx = {(a, b): i for i, (a, b) in enumerate(ep)}
        self.perm_e = []
        for p in _simetrias(n):
            pe = []
            for a, b in ep:
                x, y = p[a], p[b]
                pe.append(idx[(x, y) if x < y else (y, x)])
            self.perm_e.append(pe)

        # saída deduplicada
        self.saida = []
        self.vistos = set()
        self.K = 0

    # -- conjunto S de quebra de simetria ---------------------------------
    def _conjunto_s(self, orbitas):
        """União das `orbitas` primeiras órbitas de arestas sob D₄, ordenadas
        pela distância ao canto mais próximo, ignorando as órbitas já
        totalmente decididas pela propagação inicial (arestas dos cantos)."""
        n = self.n
        m = n - 1
        E = self.E

        def dist(v):
            r, c = divmod(v, n)
            return min(r, m - r) + min(c, m - c)

        vistas = [False] * E
        orbs = []
        for e in range(E):
            if vistas[e]:
                continue
            orb = sorted({pe[e] for pe in self.perm_e})
            for x in orb:
                vistas[x] = True
            if all(self.fixed[x] != LIVRE for x in orb):
                continue
            chave = (min(dist(self.eu[x]) + dist(self.ev[x]) for x in orb), orb[0])
            orbs.append((chave, orb))
        orbs.sort()
        S = []
        for _, orb in orbs[:orbitas]:
            S.extend(orb)
        self.S = S
        pos = {s: j for j, s in enumerate(S)}
        # para cada g: gS[j] = posição de g(s_j) em S  (x∘g)_j = x[gS[j]]
        self.gS = []
        for pe in self.perm_e[1:]:
            gs = [pos[pe[s]] for s in S]
            if gs != list(range(len(S))):
                self.gS.append(gs)

    def _padrao(self, completo):
        """Padrão em S: 1 ativa, 0 inativa, None indecisa (ou 0 se completo)."""
        fixed = self.fixed
        if completo:
            return [1 if fixed[s] == ATIVA else 0 for s in self.S]
        out = []
        for s in self.S:
            f = fixed[s]
            out.append(None if f == LIVRE else (1 if f == ATIVA else 0))
        return out

    def _lex_ok(self, x):
        """False se já está decidido que x <_lex x∘g para algum g."""
        for gs in self.gS:
            for j in range(len(x)):
                a = x[j]
                b = x[gs[j]]
                if a is None or b is None:
                    break
                if a != b:
                    if a < b:
                        return False
                    break
        return True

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

    def _sequencia(self, mascara):
        V = self.V
        nb = [[] for _ in range(V)]
        eu = self.eu
        ev = self.ev
        m = mascara
        while m:
            b = m & -m
            e = b.bit_length() - 1
            nb[eu[e]].append(ev[e])
            nb[ev[e]].append(eu[e])
            m ^= b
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

    def _emitir(self):
        """Registra o tour atual e suas imagens sob D₄ (sem repetição)."""
        fixed = self.fixed
        ativas = [e for e in range(self.E) if fixed[e] == ATIVA]
        vistos = self.vistos
        for pe in self.perm_e:
            mascara = 0
            for e in ativas:
                mascara |= 1 << pe[e]
            if mascara in vistos:
                continue
            vistos.add(mascara)
            self.saida.append(self._sequencia(mascara))
            if len(self.saida) >= self.K:
                return

    def _cheio(self):
        return len(self.saida) >= self.K

    # -- backtracking principal (igual a h4, saída via _emitir) ------------
    def _bt(self):
        if self._cheio():
            return True
        e, first = self._escolher()
        if e == -1:
            if self._completo():
                self._emitir()
            return self._cheio()
        for val in (first, 1 - first):
            marca = len(self.trail)
            st = self._fixar(e, val)
            if st == OK:
                if self._bt():
                    self._desfazer(marca)
                    return True
            elif st == TOUR:
                if self._completo():
                    self._emitir()
                if self._cheio():
                    self._desfazer(marca)
                    return True
            self._desfazer(marca)
        return self._cheio()

    # -- fase de quebra de simetria sobre S --------------------------------
    def _tour_lex(self):
        """Tour completo achado: só emite se o padrão for lex-leader."""
        if self._completo() and self._lex_ok(self._padrao(True)):
            self._emitir()

    def _fase_s(self, i):
        if self._cheio():
            return True
        S = self.S
        while i < len(S) and self.fixed[S[i]] != LIVRE:
            i += 1
        if i == len(S):
            return self._bt()
        e = S[i]
        first = self.prim[e]
        for val in (first, 1 - first):
            marca = len(self.trail)
            st = self._fixar(e, val)
            if st == OK:
                if self._lex_ok(self._padrao(False)):
                    if self._fase_s(i + 1):
                        self._desfazer(marca)
                        return True
            elif st == TOUR:
                self._tour_lex()
                if self._cheio():
                    self._desfazer(marca)
                    return True
            self._desfazer(marca)
        return self._cheio()


def resolver_param(n, K, seed, orbitas=ORBITAS_PADRAO):
    if n < 6:
        raise ValueError("n deve ser ≥ 6")
    if K <= 0:
        return [], 0
    m = _Motor(n, seed)
    m.K = K
    st = m._propagar_inicial()
    if st in (CONTRADICAO, SUBCICLO):
        return [], m.nos
    m._conjunto_s(orbitas)
    if st == TOUR:
        m._tour_lex()
        return m.saida[:K], m.nos
    if m._lex_ok(m._padrao(False)):
        m._fase_s(0)
    return m.saida[:K], m.nos


def resolver(n, K, seed):
    return resolver_param(n, K, seed)
