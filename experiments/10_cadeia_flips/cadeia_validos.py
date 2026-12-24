"""cadeia_validos.py — Cadeia de flips que propõe SÓ flips válidos (Metropolis–Hastings).

Mesmo espaço de estados e mesmos ciclos (4-ciclos + hexágonos) de `cadeia_numba.py`.
Diferença: em vez de sortear um ciclo entre todos os nC e rejeitar ~98 %, a cadeia
mantém A(T) = lista dos flips VÁLIDOS do tour atual T (ciclo alternante cujo flip
dá um ciclo hamiltoniano) e propõe h uniforme em A(T). Como h é válido em T ⟺ h é
válido em T' = T ⊕ h (o mesmo ciclo desfaz o flip), a correção de MH é
    aceita com prob. min(1, |A(T)| / |A(T')|)
e a distribuição estacionária é uniforme sobre os tours.

O ponto delicado: a validade de um flip DISTANTE pode mudar.
---------------------------------------------------------------
A ALTERNÂNCIA de um ciclo é local: só muda para ciclos que contêm uma das ≤ 6
arestas trocadas (mantida por contadores cnt1/cnt2 = quantas arestas de cada
emparelhamento do ciclo estão em T, atualizados pela lista de incidência
aresta → ciclos). A VALIDADE não é local: ela depende da ordem cíclica e da
orientação das arestas removidas no tour (ver
KnightMove/experiments/14_geometria_flips/COMUTACAO.md: no 6×6, 17 % dos pares
de flips com vértices disjuntos trocam de validade). Um flip reverte e/ou troca
de lugar arcos inteiros do tour, e isso muda a orientação relativa de arestas
arbitrariamente distantes no tabuleiro.

Tratamento (exato): após cada proposta, a validade de TODOS os ciclos
alternantes de T' é recalculada. Para isso não é preciso reconstruir T': o flip
proposto parte o tour em m ≤ 3 arcos e os remonta com deslocamento e talvez
reversão; a posição nova de um vértice é uma função afim por partes da posição
antiga (≤ 3 pedaços). Cada checagem de validade usa só as posições das 2m
extremidades das arestas removidas, então custa O(1). Custo por proposta:
O(#incidências das arestas trocadas) + O(#alternantes). Só a proposta aceita
paga O(V) para reescrever ordem/pos.
"""

# --- bootstrap: torna core/ importavel a partir de qualquer subpasta ---
import sys as _sys, pathlib as _pathlib
for _anc in _pathlib.Path(__file__).resolve().parents:
    if (_anc / "core").is_dir() and (_anc / "pyproject.toml").exists():
        _sys.path.insert(0, str(_anc / "core"))
        break
# --- fim do bootstrap ---
_sys.path.insert(0, str(_pathlib.Path(__file__).resolve().parent))

import numpy as np
from numba import njit, prange

from cadeia_numba import (Grafo, sementes_rng, _inteiro, _uniforme, _reconstroi_ordem,
                          _um_ciclo_apos_flip)

U64 = np.uint64


# ---------------------------------------------------------------------------
# Peças O(1)
# ---------------------------------------------------------------------------

@njit(inline="always")
def _arranjo(rem, add, m, ends, ordem, pos, p, L, off, rev, ini, fim):
    """Arranjo dos arcos depois de aplicar o flip (rem -> add), suposto válido.
    p: cortes ordenados; L: comprimentos; off: deslocamento novo; rev: 1 se o arco inverte."""
    V = ordem.shape[0]
    for i in range(m):
        u = ends[rem[i], 0]
        w = ends[rem[i], 1]
        if (pos[w] - pos[u]) % V == 1:
            p[i] = pos[u]
        else:
            p[i] = pos[w]
    if m == 3:
        if p[0] > p[1]:
            p[0], p[1] = p[1], p[0]
        if p[1] > p[2]:
            p[1], p[2] = p[2], p[1]
        if p[0] > p[1]:
            p[0], p[1] = p[1], p[0]
    elif p[0] > p[1]:
        p[0], p[1] = p[1], p[0]
    for j in range(m):
        L[j] = (p[(j + 1) % m] - p[j]) % V
        ini[j] = ordem[(p[j] + 1) % V]
        fim[j] = ordem[p[(j + 1) % m]]
    off[0] = 0
    rev[0] = 0
    acc = L[0]
    cur = fim[0]
    for _ in range(m - 1):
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
        for jj in range(1, m):
            if ini[jj] == y:
                off[jj] = acc; rev[jj] = 0; cur = fim[jj]; acc += L[jj]
                break
            if fim[jj] == y:
                off[jj] = acc; rev[jj] = 1; cur = ini[jj]; acc += L[jj]
                break


@njit(inline="always")
def _novapos(q, m, V, p, L, off, rev):
    """Posição em T' do vértice que está na posição q de T (m = 0: identidade)."""
    if m == 0:
        return q
    if q > p[0] and q <= p[1]:
        j = 0
    elif m == 3 and q > p[1] and q <= p[2]:
        j = 1
    else:
        j = m - 1
    t = q - p[j] - 1
    if t < 0:
        t += V
    if rev[j]:
        return off[j] + L[j] - 1 - t
    return off[j] + t


@njit(inline="always")
def _valido_mapeado(rem, add, m, ends, pos, mf, V, p, L, off, rev, c, ca, cd):
    """O flip (rem -> add) dá um ciclo só no tour T' = (T com o flip mf aplicado)?
    Usa só as posições das 2m extremidades, levadas por _novapos."""
    for i in range(m):
        u = ends[rem[i], 0]
        w = ends[rem[i], 1]
        pu = _novapos(pos[u], mf, V, p, L, off, rev)
        pw = _novapos(pos[w], mf, V, p, L, off, rev)
        if (pw - pu) % V == 1:
            c[i] = pu; ca[i] = u; cd[i] = w
        else:
            c[i] = pw; ca[i] = w; cd[i] = u
    # ordena os cortes (m <= 3), levando ca/cd junto
    for a in range(m):
        for b in range(m - 1 - a):
            if c[b] > c[b + 1]:
                c[b], c[b + 1] = c[b + 1], c[b]
                ca[b], ca[b + 1] = ca[b + 1], ca[b]
                cd[b], cd[b + 1] = cd[b + 1], cd[b]
    cur = ca[1 % m]     # fim do arco 0
    cont = 1
    for _ in range(m + 1):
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
        arco = -1
        for jj in range(m):
            if ca[jj] == y:          # chegou ao fim do arco jj-1: percorre ao contrário
                arco = (jj - 1) % m
                cur = cd[arco]
                break
            if cd[jj] == y:          # chegou ao início do arco jj
                arco = jj
                cur = ca[(jj + 1) % m]
                break
        if arco == 0:
            return cont == m
        cont += 1
    return False


@njit(inline="always")
def _valido_tab(rem, m, ends, pos, mf, V, p, L, off, rev, mask):
    """Mesma pergunta de _valido_mapeado, por tabela: a validade só depende da
    orientação v_j de cada aresta removida (ends[e,0] vem logo antes de ends[e,1]?)
    e, para hexágonos, da ordem cíclica dos 3 cortes. mask: bit (8*ordem + v)."""
    vb = 0
    c0 = 0
    c1_ = 0
    c2_ = 0
    for i in range(m):
        e = rem[i]
        pu = _novapos(pos[ends[e, 0]], mf, V, p, L, off, rev)
        pw = _novapos(pos[ends[e, 1]], mf, V, p, L, off, rev)
        d = pw - pu
        if d == 1 or d == 1 - V:
            vb |= 1 << i
            cp = pu
        else:
            cp = pw
        if i == 0:
            c0 = cp
        elif i == 1:
            c1_ = cp
        else:
            c2_ = cp
    o = 0
    if m == 3:
        if not ((c0 < c1_ and c1_ < c2_) or (c1_ < c2_ and c2_ < c0) or (c2_ < c0 and c0 < c1_)):
            o = 1
    return (mask >> (8 * o + vb)) & 1


@njit(inline="always")
def _status_alt(k, kk, cnt1, cnt2):
    m = kk[k]
    return (cnt1[k] == m and cnt2[k] == 0) or (cnt2[k] == m and cnt1[k] == 0)


@njit(inline="always")
def _muda_aresta(e, delta, incp, inck, incl, cnt1, cnt2, marca, selo, tocados, ntoc):
    for x in range(incp[e], incp[e + 1]):
        k = inck[x]
        if incl[x] == 0:
            cnt1[k] += delta
        else:
            cnt2[k] += delta
        if marca[k] != selo:
            marca[k] = selo
            tocados[ntoc] = k
            ntoc += 1
    return ntoc


@njit(inline="always")
def _atualiza_alt(tocados, ntoc, kk, cnt1, cnt2, alt, altpos, nalt):
    for t in range(ntoc):
        k = tocados[t]
        st = _status_alt(k, kk, cnt1, cnt2)
        if st and altpos[k] < 0:
            alt[nalt] = k
            altpos[k] = nalt
            nalt += 1
        elif (not st) and altpos[k] >= 0:
            i = altpos[k]
            nalt -= 1
            last = alt[nalt]
            alt[i] = last
            altpos[last] = i
            altpos[k] = -1
    return nalt


# ---------------------------------------------------------------------------
# Um passo
# ---------------------------------------------------------------------------

@njit(inline="always")
def _passo_v(c1, c2, kk, ends, incp, inck, incl, valtab, obs_bits,
             te, ordem, pos, cnt1, cnt2, alt, altpos, val, valbuf, marca, tocados, tmp,
             est, cn, s, sc):
    """sc: int64[32] rascunho. est: int64[4] = (nalt, nval, selo, -). Retorna 1 se aceita."""
    V = ordem.shape[0]
    nalt = est[0]
    nv = est[1]
    k = val[_inteiro(s, nv)]
    m = kk[k]
    if cnt1[k] == m:
        rem = c1[k]; add = c2[k]
    else:
        rem = c2[k]; add = c1[k]
    p = sc[0:3]; L = sc[3:6]; off = sc[6:9]; rev = sc[9:12]
    c = sc[12:15]; ca = sc[15:18]; cd = sc[18:21]
    _arranjo(rem, add, m, ends, ordem, pos, p, L, off, rev, c, ca)
    # aplica tentativamente as trocas de arestas nos contadores de alternância
    est[2] += 1
    selo = est[2]
    ntoc = 0
    for i in range(m):
        te[rem[i]] = 0
        ntoc = _muda_aresta(rem[i], -1, incp, inck, incl, cnt1, cnt2, marca, selo, tocados, ntoc)
        te[add[i]] = 1
        ntoc = _muda_aresta(add[i], 1, incp, inck, incl, cnt1, cnt2, marca, selo, tocados, ntoc)
    nalt2 = _atualiza_alt(tocados, ntoc, kk, cnt1, cnt2, alt, altpos, nalt)
    # |A(T')|: validade de todos os alternantes de T', pelas posições mapeadas
    nv2 = 0
    for a in range(nalt2):
        k2 = alt[a]
        m2 = kk[k2]
        if cnt1[k2] == m2:
            ok = _valido_tab(c1[k2], m2, ends, pos, m, V, p, L, off, rev, valtab[k2, 0])
        else:
            ok = _valido_tab(c2[k2], m2, ends, pos, m, V, p, L, off, rev, valtab[k2, 1])
        if ok:
            valbuf[nv2] = k2
            nv2 += 1
    if nv2 <= nv or _uniforme(s) * nv2 < nv:
        # aceita: lista nova, ordem/pos pelo mapa afim por partes, observáveis
        for i in range(nv2):
            val[i] = valbuf[i]
        est[0] = nalt2
        est[1] = nv2
        for j in range(m):
            for t in range(L[j]):
                x = ordem[(p[j] + 1 + t) % V]
                q = off[j] + (L[j] - 1 - t if rev[j] else t)
                pos[x] = q
                tmp[q] = x
        for q in range(V):
            ordem[q] = tmp[q]
        nobs = cn.shape[0]
        for i in range(m):
            br = np.int64(obs_bits[rem[i]])
            ba = np.int64(obs_bits[add[i]])
            for j in range(nobs):
                cn[j] += ((ba >> j) & 1) - ((br >> j) & 1)
        return 1
    # rejeita: desfaz
    est[2] += 1
    selo = est[2]
    ntoc = 0
    for i in range(m):
        te[add[i]] = 0
        ntoc = _muda_aresta(add[i], -1, incp, inck, incl, cnt1, cnt2, marca, selo, tocados, ntoc)
        te[rem[i]] = 1
        ntoc = _muda_aresta(rem[i], 1, incp, inck, incl, cnt1, cnt2, marca, selo, tocados, ntoc)
    est[0] = _atualiza_alt(tocados, ntoc, kk, cnt1, cnt2, alt, altpos, nalt2)
    return 0


# ---------------------------------------------------------------------------
# Inicialização e conferência
# ---------------------------------------------------------------------------

@njit(cache=True)
def _inicializa(c1, c2, kk, ends, te, ordem, pos, cnt1, cnt2, alt, altpos, val, est):
    nC = kk.shape[0]
    V = ordem.shape[0]
    p = np.zeros(3, dtype=np.int64)
    q1 = np.zeros(3, dtype=np.int64); q2 = np.zeros(3, dtype=np.int64); q3 = np.zeros(3, dtype=np.int64)
    nalt = 0
    nv = 0
    for k in range(nC):
        m = kk[k]
        a = 0
        b = 0
        for i in range(m):
            a += te[c1[k, i]]
            b += te[c2[k, i]]
        cnt1[k] = a
        cnt2[k] = b
        altpos[k] = -1
        if (a == m and b == 0) or (b == m and a == 0):
            alt[nalt] = k
            altpos[k] = nalt
            nalt += 1
            if a == m:
                ok = _valido_mapeado(c1[k], c2[k], m, ends, pos, 0, V, p, p, p, p, q1, q2, q3)
            else:
                ok = _valido_mapeado(c2[k], c1[k], m, ends, pos, 0, V, p, p, p, p, q1, q2, q3)
            if ok:
                val[nv] = k
                nv += 1
    est[0] = nalt
    est[1] = nv


@njit(cache=True)
def _confere_estado(c1, c2, kk, ends, te, ordem, pos, cnt1, cnt2, altpos, val, est):
    """Recalcula do zero (com a checagem de cadeia_numba e a ordem real) e compara.
    Retorna número de discrepâncias."""
    nC = kk.shape[0]
    V = ordem.shape[0]
    # ordem/pos coerentes com te?
    erros = 0
    for q in range(V):
        if pos[ordem[q]] != q:
            erros += 1
    for e in range(ends.shape[0]):
        u = ends[e, 0]
        w = ends[e, 1]
        adj = (pos[w] - pos[u]) % V == 1 or (pos[u] - pos[w]) % V == 1
        if adj != (te[e] == 1):
            erros += 1
    emval = np.zeros(nC, dtype=np.uint8)
    for i in range(est[1]):
        emval[val[i]] += 1
    nalt = 0
    for k in range(nC):
        m = kk[k]
        a = 0
        b = 0
        for i in range(m):
            a += te[c1[k, i]]
            b += te[c2[k, i]]
        if a != cnt1[k] or b != cnt2[k]:
            erros += 1
        st = (a == m and b == 0) or (b == m and a == 0)
        if st != (altpos[k] >= 0):
            erros += 1
        ok = False
        if st:
            nalt += 1
            if a == m:
                ok = _um_ciclo_apos_flip(c1[k], c2[k], m, ends, ordem, pos)
            else:
                ok = _um_ciclo_apos_flip(c2[k], c1[k], m, ends, ordem, pos)
        if ok != (emval[k] == 1) or emval[k] > 1:
            erros += 1
    if nalt != est[0]:
        erros += 1
    return erros


# ---------------------------------------------------------------------------
# Laços paralelos
# ---------------------------------------------------------------------------

@njit(parallel=True, nogil=True, cache=True)
def _corre_obs_v(c1, c2, kk, ends, incp, inck, incl, valtab, obs_bits, te, ordem, pos, cnt1, cnt2,
                 alt, altpos, val, valbuf, marca, tocados, tmp, est, cnt, rng,
                 n_passos, a_cada, reg, aceitos):
    nch = te.shape[0]
    for c in prange(nch):
        s = rng[c].copy()
        cn = cnt[c].copy()
        es = est[c].copy()
        sc = np.zeros(32, dtype=np.int64)
        r = 0
        ac = 0
        for t in range(n_passos):
            ac += _passo_v(c1, c2, kk, ends, incp, inck, incl, valtab, obs_bits, te[c], ordem[c], pos[c],
                           cnt1[c], cnt2[c], alt[c], altpos[c], val[c], valbuf[c], marca[c],
                           tocados[c], tmp[c], es, cn, s, sc)
            if a_cada > 0 and (t + 1) % a_cada == 0 and r < reg.shape[1]:
                for j in range(cn.shape[0]):
                    reg[c, r, j] = cn[j]
                r += 1
        rng[c, :] = s
        cnt[c, :] = cn
        est[c, :] = es
        aceitos[c] += ac


@njit(parallel=True, nogil=True, cache=True)
def _corre_mascaras_v(c1, c2, kk, ends, incp, inck, incl, valtab, obs_bits, te, ordem, pos, cnt1, cnt2,
                      alt, altpos, val, valbuf, marca, tocados, tmp, est, cnt, rng,
                      n_passos, a_cada, out, aceitos, grau):
    """out: uint64[nch, n_passos // a_cada, W]; grau: int32[nch, n_passos // a_cada] = |A(T)| registrado."""
    nch = te.shape[0]
    E = te.shape[1]
    for c in prange(nch):
        s = rng[c].copy()
        cn = cnt[c].copy()
        es = est[c].copy()
        sc = np.zeros(32, dtype=np.int64)
        r = 0
        ac = 0
        for t in range(n_passos):
            ac += _passo_v(c1, c2, kk, ends, incp, inck, incl, valtab, obs_bits, te[c], ordem[c], pos[c],
                           cnt1[c], cnt2[c], alt[c], altpos[c], val[c], valbuf[c], marca[c],
                           tocados[c], tmp[c], es, cn, s, sc)
            if (t + 1) % a_cada == 0 and r < out.shape[1]:
                for w in range(out.shape[2]):
                    out[c, r, w] = U64(0)
                for e in range(E):
                    if te[c, e]:
                        out[c, r, e >> 6] |= U64(1) << U64(e & 63)
                grau[c, r] = es[1]
                r += 1
        rng[c, :] = s
        cnt[c, :] = cn
        est[c, :] = es
        aceitos[c] += ac


# ---------------------------------------------------------------------------
# Interface
# ---------------------------------------------------------------------------

def tabela_validade(g, c1, c2, kk):
    """valtab[k, lado]: máscara de 16 bits; bit (8*o + v) = 1 se o flip do ciclo k que
    REMOVE o emparelhamento `lado` (0 = c1, 1 = c2) dá um ciclo só quando as
    arestas removidas têm orientações v (bit j: ends[e_j,0] vem logo antes de
    ends[e_j,1]) e ordem cíclica o (0: cortes na ordem e_0,e_1,e_2; 1: e_0,e_2,e_1).
    Calculada por enumeração abstrata dos arcos (independe do tour)."""
    def um_ciclo(m, adjm):
        cur = (1 % m, 0); vis = 0
        for _ in range(m + 1):
            j, l = adjm[cur]
            if l == 1:
                arco = j; cur = ((j + 1) % m, 0)
            else:
                arco = (j - 1) % m; cur = ((j - 1) % m, 1)
            vis += 1
            if arco == 0:
                return vis == m
        return False
    nC = len(kk)
    out = np.zeros((nC, 2), dtype=np.int64)
    for k in range(nC):
        m = int(kk[k])
        for lado in (0, 1):
            rem = (c1 if lado == 0 else c2)[k, :m]
            add = (c2 if lado == 0 else c1)[k, :m]
            mask = 0
            for o in ((0,) if m == 2 else (0, 1)):
                seq = [0, 1, 2][:m] if o == 0 else [0, 2, 1]
                cut_de = {e: kk_ for kk_, e in enumerate(seq)}
                for vb in range(1 << m):
                    rot = {}
                    for j in range(m):
                        u, w = int(g.ends[rem[j], 0]), int(g.ends[rem[j], 1])
                        a, d = (u, w) if (vb >> j) & 1 else (w, u)
                        rot[a] = (cut_de[j], 0); rot[d] = (cut_de[j], 1)
                    adjm = {}
                    for e in add:
                        x, y = rot[int(g.ends[e, 0])], rot[int(g.ends[e, 1])]
                        adjm[x] = y; adjm[y] = x
                    if um_ciclo(m, adjm):
                        mask |= 1 << (8 * o + vb)
            out[k, lado] = mask
    return out


class MotorValidos:
    """Mesma interface essencial de cadeia_numba.Motor (corre, corre_em, amostra_mascaras)."""

    def __init__(self, n, tours, obs_bits=None, semente=0, tamanhos=(4, 6)):
        g = self.g = Grafo(n)
        self.c1, self.c2, self.kk = g.ciclos(tamanhos)
        nC = len(self.kk)
        # incidência aresta -> (ciclo, lado)
        lst = [[] for _ in range(g.E)]
        for k in range(nC):
            for i in range(self.kk[k]):
                lst[self.c1[k, i]].append((k, 0))
                lst[self.c2[k, i]].append((k, 1))
        self.incp = np.zeros(g.E + 1, dtype=np.int64)
        for e in range(g.E):
            self.incp[e + 1] = self.incp[e] + len(lst[e])
        self.inck = np.array([k for l in lst for k, _ in l], dtype=np.int32)
        self.incl = np.array([s for l in lst for _, s in l], dtype=np.int8)
        maxinc = max(len(l) for l in lst)
        self.valtab = tabela_validade(g, self.c1, self.c2, self.kk)
        if obs_bits is None:
            obs_bits = np.zeros(g.E, dtype=np.uint32)
        self.obs_bits = np.ascontiguousarray(obs_bits, dtype=np.uint32)
        self.nobs = int(max(1, int(self.obs_bits.max()).bit_length())) if self.obs_bits.any() else 1
        nch = len(tours)
        V, E = g.V, g.E
        self.te = np.zeros((nch, E), dtype=np.uint8)
        self.ordem = np.zeros((nch, V), dtype=np.int32)
        self.pos = np.zeros((nch, V), dtype=np.int32)
        self.cnt1 = np.zeros((nch, nC), dtype=np.int32)
        self.cnt2 = np.zeros((nch, nC), dtype=np.int32)
        self.alt = np.zeros((nch, nC), dtype=np.int32)
        self.altpos = np.zeros((nch, nC), dtype=np.int32)
        self.val = np.zeros((nch, nC), dtype=np.int32)
        self.valbuf = np.zeros((nch, nC), dtype=np.int32)
        self.marca = np.zeros((nch, nC), dtype=np.int64)
        self.tocados = np.zeros((nch, 6 * maxinc + 8), dtype=np.int32)
        self.tmp = np.zeros((nch, V), dtype=np.int32)
        self.est = np.zeros((nch, 4), dtype=np.int64)
        self.cnt = np.zeros((nch, self.nobs), dtype=np.int32)
        self.rng = sementes_rng(semente, nch)
        self.aceitos = np.zeros(nch, dtype=np.int64)
        nb = np.zeros((V, 2), dtype=np.int32)
        for c, t in enumerate(tours):
            te = g.arestas_de_tour(t)
            self.te[c] = te
            nb[:] = -1
            for e in np.flatnonzero(te):
                u, w = g.ends[e]
                for a, b in ((u, w), (w, u)):
                    nb[a, 0 if nb[a, 0] == -1 else 1] = b
            _reconstroi_ordem(nb, self.ordem[c], self.pos[c])
            assert len(set(self.ordem[c].tolist())) == V
            _inicializa(self.c1, self.c2, self.kk, g.ends, self.te[c], self.ordem[c], self.pos[c],
                        self.cnt1[c], self.cnt2[c], self.alt[c], self.altpos[c], self.val[c], self.est[c])
            for j in range(self.nobs):
                self.cnt[c, j] = int(((self.obs_bits[te.astype(bool)] >> j) & 1).sum())

    def _args(self):
        return (self.c1, self.c2, self.kk, self.g.ends, self.incp, self.inck, self.incl, self.valtab,
                self.obs_bits,
                self.te, self.ordem, self.pos, self.cnt1, self.cnt2, self.alt, self.altpos, self.val,
                self.valbuf, self.marca, self.tocados, self.tmp, self.est, self.cnt, self.rng)

    def corre(self, n_passos, a_cada=0):
        nch = self.te.shape[0]
        nreg = n_passos // a_cada if a_cada > 0 else 0
        reg = np.zeros((nch, nreg, self.nobs), dtype=np.int32)
        _corre_obs_v(*self._args(), n_passos, a_cada, reg, self.aceitos)
        return reg if a_cada > 0 else None

    def amostra_mascaras(self, n_passos, a_cada):
        nch = self.te.shape[0]
        out = np.zeros((nch, n_passos // a_cada, self.g.W), dtype=np.uint64)
        grau = np.zeros((nch, n_passos // a_cada), dtype=np.int32)
        _corre_mascaras_v(*self._args(), n_passos, a_cada, out, self.aceitos, grau)
        return out, grau

    def confere(self):
        """Discrepâncias (soma em todas as cadeias) entre o estado incremental e o recálculo do zero."""
        tot = 0
        for c in range(self.te.shape[0]):
            tot += _confere_estado(self.c1, self.c2, self.kk, self.g.ends, self.te[c], self.ordem[c],
                                   self.pos[c], self.cnt1[c], self.cnt2[c], self.altpos[c], self.val[c],
                                   self.est[c])
        return tot
