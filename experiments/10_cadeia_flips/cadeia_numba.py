"""cadeia_numba.py — Cadeia de flips (4-ciclos + hexágonos) em Numba, várias cadeias em paralelo.

Mesma cadeia de `referencia/cadeia.py` (handoff da fase anterior):
  - lista FIXA de ciclos C (4-ciclos e hexágonos), cada um com seus dois
    emparelhamentos alternados (m1, m2);
  - proposta: sorteia C uniformemente; se o tour contém m1 inteiro e nada de m2
    (ou o contrário), propõe tau ^ m1 ^ m2;
  - aceita se o resultado for um único ciclo hamiltoniano (e, na versão
    ponderada, com probabilidade de Metropolis min(1, λ^ΔK)).

Diferença de implementação (não de cadeia): a checagem "é um ciclo só" é O(1).
Cada cadeia mantém a ordem dos vértices no tour (`ordem`, `pos`). Um flip remove
m ∈ {2,3} arestas disjuntas, o que parte o tour em m arcos; seguindo as arestas
adicionadas de arco em arco, o resultado é um ciclo só ⟺ a volta visita os m
arcos. Só os flips aceitos (≈2%) pagam a reconstrução O(V) de `ordem`/`pos`.
`verifica_checagem_local` confere isso contra a caminhada completa.

Observáveis: até 32 conjuntos de arestas S_j, codificados como bits em
`obs_bits[e]`. A cadeia mantém cnt[j] = |tau ∩ S_j| incrementalmente. O peso de
Metropolis λ^K usa K = |τ ∩ A| + |B − τ| = cnt[0] + |B| − cnt[1]: arestas
proibidas A no bit 0 e forçadas B no bit 1 (só quando logl ≠ 0; com logl = 0 os
bits 0 e 1 são observáveis comuns).
"""

# --- bootstrap: torna core/ importavel a partir de qualquer subpasta ---
import sys as _sys, pathlib as _pathlib
for _anc in _pathlib.Path(__file__).resolve().parents:
    if (_anc / "core").is_dir() and (_anc / "pyproject.toml").exists():
        _sys.path.insert(0, str(_anc / "core"))
        break
# --- fim do bootstrap ---

import math
import numpy as np
from numba import njit, prange

from knight_tours import build_graph

U64 = np.uint64


# ---------------------------------------------------------------------------
# Grafo e lista de ciclos (Python puro, roda uma vez)
# ---------------------------------------------------------------------------

class Grafo:
    """Grafo do cavalo n×n com a MESMA numeração de arestas de core/knight_tours.build_graph."""

    def __init__(self, n):
        ctx = build_graph(n)
        self.n, self.V, self.E = n, ctx["V"], ctx["E"]
        self.ends = np.asarray(ctx["edge_endpoints"], dtype=np.int32)
        self.eid = {frozenset((int(u), int(w))): i for i, (u, w) in enumerate(self.ends)}
        self.adj = [set() for _ in range(self.V)]
        for u, w in self.ends:
            self.adj[u].add(int(w))
            self.adj[w].add(int(u))
        self.W = (self.E + 63) // 64  # palavras uint64 por máscara

    # -- tours ---------------------------------------------------------------
    def arestas_de_tour(self, t):
        """Sequência de vértices -> vetor uint8[E] de pertinência."""
        te = np.zeros(self.E, dtype=np.uint8)
        V = self.V
        for i in range(V):
            te[self.eid[frozenset((int(t[i]), int(t[(i + 1) % V])))]] = 1
        return te

    def empacota(self, te):
        """uint8[E] -> uint64[W] (bitmask)."""
        out = np.zeros(self.W, dtype=np.uint64)
        for e in np.flatnonzero(te):
            out[e >> 6] |= U64(1) << U64(e & 63)
        return out

    def desempacota(self, w):
        te = np.zeros(self.E, dtype=np.uint8)
        for e in range(self.E):
            te[e] = (int(w[e >> 6]) >> (e & 63)) & 1
        return te

    # -- modos de movimento ---------------------------------------------------
    def modo(self, sinal):
        """Vetor bool[E] das arestas do modo 'H+', 'H-', 'V+' ou 'V-'.
        H = 1 linha e 2 colunas; V = 2 linhas e 1 coluna; sinal = sinal de dr·dc."""
        n = self.n
        out = np.zeros(self.E, dtype=bool)
        for i, (u, w) in enumerate(self.ends):
            dr, dc = w // n - u // n, w % n - u % n
            nome = ("H" if abs(dr) == 1 else "V") + ("+" if dr * dc > 0 else "-")
            out[i] = nome == sinal
        return out

    # -- ciclos ---------------------------------------------------------------
    def ciclos(self, tamanhos=(4, 6)):
        """Retorna (c1, c2, kk): emparelhamentos alternados como índices de aresta.
        c1, c2: int32[nC, 3] (preenchidos com -1); kk: int32[nC] = 2 ou 3."""
        vistos = set()
        lista = []
        for L in tamanhos:
            for s in range(self.V):
                pilha = [(s, (s,))]
                while pilha:
                    x, cam = pilha.pop()
                    if len(cam) == L:
                        if s in self.adj[x] and cam[1] < cam[-1]:
                            es = [self.eid[frozenset((cam[k], cam[(k + 1) % L]))] for k in range(L)]
                            a, b = tuple(sorted(es[0::2])), tuple(sorted(es[1::2]))
                            chave = (min(a, b), max(a, b))
                            if chave not in vistos:
                                vistos.add(chave)
                                lista.append(chave)
                        continue
                    for y in self.adj[x]:
                        if y > s and y not in cam:
                            pilha.append((y, cam + (y,)))
        lista.sort()
        nC = len(lista)
        c1 = -np.ones((nC, 3), dtype=np.int32)
        c2 = -np.ones((nC, 3), dtype=np.int32)
        kk = np.zeros(nC, dtype=np.int32)
        for i, (a, b) in enumerate(lista):
            kk[i] = len(a)
            c1[i, :len(a)] = a
            c2[i, :len(b)] = b
        return c1, c2, kk


# ---------------------------------------------------------------------------
# RNG por cadeia: xoshiro256** com semente via splitmix64
# ---------------------------------------------------------------------------

@njit(inline="always")
def _rotl(x, k):
    return (x << U64(k)) | (x >> U64(64 - k))


@njit(inline="always")
def _proximo(s):
    r = _rotl(s[1] * U64(5), 7) * U64(9)
    t = s[1] << U64(17)
    s[2] ^= s[0]
    s[3] ^= s[1]
    s[1] ^= s[2]
    s[0] ^= s[3]
    s[2] ^= t
    s[3] = _rotl(s[3], 45)
    return r


@njit(inline="always")
def _uniforme(s):
    return float(_proximo(s) >> U64(11)) * (1.0 / 9007199254740992.0)


@njit(inline="always")
def _inteiro(s, m):
    """Inteiro em [0, m), m < 2^32 (multiplicação alta de Lemire; viés < m/2^32)."""
    return int(((_proximo(s) >> U64(32)) * U64(m)) >> U64(32))


def sementes_rng(semente, n_cadeias):
    """Estados xoshiro256** independentes via splitmix64."""
    estados = np.zeros((n_cadeias, 4), dtype=np.uint64)
    x = (semente * 0x9E3779B97F4A7C15 + 0x632BE59BD9B4E019) & 0xFFFFFFFFFFFFFFFF
    for c in range(n_cadeias):
        for j in range(4):
            x = (x + 0x9E3779B97F4A7C15) & 0xFFFFFFFFFFFFFFFF
            z = x
            z = ((z ^ (z >> 30)) * 0xBF58476D1CE4E5B9) & 0xFFFFFFFFFFFFFFFF
            z = ((z ^ (z >> 27)) * 0x94D049BB133111EB) & 0xFFFFFFFFFFFFFFFF
            estados[c, j] = z ^ (z >> 31)
    return estados


# ---------------------------------------------------------------------------
# Estado das cadeias
# ---------------------------------------------------------------------------

class Cadeias:
    """Estado de n_cadeias cadeias independentes (arrays contíguos por cadeia)."""

    def __init__(self, g, tours, obs_bits, semente, logl=None):
        nch = len(tours)
        self.g = g
        self.te = np.zeros((nch, g.E), dtype=np.uint8)
        self.nb = np.zeros((nch, g.V, 2), dtype=np.int32)
        self.ordem = np.zeros((nch, g.V), dtype=np.int32)
        self.pos = np.zeros((nch, g.V), dtype=np.int32)
        self.obs_bits = np.ascontiguousarray(obs_bits, dtype=np.uint32)
        self.nobs = int(max(1, int(self.obs_bits.max()).bit_length())) if self.obs_bits.any() else 1
        self.cnt = np.zeros((nch, self.nobs), dtype=np.int32)
        self.rng = sementes_rng(semente, nch)
        self.logl = np.zeros(nch) if logl is None else np.asarray(logl, dtype=np.float64).copy()
        self.aceitos = np.zeros(nch, dtype=np.int64)
        for c, t in enumerate(tours):
            self.define(c, g.arestas_de_tour(t))

    def define(self, c, te):
        g = self.g
        self.te[c] = te
        self.nb[c] = -1
        for e in np.flatnonzero(te):
            u, w = g.ends[e]
            for a, b in ((u, w), (w, u)):
                self.nb[c, a, 0 if self.nb[c, a, 0] == -1 else 1] = b
        _reconstroi_ordem(self.nb[c], self.ordem[c], self.pos[c])
        assert len(set(self.ordem[c].tolist())) == g.V, "tour inicial não é um ciclo hamiltoniano"
        for j in range(self.nobs):
            self.cnt[c, j] = int(((self.obs_bits[te.astype(bool)] >> j) & 1).sum())

    def mascaras(self):
        return np.array([self.g.empacota(t) for t in self.te])


@njit(cache=True)
def _reconstroi_ordem(nb, ordem, pos):
    V = ordem.shape[0]
    prev = -1
    x = 0
    for i in range(V):
        ordem[i] = x
        pos[x] = i
        y = nb[x, 0]
        if y == prev:
            y = nb[x, 1]
        prev = x
        x = y


# ---------------------------------------------------------------------------
# Um passo da cadeia
# ---------------------------------------------------------------------------

@njit(inline="always")
def _um_ciclo_apos_flip(rem, add, m, ends, ordem, pos):
    """Checagem O(1): remover rem[:m] e adicionar add[:m] deixa um ciclo só?"""
    V = ordem.shape[0]
    p = np.empty(3, dtype=np.int64)
    for i in range(m):
        u = ends[rem[i], 0]
        w = ends[rem[i], 1]
        pu = pos[u]
        pw = pos[w]
        lo = min(pu, pw)
        hi = max(pu, pw)
        p[i] = V - 1 if (lo == 0 and hi == V - 1) else lo
    # ordena p[:m] (m <= 3)
    if m == 3:
        if p[0] > p[1]:
            p[0], p[1] = p[1], p[0]
        if p[1] > p[2]:
            p[1], p[2] = p[2], p[1]
        if p[0] > p[1]:
            p[0], p[1] = p[1], p[0]
    elif p[0] > p[1]:
        p[0], p[1] = p[1], p[0]
    ini = np.empty(3, dtype=np.int64)
    fim = np.empty(3, dtype=np.int64)
    for j in range(m):
        ini[j] = ordem[(p[j] + 1) % V]
        fim[j] = ordem[p[(j + 1) % m]]
    cur = fim[0]
    cont = 1
    for _ in range(m + 1):
        # aresta adicionada incidente a cur
        y = -1
        for i in range(m):
            a = ends[add[i], 0]
            b = ends[add[i], 1]
            if a == cur:
                y = b
                break
            if b == cur:
                y = a
                break
        j = -1
        for jj in range(m):
            if ini[jj] == y:
                j = jj
                cur = fim[jj]
                break
            if fim[jj] == y:
                j = jj
                cur = ini[jj]
                break
        if j == 0:
            return cont == m
        cont += 1
    return False


@njit(inline="always")
def _passo(c1, c2, kk, ends, obs_bits, logl, te, nb, ordem, pos, cnt, s):
    """Uma proposta. Retorna 1 se aceita."""
    nC = kk.shape[0]
    k = _inteiro(s, nC)
    m = kk[k]
    ok1 = True
    ok2 = True
    for i in range(m):
        if te[c1[k, i]] == 0:
            ok1 = False
        if te[c2[k, i]] != 0:
            ok1 = False
        if te[c2[k, i]] == 0:
            ok2 = False
        if te[c1[k, i]] != 0:
            ok2 = False
    if ok1:
        rem = c1[k]
        add = c2[k]
    elif ok2:
        rem = c2[k]
        add = c1[k]
    else:
        return 0
    if logl != 0.0:
        dK = 0
        for i in range(m):
            # K = |τ ∩ A| + |B \ τ|: A (proibidas) no bit 0, B (forçadas) no bit 1
            ba = np.int64(obs_bits[add[i]])
            br = np.int64(obs_bits[rem[i]])
            dK += ((ba & 1) - ((ba >> 1) & 1)) - ((br & 1) - ((br >> 1) & 1))
        if dK > 0 and _uniforme(s) >= math.exp(logl * dK):
            return 0
    if not _um_ciclo_apos_flip(rem, add, m, ends, ordem, pos):
        return 0
    # aplica
    nobs = cnt.shape[0]
    for i in range(m):
        e = rem[i]
        te[e] = 0
        u = ends[e, 0]
        w = ends[e, 1]
        if nb[u, 0] == w:
            nb[u, 0] = -1
        else:
            nb[u, 1] = -1
        if nb[w, 0] == u:
            nb[w, 0] = -1
        else:
            nb[w, 1] = -1
        b = np.int64(obs_bits[e])
        for j in range(nobs):
            cnt[j] -= (b >> j) & 1
    for i in range(m):
        e = add[i]
        te[e] = 1
        u = ends[e, 0]
        w = ends[e, 1]
        if nb[u, 0] == -1:
            nb[u, 0] = w
        else:
            nb[u, 1] = w
        if nb[w, 0] == -1:
            nb[w, 0] = u
        else:
            nb[w, 1] = u
        b = np.int64(obs_bits[e])
        for j in range(nobs):
            cnt[j] += (b >> j) & 1
    _reconstroi_ordem(nb, ordem, pos)
    return 1


# ---------------------------------------------------------------------------
# Laços paralelos
# ---------------------------------------------------------------------------

@njit(parallel=True, nogil=True, cache=True)
def _corre_obs(c1, c2, kk, ends, obs_bits, logl, te, nb, ordem, pos, cnt, rng,
               n_passos, a_cada, reg, aceitos):
    """reg: int32[nch, n_passos // a_cada, nobs]; registra cnt depois de cada bloco de a_cada propostas."""
    nch = te.shape[0]
    for c in prange(nch):
        # cópias locais: evita false sharing entre cadeias vizinhas na mesma linha de cache
        s = rng[c].copy()
        cn = cnt[c].copy()
        r = 0
        ac = 0
        for t in range(n_passos):
            ac += _passo(c1, c2, kk, ends, obs_bits, logl[c], te[c], nb[c], ordem[c], pos[c], cn, s)
            if a_cada > 0 and (t + 1) % a_cada == 0 and r < reg.shape[1]:
                for j in range(cn.shape[0]):
                    reg[c, r, j] = cn[j]
                r += 1
        rng[c, :] = s
        cnt[c, :] = cn
        aceitos[c] += ac


@njit(parallel=True, nogil=True, cache=True)
def _corre_mascaras(c1, c2, kk, ends, obs_bits, logl, te, nb, ordem, pos, cnt, rng,
                    n_passos, a_cada, out, aceitos):
    """out: uint64[nch, n_passos // a_cada, W]; grava o tour empacotado a cada a_cada propostas."""
    nch = te.shape[0]
    E = te.shape[1]
    for c in prange(nch):
        s = rng[c].copy()
        cn = cnt[c].copy()
        r = 0
        ac = 0
        for t in range(n_passos):
            ac += _passo(c1, c2, kk, ends, obs_bits, logl[c], te[c], nb[c], ordem[c], pos[c], cn, s)
            if (t + 1) % a_cada == 0 and r < out.shape[1]:
                for w in range(out.shape[2]):
                    out[c, r, w] = U64(0)
                for e in range(E):
                    if te[c, e]:
                        out[c, r, e >> 6] |= U64(1) << U64(e & 63)
                r += 1
        rng[c, :] = s
        cnt[c, :] = cn
        aceitos[c] += ac


class Motor:
    """Junta grafo + lista de ciclos + cadeias; interface de alto nível."""

    def __init__(self, n, tours, obs_bits=None, semente=0, tamanhos=(4, 6), logl=None):
        self.g = Grafo(n)
        self.c1, self.c2, self.kk = self.g.ciclos(tamanhos)
        if obs_bits is None:
            obs_bits = np.zeros(self.g.E, dtype=np.uint32)
        self.ch = Cadeias(self.g, tours, obs_bits, semente, logl)

    def _args(self):
        ch = self.ch
        return (self.c1, self.c2, self.kk, self.g.ends, ch.obs_bits, ch.logl,
                ch.te, ch.nb, ch.ordem, ch.pos, ch.cnt, ch.rng)

    def corre(self, n_passos, a_cada=0):
        """Roda n_passos propostas em cada cadeia. Retorna registros de cnt (ou None)."""
        nch = self.ch.te.shape[0]
        nreg = n_passos // a_cada if a_cada > 0 else 0
        reg = np.zeros((nch, nreg, self.ch.nobs), dtype=np.int32)
        _corre_obs(*self._args(), n_passos, a_cada, reg, self.ch.aceitos)
        return reg if a_cada > 0 else None

    def corre_em(self, n_passos, a_cada, reg):
        """Como corre(), mas grava em reg pré-alocado int32[nch, n_passos // a_cada, nobs] (sem alocar)."""
        _corre_obs(*self._args(), n_passos, a_cada, reg, self.ch.aceitos)

    def amostra_mascaras(self, n_passos, a_cada):
        nch = self.ch.te.shape[0]
        out = np.zeros((nch, n_passos // a_cada, self.g.W), dtype=np.uint64)
        _corre_mascaras(*self._args(), n_passos, a_cada, out, self.ch.aceitos)
        return out


# ---------------------------------------------------------------------------
# Verificação da checagem local contra a caminhada completa
# ---------------------------------------------------------------------------

@njit(cache=True)
def _caminhada_completa(te, ends, inc, V):
    """Referência: o subgrafo te (grau 2 em todo vértice) é um ciclo só?"""
    prev = -1
    x = 0
    for passos in range(1, V + 2):
        nxt = -1
        for k in range(inc.shape[1]):
            e = inc[x, k]
            if e < 0:
                break
            if te[e]:
                y = ends[e, 0] if ends[e, 1] == x else ends[e, 1]
                if y != prev:
                    nxt = y
                    break
        if nxt < 0:
            return False
        prev = x
        x = nxt
        if x == 0:
            return passos == V
    return False


@njit(cache=True)
def _confere(c1, c2, kk, ends, inc, te, ordem, pos):
    """Para todos os ciclos aplicáveis ao tour atual, compara checagem local × caminhada. Retorna (aplicáveis, divergências)."""
    V = ordem.shape[0]
    apl = 0
    div = 0
    for k in range(kk.shape[0]):
        m = kk[k]
        for o in range(2):
            rem = c1[k] if o == 0 else c2[k]
            add = c2[k] if o == 0 else c1[k]
            ok = True
            for i in range(m):
                if te[rem[i]] == 0 or te[add[i]] != 0:
                    ok = False
            if not ok:
                continue
            apl += 1
            loc = _um_ciclo_apos_flip(rem, add, m, ends, ordem, pos)
            t2 = te.copy()
            for i in range(m):
                t2[rem[i]] = 0
                t2[add[i]] = 1
            if loc != _caminhada_completa(t2, ends, inc, V):
                div += 1
    return apl, div


def verifica_checagem_local(motor, n_estados=200, passos_entre=50):
    """Percorre a cadeia e, em n_estados tours, confere TODOS os flips aplicáveis."""
    g = motor.g
    inc = -np.ones((g.V, 8), dtype=np.int32)
    grau = np.zeros(g.V, dtype=np.int32)
    for e, (u, w) in enumerate(g.ends):
        inc[u, grau[u]] = e; grau[u] += 1
        inc[w, grau[w]] = e; grau[w] += 1
    apl_tot = div_tot = 0
    for _ in range(n_estados):
        motor.corre(passos_entre)
        for c in range(motor.ch.te.shape[0]):
            a, d = _confere(motor.c1, motor.c2, motor.kk, g.ends, inc,
                            motor.ch.te[c], motor.ch.ordem[c], motor.ch.pos[c])
            apl_tot += a
            div_tot += d
    return apl_tot, div_tot
