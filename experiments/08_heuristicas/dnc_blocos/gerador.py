"""gerador.py — gera tours fechados grandes: DnC + motor GF(2) + union-find + D4.

Peças:
  DnC        o n×n é partido em blocos de lado 6 e 4 (10 = 6+4, 14 = 6+4+4,
             18 = 6+6+6 ...), resolvidos UM POR VEZ em ordem serpentina.
             Cada bloco concluído vira checkpoint. Se o bloco j trava
             (estoura o orçamento de nós), reinicia só o bloco j com outra
             semente e orçamento dobrado; depois de algumas falhas, recua para
             o bloco j-1. Reinícios com orçamento crescente atacam a cauda
             pesada do backtracking (Gomes, Selman & Kautz, 1998: prior art).
  GF(2)      dentro do bloco, o motor do core/knight_tours.py: variáveis-aresta
             0/1, propagação R2, seleção MRV restrita aos vértices do bloco,
             prioridade f∞ na aresta. As arestas que cruzam para outros blocos
             são decididas junto com o bloco.
  union-find o detector incremental de subtours do core, sobre o tabuleiro
             todo: fechar um ciclo antes de cobrir tudo é contradição.
  D4         opcional: cada tour gera até 8 por simetria do tabuleiro; a forma
             canônica elimina repetidos. Contado à parte, para não inflar.

Interface:
  gerar(n, K, seed=None, timeout=None, d4=False) -> (tours, estatisticas)
"""

# --- bootstrap: torna core/ importavel a partir de qualquer subpasta ---
import sys as _sys, pathlib as _pathlib
for _anc in _pathlib.Path(__file__).resolve().parents:
    if (_anc / "core").is_dir() and (_anc / "pyproject.toml").exists():
        _sys.path.insert(0, str(_anc / "core"))
        break
# --- fim do bootstrap ---

import time

import numpy as np

import knight_tours as kt

_sys.setrecursionlimit(20000)

ORCAMENTO_BASE = 2000      # nós por tentativa de bloco
FALHAS_PARA_RECUAR = 4


class _Estouro(Exception):
    pass


# ---------------------------------------------------------------------------
# Partição em blocos
# ---------------------------------------------------------------------------

def lados(n, tam=(6, 4)):
    """Parte n em lados com os tamanhos permitidos, preferindo o maior.

    tam=(6, 4) é o padrão (10 = 6+4); tam=(2,) dá blocos 2×2 etc.
    """
    tam = sorted(set(tam), reverse=True)
    melhor = {0: []}
    for x in range(1, n + 1):
        for t in tam:
            if x - t in melhor:
                melhor[x] = melhor[x - t] + [t]
                break
    if n not in melhor:
        raise ValueError(f'{n} não se parte em lados {tam}')
    return sorted(melhor[n], reverse=True)


def blocos_serpentina(n, tam=(6, 4)):
    """Lista de blocos (r0, c0, h, w) em ordem serpentina."""
    ls = lados(n, tam)
    ini = [sum(ls[:i]) for i in range(len(ls))]
    out = []
    for i, (r0, h) in enumerate(zip(ini, ls)):
        cols = list(zip(ini, ls))
        if i % 2:
            cols.reverse()
        for c0, w in cols:
            out.append((r0, c0, h, w))
    return out


# ---------------------------------------------------------------------------
# Busca restrita a um bloco
# ---------------------------------------------------------------------------

def _escolher(state, ctx, rng, verts):
    """MRV entre os vértices do bloco; prioridade f∞ na aresta."""
    total_inc = ctx['total_incident']
    best_score = -10**9
    cand = []
    for v in verts:
        dv = int(state.degree[v])
        livres = int(total_inc[v]) - dv - int(state.n_inactive[v])
        if livres == 0:
            continue
        score = dv * 100 - int(total_inc[v] - state.n_inactive[v] - 2)
        if score > best_score:
            best_score = score
            cand = [v]
        elif score == best_score:
            cand.append(v)
    if not cand:
        return -1, 0
    v_star = cand[0] if len(cand) == 1 else int(cand[int(rng.integers(len(cand)))])
    n = ctx['n']
    ep = ctx['edge_endpoints']
    best_pri, best_e, best_v = -1.0, -1, 0
    for ei in ctx['adj_edges'][v_star]:
        ei = int(ei)
        if state.fixed[ei] != kt.FREE:
            continue
        pri, fv = kt.edge_priority(kt.edge_level(int(ep[ei, 0]), int(ep[ei, 1]), n))
        if pri > best_pri:
            best_pri, best_e, best_v = pri, ei, fv
    return best_e, best_v


def _resolver_bloco(state, ctx, rng, verts, orcamento, cont, explorar=False):
    """DFS até todos os vértices do bloco terem grau 2 (ou o tour fechar).

    Em sucesso, deixa o estado resolvido (não restaura). Devolve True/False;
    lança _Estouro se passar do orçamento.
    """
    cont[0] += 1
    if cont[0] > orcamento:
        raise _Estouro()
    e, fv = _escolher(state, ctx, rng, verts)
    if e == -1:
        return all(int(state.degree[v]) == 2 for v in verts)
    if explorar and rng.random() < 0.5:
        fv = 1 - fv     # refazendo o bloco: diversifica a ordem dos valores
    for val in (fv, 1 - fv):
        snap = state.snapshot()
        st = kt.fix_and_propagate(state, ctx, e, val)
        if st == kt.OK:
            if _resolver_bloco(state, ctx, rng, verts, orcamento, cont, explorar):
                return True
        elif st == kt.COMPLETE_TOUR and kt._is_complete_tour(state, ctx):
            return True
        state.restore(snap)
    return False


# ---------------------------------------------------------------------------
# D4
# ---------------------------------------------------------------------------

def _canonico(seq, n):
    """Sequência canônica: começa em 0 e vai ao menor vizinho (= _extract_tour)."""
    V = n * n
    viz = [[] for _ in range(V)]
    for i in range(V):
        a, b = int(seq[i]), int(seq[(i + 1) % V])
        viz[a].append(b)
        viz[b].append(a)
    out = np.zeros(V, dtype=np.int32)
    prev, cur = 0, min(viz[0])
    out[1] = cur
    for i in range(2, V):
        a, b = viz[cur]
        nxt = a if a != prev else b
        out[i] = nxt
        prev, cur = cur, nxt
    return out


def imagens_d4(tour, n):
    """As até 8 imagens do tour pelo grupo do quadrado, canônicas."""
    r, c = np.divmod(np.asarray(tour), n)
    m = n - 1
    mapas = [(r, c), (c, m - r), (m - r, m - c), (m - c, r),
             (r, m - c), (m - r, c), (c, r), (m - c, m - r)]
    return [_canonico(rr * n + cc, n) for rr, cc in mapas]


# ---------------------------------------------------------------------------
# Gerador
# ---------------------------------------------------------------------------

def gerar(n, K, seed=None, timeout=None, d4=False, blocos=None, tam=(6, 4)):
    """Gera até K tours fechados distintos do n×n.

    Retorna (tours, stats). Com d4=True, cada tour achado pela busca entra
    com suas imagens D4; stats['achados_busca'] separa os da busca.
    """
    t0 = time.perf_counter()
    ctx = kt.build_graph(n)
    rng = np.random.default_rng(seed)
    state = kt.State(ctx['V'], ctx['E'])
    if kt._propagate_initial(state, ctx) in (kt.CONTRADICTION, kt.SUBTOUR):
        return [], {}
    if blocos is None:
        blocos = blocos_serpentina(n, tam)
    verts = []
    for r0, c0, h, w in blocos:
        verts.append([r * n + c for r in range(r0, r0 + h)
                      for c in range(c0, c0 + w)])
    k = len(blocos)

    stats = {'n': n, 'blocos': blocos, 'nos': 0, 'reinicios_bloco': 0,
             'recuos': 0, 'achados_busca': 0, 'repetidos': 0,
             't_primeiro_s': None, 'timeout': False}
    vistos = set()
    tours = []
    snaps = [state.snapshot()]
    orc = [ORCAMENTO_BASE] * k
    falhas = [0] * k
    explorar = [False] * k
    salto = [1] * k     # distância do próximo recuo causado pelo bloco
    j = 0

    def registrar(t):
        b = t.tobytes()
        if b in vistos:
            return False
        vistos.add(b)
        tours.append(t)
        return True

    while len(tours) < K:
        if timeout is not None and time.perf_counter() - t0 > timeout:
            stats['timeout'] = True
            break
        cont = [0]
        try:
            ok = _resolver_bloco(state, ctx, rng, verts[j], orc[j], cont,
                                 explorar[j])
        except _Estouro:
            ok = None
        stats['nos'] += cont[0]

        if ok:
            orc[j] = ORCAMENTO_BASE
            falhas[j] = 0
            salto[j] = 1
            if kt._is_complete_tour(state, ctx):
                t = kt._extract_tour(state, ctx)
                stats['achados_busca'] += 1
                if stats['t_primeiro_s'] is None:
                    stats['t_primeiro_s'] = time.perf_counter() - t0
                if not registrar(t):
                    stats['repetidos'] += 1
                if d4:
                    for im in imagens_d4(t, n):
                        if len(tours) >= K:
                            break
                        registrar(im)
                # próximo tour: recomeça de um nível sorteado
                j = int(rng.integers(len(snaps)))
                for i in range(j, k):
                    explorar[i] = True
                del snaps[j + 1:]
                state.restore(snaps[j])
                continue
            if j == k - 1:
                # último bloco fechou sem tour completo: não deveria ocorrer
                # (o union-find recusa subtours); trata como falha
                ok = False
            else:
                snaps.append(state.snapshot())
                j += 1
                continue

        # falhou ou estourou: refaz o bloco j a partir do checkpoint
        state.restore(snaps[j])
        explorar[j] = True
        stats['reinicios_bloco'] += 1
        falhas[j] += 1
        orc[j] *= 2
        if ok is False or falhas[j] >= FALHAS_PARA_RECUAR:
            # o prefixo (blocos < j) parece ruim: recua um bloco
            falhas[j] = 0
            orc[j] = ORCAMENTO_BASE
            if j > 0:
                # recuo exponencial: sem ele, j esgota, j-1 refaz sem falhar
                # e j esgota de novo (livelock)
                volta = salto[j]
                salto[j] = min(2 * salto[j], k)
                stats['recuos'] += 1
                j = max(0, j - volta)
                for i in range(j, k):
                    explorar[i] = True
                del snaps[j + 1:]
                state.restore(snaps[j])

    stats['t_s'] = time.perf_counter() - t0
    return tours, stats


if __name__ == '__main__':
    tam = tuple(int(x) for x in _sys.argv[1].split(',')) if len(_sys.argv) > 1 else (6, 4)
    for n in (6, 8, 10, 12, 18, 24):
        try:
            ts, st = gerar(n, 20, seed=0, timeout=60, tam=tam)
        except ValueError as exc:
            print(f"n={n}: {exc}")
            continue
        ok = all(kt.verify_tour(t, n) for t in ts)
        print(f"n={n:2d} blocos={len(st['blocos'])} tours={len(ts)} válidos={ok} "
              f"t={st['t_s']:.2f}s nós={st['nos']} reinícios={st['reinicios_bloco']} "
              f"recuos={st['recuos']}", flush=True)
