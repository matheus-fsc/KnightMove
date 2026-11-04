"""h7_buckets_mrv.py — H7: candidatos do MRV mantidos em buckets (bitmasks) por pontuação.

Base: variantes/h2_contracao_caminhos.py (copiado; propagação, regra do grafo
simples, segmentos, backtracking e extração idênticos). Muda só COMO o
`_escolher` encontra os candidatos; a árvore e o consumo do RNG são os do h2.

Critério do h2 (reproduzido literalmente): candidato = vértice com
disp != grau; pontuação s = 100·grau − disp; candidatos = os de s máximo, em
ordem crescente de vértice; se houver mais de um, sorteia
cand[rng.integers(len(cand))]; depois a primeira aresta livre de adj_pri[vs]
(ordem de prioridade f∞, desempate estável pela ordem de adj_edges). O f∞ só
entra na escolha da aresta dentro do vértice sorteado, não na escolha do
vértice, então buckets por (grau, disp) bastam para a equivalência.

Estrutura: bk[grau*16 + disp] é o bitmask dos vértices com aquele par
(grau, disp). Todo vértice está em exatamente um bucket; cada mudança de grau
ou disp (fixação em 1 ou 0 na propagação — inclusive as remoções da regra do
grafo simples do H2, que passam pela mesma fila — e cada reversão no
`_desfazer`) move o bit com dois XORs. Como (grau, disp) determina s de forma
única (disp ∈ 0..8), `_escolher` percorre os pares em ordem decrescente de s
(lista pré-computada) e para no primeiro bucket não vazio: os candidatos são
os bits desse bucket, em ordem crescente, igual à lista do h2. No ponto fixo
OK em que `_escolher` é chamado, disp != grau ⇔ grau ∈ {0,1} e disp ∈ 2..8
(ver __init__), então só esses 14 buckets são percorridos. grau 3 e disp 1
só aparecem em estados de contradição (desfeitos em seguida); o vetor tem
4×16 posições para o XOR não sair dele.

Referência da técnica (adaptação, não citação de MRV): Briggs & Torczon (1993),
"An efficient representation for sparse sets", ACM LOPLAS 2(1–4):59–69;
le Clément de Saint-Marcq, Schaus, Solnon & Lecoutre (2013), "Sparse-Sets for
Domain Implementation", TRICS.

Representação: para os buckets custarem só dois XORs por extremo, grau[] e
disp[] do h2 viram uma chave única ch[v] = 16·grau + disp, que é o próprio
índice do bucket (grau = ch >> 4, disp = ch & 15).

Nós: mesma definição do h2 (uma chamada de `_fixar` numa aresta de ramificação).

Observação do implementador (medida informal, não é o veredito): mesma árvore
do h2 semente a semente, mas mais lenta. Sob cProfile no 6×6 semente 0,
`_escolher` do h2 é ~5% do tempo (12719 chamadas, uma por nó interno),
enquanto a manutenção dos buckets cai em `_propagar`/`_desfazer`, que já são
~70% e processam muito mais eventos que nós.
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
        # chave por vértice: ch[v] = 16·grau(v) + disp(v) (substitui grau[] e disp[] do h2)
        self.ch = list(self.total)
        self.outro = list(range(V))          # extremo oposto do segmento (aresta virtual)
        self.n_ativas = 0
        # buckets do MRV: bk[g*16 + d] = bitmask dos vértices com grau g e disp d
        bk = [0] * (4 * 16)
        for v in range(V):
            bk[self.total[v]] |= 1 << v          # grau 0
        self.bk = bk
        # Pares (g, d) que podem ter candidato quando _escolher é chamado (ponto
        # fixo da propagação com status OK): grau ≤ 2 e grau 2 ⇒ disp 2 (R2
        # desativou o resto); grau ≤ 1 ⇒ disp ≥ 2 (senão CONTRADICAO). Logo
        # disp != grau ⇔ grau ∈ {0,1} e disp ∈ 2..8. Ordem decrescente de
        # s = 100·g − d, como o h2.
        pares = [(g, d) for g in (0, 1) for d in range(2, 9)]
        pares.sort(key=lambda gd: -(100 * gd[0] - gd[1]))
        self.ordem_bk = [g * 16 + d for g, d in pares]
        # trail: e >= 0 → fixação da aresta e; e < 0 → ~(a*V + valor antigo de outro[a])
        self.trail = []
        self.nos = 0

    # -- desfazer ---------------------------------------------------------
    def _desfazer(self, marca):
        trail = self.trail
        fixed = self.fixed
        ch = self.ch
        bk = self.bk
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
            bu = 1 << u
            bv = 1 << v
            ku = ch[u]
            kv = ch[v]
            bk[ku] ^= bu
            bk[kv] ^= bv
            if fixed[x] == ATIVA:
                ku -= 16
                kv -= 16
                self.n_ativas -= 1
            else:
                ku += 1
                kv += 1
            ch[u] = ku
            ch[v] = kv
            bk[ku] ^= bu
            bk[kv] ^= bv
            fixed[x] = LIVRE
            livre |= 1 << x
        self.livre = livre

    # -- propagação R2 + segmentos ----------------------------------------
    def _propagar(self, fila):
        fixed = self.fixed
        ch = self.ch
        bk = self.bk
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
            bu = 1 << u
            bv = 1 << v
            ku = ch[u]
            kv = ch[v]
            bk[ku] ^= bu
            bk[kv] ^= bv
            if val == 1:
                fixed[e] = ATIVA
                na = self.n_ativas + 1
                self.n_ativas = na
                ku += 16
                kv += 16
                ch[u] = ku
                ch[v] = kv
                bk[ku] ^= bu
                bk[kv] ^= bv
                if ku >= 48 or kv >= 48:         # grau > 2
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
                ku -= 1
                kv -= 1
                ch[u] = ku
                ch[v] = kv
                bk[ku] ^= bu
                bk[kv] ^= bv
                if (ku & 15) < 2 or (kv & 15) < 2:   # disp < 2
                    status = CONTRADICAO
                    break
            # R2 nos dois extremos (ordem u, v; arestas em ordem crescente)
            for w, kw in ((u, ku), (v, kv)):
                if kw >= 32:                     # grau 2
                    m = adjmask[w] & livre
                    while m:
                        b = m & -m
                        fila.append(((b.bit_length() - 1), 0))
                        m ^= b
                elif (kw & 15) == 2:             # disp 2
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
            k = self.ch[v]
            if (k & 15) == 2 and k < 32:
                m = self.adjmask[v] & self.livre
                while m:
                    b = m & -m
                    fila.append((b.bit_length() - 1, 1))
                    m ^= b
        return self._propagar(fila)

    # -- escolha de variável: mesma regra do h2, lida dos buckets ------------
    def _escolher(self):
        bk = self.bk
        for k in self.ordem_bk:
            m = bk[k]
            if m:
                break
        else:
            return -1, 0
        if m & (m - 1) == 0:
            vs = m.bit_length() - 1
        else:
            # cand = bits de m em ordem crescente; sorteio idêntico ao h2
            i = int(self.rng.integers(m.bit_count()))
            for _ in range(i):
                m &= m - 1
            vs = (m & -m).bit_length() - 1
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
        return all((k >> 4) == 2 for k in self.ch)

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
