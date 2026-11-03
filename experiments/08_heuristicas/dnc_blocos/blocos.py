"""blocos.py — contagem exata de tours fechados por divide-and-conquer em blocos.

O tabuleiro n×m é particionado em retângulos de tamanhos quaisquer. Um tour
fechado, restrito a um bloco, é uma **floresta linear** que cobre todos os
vértices do bloco: um ou mais segmentos de caminho (cobertura completa, não
só "um caminho por bloco" como em core/knight_tours_dnc.py).

FASE 1 (dividir), por bloco e independente dos outros:
    catálogo[assinatura] = número de florestas lineares internas ao bloco,
    onde assinatura = (e, pareamento):
      e(v)  ∈ {0,1,2}  arestas que v ainda precisa receber de FORA do bloco
                       (2 - grau interno), só para vértices de fronteira;
      pareamento       quais pontas (e = 1) estão ligadas pelo mesmo segmento.
    Enumerado por DP de fronteira sobre as arestas internas (frontier method,
    Minato/Knuth "SIMPATH": prior art, ver README).

FASE 2 (conquistar): DP sobre os blocos em ordem. O estado é o conjunto de
    pontas abertas (vértice, demanda restante, ponta parceira). Ao incluir um
    bloco, escolhe-se uma assinatura do catálogo e o subconjunto das arestas
    que cruzam para os blocos já processados, com união dos segmentos e
    proibição de ciclo prematuro. No último bloco exige-se um único ciclo.

N = Σ_{configurações de interface} Π_blocos catálogo_B(assinatura_B).

Uso:
    contar(n, m, blocos)  ->  (N, estatísticas)
    blocos = [(r0, c0, h, w), ...]  partição do tabuleiro em retângulos
"""

from collections import defaultdict
import time

MOVIMENTOS = ((-2, -1), (-2, 1), (-1, -2), (-1, 2),
              (1, -2), (1, 2), (2, -1), (2, 1))


# ---------------------------------------------------------------------------
# Grafo e partição
# ---------------------------------------------------------------------------

def grafo(n, m):
    """Arestas do cavalo no n×m, vértice v = r*m + c, pares (u < w)."""
    arestas = []
    for r in range(n):
        for c in range(m):
            u = r * m + c
            for dr, dc in MOVIMENTOS:
                rr, cc = r + dr, c + dc
                if 0 <= rr < n and 0 <= cc < m:
                    w = rr * m + cc
                    if u < w:
                        arestas.append((u, w))
    return arestas


def validar_particao(n, m, blocos):
    dono = [-1] * (n * m)
    for i, (r0, c0, h, w) in enumerate(blocos):
        for r in range(r0, r0 + h):
            for c in range(c0, c0 + w):
                if not (0 <= r < n and 0 <= c < m):
                    raise ValueError(f'bloco {i} sai do tabuleiro')
                if dono[r * m + c] != -1:
                    raise ValueError(f'bloco {i} sobrepõe bloco {dono[r * m + c]}')
                dono[r * m + c] = i
    if -1 in dono:
        raise ValueError('a partição não cobre o tabuleiro')
    return dono


# ---------------------------------------------------------------------------
# FASE 1 — catálogo de um bloco por DP de fronteira
# ---------------------------------------------------------------------------

def catalogo_bloco(vertices, internas, x, fechar=False):
    """Catálogo de florestas lineares de um bloco.

    vertices : lista de vértices globais do bloco (em ordem de linha)
    internas : arestas (u, w) com os dois extremos no bloco
    x        : dict v -> número de arestas de v que saem do bloco
    fechar   : True quando o bloco é o tabuleiro inteiro; conta ciclos
               hamiltonianos em vez de florestas (assinatura vazia)

    Retorna (catalogo, info): catalogo[(e_tupla, pares_tupla)] = contagem,
    com e_tupla na ordem de `fronteira` = [v com x[v] > 0].
    """
    idx = {v: i for i, v in enumerate(vertices)}
    k = len(vertices)
    ar = sorted((min(idx[a], idx[b]), max(idx[a], idx[b])) for a, b in internas)
    ultima = [-1] * k
    for j, (a, b) in enumerate(ar):
        ultima[a] = j
        ultima[b] = j
    xs = [x.get(v, 0) for v in vertices]
    sai_em = defaultdict(list)          # índice de aresta -> vértices que saem
    for i in range(k):
        sai_em[ultima[i]].append(i)

    # estado: (graus, mates) como tuplas de tamanho k
    # mate[v] = v (grau 0, segmento unitário), outra ponta (grau 1), -1 (grau 2)
    graus0 = (0,) * k
    mates0 = tuple(range(k))
    estados = {(graus0, mates0): 1}
    ciclos = 0
    pico = 1

    def ok_saida(graus, i):
        return graus[i] >= 2 - min(2, xs[i])

    # vértices sem nenhuma aresta interna saem já no início
    estados = {s: c for s, c in estados.items()
               if all(ok_saida(s[0], i) for i in sai_em[-1])}

    for j, (a, b) in enumerate(ar):
        novos = defaultdict(int)
        for (graus, mates), cnt in estados.items():
            # ramo 0: aresta fora
            novos[(graus, mates)] += cnt
            # ramo 1: aresta dentro
            if graus[a] >= 2 or graus[b] >= 2:
                continue
            if mates[a] == b:
                # fecharia um ciclo
                if fechar:
                    g = list(graus)
                    g[a] += 1
                    g[b] += 1
                    if all(d == 2 for d in g):
                        ciclos += cnt
                continue
            g = list(graus)
            mt = list(mates)
            ma, mb = mt[a], mt[b]
            g[a] += 1
            g[b] += 1
            mt[ma] = mb
            mt[mb] = ma
            if g[a] == 2:
                mt[a] = -1
            if g[b] == 2:
                mt[b] = -1
            novos[(tuple(g), tuple(mt))] += cnt
        # vértices cuja última aresta interna foi esta saem da fronteira
        saem = sai_em.get(j, ())
        if saem:
            estados = {s: c for s, c in novos.items()
                       if all(ok_saida(s[0], i) for i in saem)}
        else:
            estados = novos
        pico = max(pico, len(estados))

    fronteira = [i for i in range(k) if xs[i] > 0]
    cat = defaultdict(int)
    if fechar:
        return {((), ()): ciclos} if ciclos else {}, {
            'fronteira': [], 'pico_estados': pico, 'assinaturas': 1 if ciclos else 0}
    for (graus, mates), cnt in estados.items():
        e = tuple(2 - graus[i] for i in fronteira)
        pares = tuple(sorted((vertices[i], vertices[mates[i]])
                             for i in fronteira
                             if graus[i] == 1 and i < mates[i]))
        cat[(e, pares)] += cnt
    return dict(cat), {'fronteira': [vertices[i] for i in fronteira],
                       'pico_estados': pico, 'assinaturas': len(cat)}


# ---------------------------------------------------------------------------
# FASE 2 — combinação dos catálogos
# ---------------------------------------------------------------------------

def contar(n, m, blocos, verbose=False, catalogos=None):
    """Conta os tours fechados do cavalo no n×m combinando os blocos.

    Retorna (N, estatisticas). N conta ciclos não orientados.
    """
    dono = validar_particao(n, m, blocos)
    arestas = grafo(n, m)
    k = len(blocos)
    stats = {'n': n, 'm': m, 'blocos': blocos, 'fase1': [], 'fase2': []}

    vert = [[] for _ in range(k)]
    for v in range(n * m):
        vert[dono[v]].append(v)
    # a DP de fronteira percorre o bloco ao longo da dimensão LONGA, para que
    # a fronteira tenha a largura da dimensão curta (3×12: ~6 vértices, não ~24)
    for b, (r0, c0, h, w) in enumerate(blocos):
        if w > h:
            vert[b].sort(key=lambda v: (v % m, v // m))
    internas = [[] for _ in range(k)]
    cruzadas = []                                   # (u, w, bloco_u, bloco_w)
    x = defaultdict(int)
    for u, w in arestas:
        bu, bw = dono[u], dono[w]
        if bu == bw:
            internas[bu].append((u, w))
        else:
            cruzadas.append((u, w, bu, bw))
            x[u] += 1
            x[w] += 1

    if k == 1:
        cat, info = catalogo_bloco(vert[0], internas[0], {}, fechar=True)
        stats['fase1'].append(info)
        return cat.get(((), ()), 0), stats

    # ---- FASE 1 ----
    if catalogos is None:
        catalogos = []
        for b in range(k):
            t0 = time.perf_counter()
            cat, info = catalogo_bloco(vert[b], internas[b], x)
            info['t_s'] = time.perf_counter() - t0
            info['bloco'] = blocos[b]
            info['vertices'] = len(vert[b])
            stats['fase1'].append(info)
            catalogos.append((cat, info['fronteira']))
            if verbose:
                print(f"  fase 1 bloco {blocos[b]}: {info['assinaturas']} "
                      f"assinaturas, pico {info['pico_estados']} estados, "
                      f"{info['t_s']:.2f}s", flush=True)

    # ordem de processamento = ordem da lista de blocos
    ordem = {b: i for i, b in enumerate(range(k))}
    # para cada vértice, o último bloco (na ordem) com quem tem aresta cruzada
    ultimo_viz = defaultdict(lambda: -1)
    for u, w, bu, bw in cruzadas:
        ultimo_viz[u] = max(ultimo_viz[u], ordem[bw])
        ultimo_viz[w] = max(ultimo_viz[w], ordem[bu])
    # arestas cruzadas entre o bloco j e blocos anteriores
    para_tras = [[] for _ in range(k)]   # (u_anterior, w_no_bloco_j)
    for u, w, bu, bw in cruzadas:
        if ordem[bu] < ordem[bw]:
            para_tras[bw].append((u, w))
        else:
            para_tras[bu].append((w, u))

    # estado: tuple ordenada de (v, r, parceiro); parceiro = outra ponta aberta
    # do segmento de v (v mesmo se o segmento é unitário com r = 2).
    estados = {}
    cat0, fr0 = catalogos[0]
    for (e, pares), cnt in cat0.items():
        st = _estado_do_bloco(fr0, e, pares)
        if st is None:
            continue
        estados[st] = estados.get(st, 0) + cnt
    stats['fase2'].append({'bloco': blocos[0], 'estados': len(estados)})
    if verbose:
        print(f"  fase 2 após bloco 1/{k}: {len(estados)} estados", flush=True)

    for j in range(1, k):
        cat, fr = catalogos[j]
        ult = (j == k - 1)
        t0 = time.perf_counter()
        novos = defaultdict(int)
        trs = para_tras[j]
        # quais escolhas de arestas cruzadas são viáveis depende só do perfil
        # de demandas (v, r) do estado e da assinatura, não dos pareamentos:
        # agrupa as assinaturas por perfil e cacheia as escolhas por par
        por_perfil = defaultdict(list)
        for (e, pares), cnt in cat.items():
            sig = _estado_do_bloco(fr, e, pares)
            por_perfil[tuple((v, r) for v, r, _ in sig)].append((sig, cnt))
        cache = {}
        for st, cnt_st in estados.items():
            perfil_st = tuple((v, r) for v, r, _ in st)
            for perfil_sig, lista in por_perfil.items():
                chave = (perfil_st, perfil_sig)
                ys = cache.get(chave)
                if ys is None:
                    ys = cache[chave] = _escolhas(perfil_st, perfil_sig, trs,
                                                  j, ultimo_viz, ult)
                if not ys:
                    continue
                for sig, cnt_sig in lista:
                    dem, par = _dem_par(st, sig)
                    for y in ys:
                        st_novo = _aplicar(dem, par, y, ult)
                        if st_novo is not None:
                            novos[st_novo] += cnt_st * cnt_sig
        estados = dict(novos)
        stats['fase2'].append({'bloco': blocos[j], 'estados': len(estados),
                               't_s': time.perf_counter() - t0})
        if verbose:
            print(f"  fase 2 após bloco {j + 1}/{k}: {len(estados)} estados "
                  f"({time.perf_counter() - t0:.2f}s)", flush=True)

    return estados.get(('FECHADO',), 0), stats


def _estado_do_bloco(fronteira, e, pares):
    """Converte uma assinatura do catálogo em lista de pontas abertas."""
    parceiro = {}
    for a, b in pares:
        parceiro[a] = b
        parceiro[b] = a
    pontas = []
    for v, ev in zip(fronteira, e):
        if ev == 0:
            continue
        if ev == 2:
            pontas.append((v, 2, v))
        else:
            pontas.append((v, 1, parceiro[v]))
    return tuple(sorted(pontas))


def _dem_par(st, sig):
    dem, par = {}, {}
    for v, r, p in st:
        dem[v] = r
        par[v] = p
    for v, r, p in sig:
        dem[v] = r
        par[v] = p
    return dem, par


def _escolhas(perfil_st, perfil_sig, trs, j, ultimo_viz, ultimo_bloco):
    """Subconjuntos Y das arestas cruzadas (u_anterior, w_bloco_j) que
    respeitam as demandas: ninguém passa da demanda, e quem não tem mais
    vizinhos cruzados depois do bloco j (ou todos, no último) zera.
    Depende só dos perfis (v, r), não dos pareamentos.
    """
    dem = dict(perfil_st)
    dem.update(perfil_sig)
    lado_novo = {v for v, _ in perfil_sig}
    cand = [(u, w) for u, w in trs if u in dem and w in lado_novo]

    def precisa_zerar(v):
        return ultimo_bloco or ultimo_viz[v] <= j

    obrig = [v for v in dem if precisa_zerar(v)]
    disp = defaultdict(int)
    for u, w in cand:
        disp[u] += 1
        disp[w] += 1
    for v in obrig:
        if disp[v] < dem[v]:
            return []
    rest = [None] * (len(cand) + 1)
    rest[len(cand)] = defaultdict(int)
    for i in range(len(cand) - 1, -1, -1):
        rest[i] = defaultdict(int, rest[i + 1])
        u, w = cand[i]
        rest[i][u] += 1
        rest[i][w] += 1

    usados = defaultdict(int)
    escolha = []
    saida = []

    def dfs(i):
        if i == len(cand):
            for v in obrig:
                if usados[v] != dem[v]:
                    return
            saida.append(tuple(escolha))
            return
        u, w = cand[i]
        if all(not precisa_zerar(v) or usados[v] + rest[i + 1][v] >= dem[v]
               for v in (u, w)):
            dfs(i + 1)
        if usados[u] < dem[u] and usados[w] < dem[w]:
            usados[u] += 1
            usados[w] += 1
            escolha.append((u, w))
            dfs(i + 1)
            escolha.pop()
            usados[u] -= 1
            usados[w] -= 1

    dfs(0)
    return saida


def _aplicar(dem, par, escolha, ultimo_bloco):
    """Aplica as arestas cruzadas escolhidas sobre os slots abertos.

    Slot = (v, i), i < dem[v]. O segmento liga seus dois slots: (v,0)-(p,0)
    se r = 1 (p = parceiro), ou (v,0)-(v,1) se v é unitário (r = 2). Cada
    aresta cruzada consome um slot livre em cada extremo. Componente sem
    slot livre = ciclo.
    """
    seg = {}
    for v, r in dem.items():
        if r == 2:
            seg[(v, 0)] = (v, 1)
            seg[(v, 1)] = (v, 0)
        else:
            seg[(v, 0)] = (par[v], 0) if dem[par[v]] == 1 else None
    for s_, t_ in seg.items():
        if t_ is None:
            raise AssertionError(f'parceiro inconsistente em {s_}')
    cruz = {}
    prox = defaultdict(int)
    for u, w in escolha:
        su = (u, prox[u]); prox[u] += 1
        sw = (w, prox[w]); prox[w] += 1
        cruz[su] = sw
        cruz[sw] = su

    visto = set()
    novo = []
    componentes = 0
    ciclos = 0
    for s0 in seg:
        if s0 in visto:
            continue
        componentes += 1
        # anda até uma ponta livre (ou volta ao início = ciclo)
        a = s0
        while True:
            b = seg[a]
            if b not in cruz:
                inicio = b
                break
            a = cruz[b]
            if a == s0:
                inicio = None
                break
        if inicio is None:
            ciclos += 1
            a = s0
            while True:
                visto.add(a)
                b = seg[a]
                visto.add(b)
                a = cruz[b]
                if a == s0:
                    break
            continue
        # percorre de `inicio` até a outra ponta livre
        a = inicio
        while True:
            visto.add(a)
            b = seg[a]
            visto.add(b)
            if b not in cruz:
                fim = b
                break
            a = cruz[b]
        novo.append((inicio, fim))

    if ultimo_bloco:
        if novo or ciclos != 1 or componentes != 1:
            return None
        return ('FECHADO',)
    if ciclos:
        return None
    livres = defaultdict(int)
    for x_, y_ in novo:
        livres[x_[0]] += 1
        livres[y_[0]] += 1
    out = []
    for x_, y_ in novo:
        out.append((x_[0], livres[x_[0]], y_[0]))
        if y_ != x_:
            out.append((y_[0], livres[y_[0]], x_[0]))
    return tuple(sorted(set(out)))
