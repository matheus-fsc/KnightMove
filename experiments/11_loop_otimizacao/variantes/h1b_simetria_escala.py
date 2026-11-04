"""h1b_simetria_escala.py — H1b: H1 (lex-leader D₄) com medida de escala honesta.

Parte de h1_simetria_d4 (commit 115f78b), que por sua vez usa o motor de
h4_bitset_trail sem mudança na propagação/escolha/desfazer. Opção (b) da
H1b: `resolver` SEMPRE expande cada folha nas 8 imagens (o 6×6 continua
exato, 9862) e nada no que é devolvido depende de K além do corte em K
tours. A medida de escala honesta fica em `resolver_instrumentado`, fora do
caminho do harness.

O que muda em relação a h1_simetria_d4
--------------------------------------
1. Escolha de S (por argumento, abaixo): as órbitas que tocam
   W = D₄·(0,1) vêm primeiro. Em 8×8 isso coincide com as 3 primeiras de
   h1; em 6×6 a 3ª órbita de h1 era (0,2)-(1,4), aqui é (0,1)-(2,2).
2. Custo da expansão: a sequência de vértices é montada uma vez por folha;
   cada imagem é a mesma sequência com os vértices permutados por g. A
   saída (como conjunto de ciclos não direcionados) e a árvore não mudam.
3. Instrumentação (contadores inteiros em folhas e nós da fase S).

Quebra de simetria (igual a H1)
-------------------------------
S é união de órbitas de arestas sob D₄, em ordem fixa s_0..s_{m-1}; padrão
x_T = ([s_j ∈ T])_j. Só se aceita ramo com x ≥_lex x∘g para todo g. Uma
fase de ramificação sobre S (nós contados) poda prefixos já violados; com S
decidido roda a busca de h4. Completude: para todo tour T, a imagem g*·T de
padrão máximo é lex-leader e é encontrada; T está entre as 8 imagens dela.
Cada folha é expandida nas 8 imagens, deduplicadas como conjunto de arestas
(cobre os 13 autossimétricos e órbitas achadas por mais de uma folha).

Nós: chamada de `_fixar` numa aresta de ramificação (fase S ou busca
principal), mesma definição de fix_and_propagate da referência.

Escolha de `orbitas` = 3 (argumento estrutural)
------------------------------------------------
Os cantos têm grau 2: a propagação inicial já fixa suas duas arestas, que
não carregam informação. Os vizinhos de canto na borda, W = D₄·(0,1) =
{(0,1),(1,0),(0,n−2),...}, têm grau 3 para todo n ≥ 6 e formam uma órbita
REGULAR de D₄ (8 vértices, estabilizador trivial). Num tour, cada w ∈ W usa
exatamente 2 das suas 3 arestas, então o estado local de w é uma das 3
escolhas de aresta descartada, e o estado de W é uma 3-coloração de um
conjunto onde D₄ age livremente. As 3 arestas de (0,1) estão em 3 órbitas
distintas de tamanho 8 (n par: nenhuma aresta de cavalo é fixada por
elemento não trivial de D₄), e essas 3 órbitas = todas as arestas de W.
Logo `orbitas=3` é o menor S, união de órbitas, que determina o estado
completo de uma órbita livre de vértices. Para uma coloração com
estabilizador trivial, o lex-leader é único e o corte é o fator 8 inteiro;
só 369 das 3^8 = 6561 colorações (5,6%, contagem exata) têm estabilizador
não trivial. Mais órbitas só ajudam essa fração residual, e cada órbita
extra é ramificada em ordem fixa (sem MRV) na fase S.
Observação: com 2 dessas órbitas decididas a 3ª é forçada por R2 (grau 2
em w), então orbitas=2 e orbitas=3 dão a MESMA árvore (ver tabela). O
padrão 3 foi mantido porque descreve o objeto (todas as arestas de W) sem
depender da propagação forçar a 3ª.

Varredura de documentação (NÃO usada para escolher o padrão), 6×6,
K=10^6, sementes fora do benchmark 101, 202, 303, 404 (somas das 4):

  orbitas |   nós  | nós fase S | folhas | folhas c/ padrão simétrico | tempo
  --------+--------+------------+--------+----------------------------+------
     0    | 155504 |        0   | 39448  | 39448                      | 4,04 s
     1    |  75256 |      456   | 15956  | 13208                      | 1,97 s
     2    |  27018 |     3904   |  5564  |  1028                      | 0,83 s
     3    |  27018 |     3904   |  5564  |  1028                      | 0,82 s
     4    |  26312 |    21328   |  5004  |   128                      | 0,83 s
     5    |  26626 |    23880   |  4992  |   104                      | 0,86 s
     6    |  26626 |    23880   |  4992  |   104                      | 0,88 s

Todas as linhas deram 9862 ciclos distintos por semente. Referência na
mesma máquina: h4_bitset_trail, semente 101, 38664 nós em 0,59 s; esta
variante, semente 101, 6784 nós em 0,22 s (h1_simetria_d4: 6574 nós, 0,29 s).
Tempos de um processo só, sem taskset; não são o número oficial.

Medida de escala (8×8, K=4000, sementes fora do benchmark)
-----------------------------------------------------------
  semente | h4 nós/tour | h1b nós/tour | h1b nós/folha | h1b nós/folha
          |             | (harness vê) | (expandindo)  | (expandir=False,
          |             |              |               |  4000 folhas)
  --------+-------------+--------------+---------------+-----------------
    101   |   3,6467    |   0,4208     |   3,3660      |   3,5365
    202   |   4,2278    |   0,4848     |   3,8780      |   3,6867
    303   |   3,7890    |   0,4198     |   3,3580      |   3,5390
    404   |   3,6370    |   0,4703     |   3,7620      |   3,6500

Nas 4 sementes, com expansão, foram 500 folhas e cada uma rendeu 8 tours
novos (tours/folha = 8,0); a fase S gastou 16 nós. TODAS as folhas da
amostra tinham padrão em S com estabilizador não trivial: com K=4000 a busca
em profundidade não sai do 1º sub-ramo de S, cujo padrão é simétrico. Ou
seja, no 8×8 amostral a quebra de simetria não poda nada, e a queda de
nós/tour visível ao harness vem da expansão (custo zero de nó), não da busca.
Ganho e veredito são do auditor.

Instrumentação
--------------
`resolver_instrumentado(n, K, seed, orbitas=3, expandir=True)` devolve um
dict (ver a função) com nos, nos_s, folhas, tours_por_folha, nos_por_folha,
nos_por_tour, histograma de tours novos por folha etc. Com expandir=False a
busca para em K folhas e devolve só representantes: nós/folha comparável a
nós/tour do baseline com o mesmo tamanho de amostra. `resolver` e
`resolver_param` não usam essa opção.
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
        self.perm_v = _simetrias(n)
        for p in self.perm_v:
            pe = []
            for a, b in ep:
                x, y = p[a], p[b]
                pe.append(idx[(x, y) if x < y else (y, x)])
            self.perm_e.append(pe)

        # saída deduplicada
        self.saida = []
        self.vistos = set()
        self.K = 0
        # expandir=False só é usado por resolver_instrumentado (medida da
        # busca sem a expansão); resolver() sempre expande.
        self.expandir = True
        # instrumentação: só contadores inteiros tocados em folhas e nos nós
        # da fase S; não alteram a árvore nem a saída.
        self.nos_s = 0              # nós gastos na fase S (incluídos em nos)
        self.folhas = 0             # tours completos aceitos (representantes)
        self.folhas_rejeitadas = 0  # tours completos podados pelo lex no fim
        self.folhas_padrao_sim = 0  # representantes cujo padrão em S tem
                                    # estabilizador não trivial
        self.novos_por_folha = {}   # histograma: tours novos -> nº de folhas

    # -- conjunto S de quebra de simetria ---------------------------------
    def _conjunto_s(self, orbitas):
        """União das `orbitas` primeiras órbitas de arestas sob D₄, ignorando
        as órbitas já totalmente decididas pela propagação inicial (arestas
        dos cantos). Ordem das órbitas (diferente de h1_simetria_d4):
          1. primeiro as órbitas que tocam a órbita de vértices W = D₄·(0,1)
             (os 8 vértices de grau 3 vizinhos de canto; ver docstring);
          2. depois, distância somada dos extremos ao canto mais próximo;
          3. desempate pelo menor índice de aresta da órbita."""
        n = self.n
        m = n - 1
        E = self.E

        def dist(v):
            r, c = divmod(v, n)
            return min(r, m - r) + min(c, m - c)

        W = set()
        for p in _simetrias(n):
            W.add(p[0 * n + 1])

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
            toca_w = any(self.eu[x] in W or self.ev[x] in W for x in orb)
            chave = (0 if toca_w else 1,
                     min(dist(self.eu[x]) + dist(self.ev[x]) for x in orb), orb[0])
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
        """Registra o tour atual (uma folha de busca) e, se expandir, suas
        imagens sob D₄, deduplicadas como conjunto de arestas (ciclo não
        direcionado).

        Diferença de custo para h1_simetria_d4 (a saída, como conjunto de
        ciclos, é a mesma): a sequência de vértices é montada uma vez, para
        a folha, e cada imagem é a mesma sequência com os vértices
        permutados (g leva tour fechado em tour fechado), em vez de
        reconstruir a sequência a partir da máscara para cada imagem."""
        fixed = self.fixed
        ativas = [e for e in range(self.E) if fixed[e] == ATIVA]
        vistos = self.vistos
        saida = self.saida
        antes = len(saida)
        self.folhas += 1
        if self.S:
            x = self._padrao(True)
            if len(self.gS) < 7 or any(
                    all(x[j] == x[gs[j]] for j in range(len(x))) for gs in self.gS):
                self.folhas_padrao_sim += 1
        else:
            self.folhas_padrao_sim += 1
        base = None
        perms = self.perm_e if self.expandir else self.perm_e[:1]
        for i, pe in enumerate(perms):
            mascara = 0
            for e in ativas:
                mascara |= 1 << pe[e]
            if mascara in vistos:
                continue
            vistos.add(mascara)
            if base is None:
                # perm_e[0] é a identidade: a 1ª imagem nova pode não ser a
                # identidade (se a folha já foi gerada por outra folha), então
                # a base é sempre a sequência da folha, montada uma vez.
                mascara0 = 0
                for e in ativas:
                    mascara0 |= 1 << e
                base = self._sequencia(mascara0)
            if i == 0:
                saida.append(base)
            else:
                p = self.perm_v[i]
                saida.append([p[v] for v in base])
            if len(saida) >= self.K:
                break
        k = len(saida) - antes
        self.novos_por_folha[k] = self.novos_por_folha.get(k, 0) + 1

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
        if self._completo():
            if self._lex_ok(self._padrao(True)):
                self._emitir()
            else:
                self.folhas_rejeitadas += 1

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
            self.nos_s += 1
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


def _rodar(n, K, seed, orbitas, expandir):
    if n < 6:
        raise ValueError("n deve ser ≥ 6")
    m = _Motor(n, seed)
    m.K = K
    m.expandir = expandir
    if K <= 0:
        return m
    st = m._propagar_inicial()
    if st in (CONTRADICAO, SUBCICLO):
        return m
    m._conjunto_s(orbitas)
    if st == TOUR:
        m._tour_lex()
        return m
    if m._lex_ok(m._padrao(False)):
        m._fase_s(0)
    return m


def resolver_param(n, K, seed, orbitas=ORBITAS_PADRAO):
    """Como resolver(), com o número de órbitas de S exposto."""
    if K <= 0:
        return [], 0
    m = _rodar(n, K, seed, orbitas, True)
    return m.saida[:K], m.nos


def resolver(n, K, seed):
    """Contrato do harness: sempre expande nas 8 imagens (opção (b) da H1b)."""
    return resolver_param(n, K, seed)


def resolver_instrumentado(n, K, seed, orbitas=ORBITAS_PADRAO, expandir=True):
    """Fora do caminho medido pelo harness. Devolve um dict com:
      tours, nos            : o mesmo que resolver_param (com expandir=True)
      nos_s, nos_busca      : nós da fase S e da busca principal (somam nos)
      folhas                : folhas de busca = tours completos aceitos pelo
                              lex-leader (cada uma é encontrada pela busca)
      folhas_rejeitadas     : tours completos achados e podados pelo lex no fim
      folhas_padrao_sim     : folhas cujo padrão em S tem estabilizador ≠ {e}
      novos_por_folha       : histograma {tours novos: nº de folhas}
      nos_por_folha         : nos / folhas      (custo de busca por folha)
      tours_por_folha       : len(tours) / folhas (ganho da expansão)
      nos_por_tour          : nos / len(tours)  (o número que o harness vê)
    Com expandir=False a busca para em K FOLHAS e devolve só os
    representantes (sem imagens): mede nós/folha num tamanho de amostra
    igual ao do baseline (K tours = K folhas lá)."""
    if K <= 0:
        return {'tours': [], 'nos': 0}
    m = _rodar(n, K, seed, orbitas, expandir)
    tours = m.saida[:K]
    f = m.folhas
    return {
        'tours': tours, 'nos': m.nos, 'nos_s': m.nos_s, 'nos_busca': m.nos - m.nos_s,
        'folhas': f, 'folhas_rejeitadas': m.folhas_rejeitadas,
        'folhas_padrao_sim': m.folhas_padrao_sim,
        'novos_por_folha': dict(sorted(m.novos_por_folha.items())),
        'nos_por_folha': m.nos / f if f else float('nan'),
        'tours_por_folha': len(tours) / f if f else float('nan'),
        'nos_por_tour': m.nos / len(tours) if tours else float('nan'),
        'orbitas': orbitas, 'tamanho_s': len(m.S) if hasattr(m, 'S') else 0,
        'expandir': expandir,
    }
