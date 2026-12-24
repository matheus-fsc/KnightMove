"""Lema 5 de prova_passo.md: o L de largura 6 tem passeio fechado contendo q, para todo m >= 6 par.

L(m) = tabuleiro (m+6)x(m+6) menos o quadrado [0,m)x[0,m) do canto superior esquerdo.
q = (3,m)-(1,m+1)  (a aresta usada para colar o passeio do sub-tabuleiro m x m).

Construcao UNIFORME (nao aleatoria por n):
  braco vertical  [0,m) x [m,m+6): blocos de cima para baixo  B_r, M, M, ..., M
  canto           [m,m+6)^2      : bloco K
  braco horizontal[m,m+6) x [0,m): transposto do braco vertical (B_r^T, M^T, ...)
com r em {6,8,10}, r = m mod 6 levado a {6,8,10}  (mesma particao de lib_passo.cortes).

Cada bloco usa UM passeio fixo (independente de m), e blocos vizinhos sao colados
por um padrao fixo de 2-troca  P = (e_bot no bloco de cima, e_top no de baixo):
  remove e_bot=ab e e_top=xy, adiciona ax e by.
Requisitos (finitos, conferidos aqui):
  (R1) M contem e_top e e_bot;  K contem e_top e e_top^T (distintas);
       B_r contem q e e_bot (r=6,8,10), q != e_bot.
  (R2) a~x e b~y (movimento de cavalo) -- invariante por translacao.
Com (R1),(R2), colar em sequencia ao longo do caminho de blocos produz um ciclo
hamiltoniano de L(m) contendo q, para TODO m (Lema de colagem; ver prova_passo.md).
O script tambem constroi L(m) explicitamente para m = 6..60 e confere.
Os passeios fixos sao gravados em certificado_L.json.
"""
import sys, os, random, json, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib_passo import E, adj, edges, box, ham, MV

sys.setrecursionlimit(100000)


def tour_req(V, req, rng, lim=20000, tentativas=400):
    """passeio fechado aleatorio em V contendo todas as arestas de req (backtracking)."""
    V = set(V)
    nb = {v: [(v[0] + d, v[1] + e) for d, e in MV if (v[0] + d, v[1] + e) in V] for v in V}
    R = {v: set() for v in V}
    for e in req:
        a, b = tuple(e)
        if not adj(a, b) or a not in V or b not in V: return None
        R[a].add(b); R[b].add(a)
    if any(len(R[v]) > 2 for v in V): return None
    N = len(V)
    for _ in range(tentativas):
        e0 = next(iter(req)); s, t = tuple(e0)
        if rng.random() < .5: s, t = t, s
        path = [s, t]; seen = {s, t}; cnt = [0]

        def livres(w):
            return sum(1 for z in nb[w] if z not in seen or z == s or z == path[-1])

        def go():
            cnt[0] += 1
            if cnt[0] > lim: return None
            u = path[-1]; prev = path[-2]
            if len(path) == N:
                if not adj(u, s): return False
                usados = {path[1], u}
                return R[s] <= usados and R[u] <= {prev, s}
            forc = R[u] - {prev}
            if forc:
                (w,) = forc
                cand = [w] if w not in seen else []
            else:
                cand = [w for w in nb[u] if w not in seen]
            ok = []
            for w in cand:
                if len(R[w] - {u}) >= 2: continue
                ok.append(w)
            rng.shuffle(ok)
            ok.sort(key=lambda w: livres(w))
            for w in ok:
                path.append(w); seen.add(w)
                # poda: vizinho nao visitado com menos de 2 opcoes
                morto = any(z not in seen and livres(z) < 2 for z in nb[w])
                if not morto:
                    r = go()
                    if r: return True
                    if r is None:
                        path.pop(); seen.discard(w); return None
                path.pop(); seen.discard(w)
            return False

        r = go()
        if r:
            T = {E(path[i], path[(i + 1) % N]) for i in range(N)}
            assert ham(V, T) and set(req) <= T
            return T
    return None


def tr(v): return (v[1], v[0])
def trE(e): return frozenset(tr(v) for v in e)
def sh(e, dr, dc): return frozenset((v[0] + dr, v[1] + dc) for v in e)


def padroes():
    """padroes de colagem vertical: (a,b) no bloco de cima (linhas -3..-1 relativas
    a fronteira), (x,y) no de baixo (linhas 0..2). a~x, b~y, ab e xy arestas."""
    cima = [v for v in box(-3, 0, 0, 6)]; baixo = [v for v in box(0, 3, 0, 6)]
    out = []
    for a in cima:
        for b in cima:
            if not adj(a, b) or a >= b: continue
            for x in baixo:
                for y in baixo:
                    if adj(x, y) and adj(a, x) and adj(b, y):
                        out.append((a, b, x, y))
    return out


def procura(rng, log=print):
    Q = E((3, 0), (1, 1))
    pads = padroes(); rng.shuffle(pads)
    log("padroes de colagem candidatos: %d" % len(pads))
    for (a, b, x, y) in pads:
        eb = E(a, b); et = E(x, y)          # eb relativo a fronteira (linhas negativas)
        if et == trE(et): continue
        M = tour_req(box(0, 6, 0, 6), [et, sh(eb, 6, 0)], rng, tentativas=30)
        if not M: continue
        K = tour_req(box(0, 6, 0, 6), [et, trE(et)], rng, tentativas=30)
        if not K: continue
        Bs = {}
        for r in (6, 8, 10):
            if sh(eb, r, 0) == Q: break
            T = tour_req(box(0, r, 0, 6), [Q, sh(eb, r, 0)], rng, tentativas=30)
            if not T: break
            Bs[r] = T
        if len(Bs) < 3: continue
        return dict(a=a, b=b, x=x, y=y, M=M, K=K, B=Bs)
    return None


def monta(m, C):
    """constroi o passeio de L(m) a partir do certificado C; devolve (T, q)."""
    n = m + 6
    a, b, x, y = C["a"], C["b"], C["x"], C["y"]
    eb, et = E(a, b), E(x, y)
    r = {0: 6, 2: 8, 4: 10}[m % 6]
    alturas = [r] + [6] * ((m - r) // 6)
    # braco vertical: lista de (passeio global, linha inicial, altura)
    blocos = []; lin = 0
    for i, h in enumerate(alturas):
        base = C["B"][r] if i == 0 else C["M"]
        blocos.append(({sh(e, lin, m) for e in base}, lin, h)); lin += h
    K = {sh(e, m, m) for e in C["K"]}
    # cola verticalmente: bloco i (cima) com bloco i+1 (ou K)
    T = set(blocos[0][0])
    seq = blocos[1:] + [(K, m, 6)]
    for (U, l0, h) in seq:
        e_cima = sh(eb, l0, m); e_baixo = sh(et, l0, m)
        A, B_, X, Y = [(v[0] + l0, v[1] + m) for v in (a, b, x, y)]
        assert e_cima in T and e_baixo in U, "aresta de colagem ausente"
        T = (T | U) - {e_cima, e_baixo} | {E(A, X), E(B_, Y)}
    # braco horizontal: transposto do vertical, colado ao K pelo padrao transposto
    H = None
    for i, (U, l0, h) in enumerate(blocos):
        Ut = {trE(e) for e in U}
        if H is None: H = Ut; continue
        e_cima = trE(sh(eb, l0, m)); e_baixo = trE(sh(et, l0, m))
        A, B_, X, Y = [tr((v[0] + l0, v[1] + m)) for v in (a, b, x, y)]
        assert e_cima in H and e_baixo in Ut
        H = (H | Ut) - {e_cima, e_baixo} | {E(A, X), E(B_, Y)}
    # H (ciclo do braco horizontal) colado em T no K pela fronteira coluna m
    e_cima = trE(sh(eb, m, m)); e_baixo = trE(sh(et, m, m))
    A, B_, X, Y = [tr((v[0] + m, v[1] + m)) for v in (a, b, x, y)]
    assert e_cima in H and e_baixo in T, "colagem no canto"
    T = (T | H) - {e_cima, e_baixo} | {E(A, X), E(B_, Y)}
    return T, E((3, m), (1, m + 1))


def ser(C):
    f = lambda T: sorted([sorted(map(list, e)) for e in T])
    return dict(a=C["a"], b=C["b"], x=C["x"], y=C["y"], M=f(C["M"]), K=f(C["K"]),
                B={str(r): f(T) for r, T in C["B"].items()})


def des(D):
    g = lambda L: {frozenset(tuple(v) for v in e) for e in L}
    return dict(a=tuple(D["a"]), b=tuple(D["b"]), x=tuple(D["x"]), y=tuple(D["y"]),
                M=g(D["M"]), K=g(D["K"]), B={int(r): g(T) for r, T in D["B"].items()})


if __name__ == "__main__":
    t0 = time.time()
    arq = os.path.join(os.path.dirname(os.path.abspath(__file__)), "certificado_L.json")
    if os.path.exists(arq):
        C = des(json.load(open(arq))); print("certificado lido de", arq)
    else:
        C = procura(random.Random(6))
        assert C, "nenhum padrao encontrado"
        json.dump(ser(C), open(arq, "w")); print("certificado gravado em", arq)
    a, b, x, y = C["a"], C["b"], C["x"], C["y"]
    eb, et = E(a, b), E(x, y); Q = E((3, 0), (1, 1))
    print("padrao: e_bot =", sorted(eb), " e_top =", sorted(et))
    # (R1) e (R2)
    R2 = adj(a, x) and adj(b, y) and adj(a, b) and adj(x, y)
    R1 = {
        "M ham": ham(box(0, 6, 0, 6), C["M"]),
        "M tem e_top,e_bot": et in C["M"] and sh(eb, 6, 0) in C["M"],
        "K ham": ham(box(0, 6, 0, 6), C["K"]),
        "K tem e_top,e_top^T distintas": et in C["K"] and trE(et) in C["K"] and et != trE(et),
    }
    for r in (6, 8, 10):
        R1["B%d ham" % r] = ham(box(0, r, 0, 6), C["B"][r])
        R1["B%d tem q,e_bot, q!=e_bot" % r] = Q in C["B"][r] and sh(eb, r, 0) in C["B"][r] and Q != sh(eb, r, 0)
    print("(R1)", R1); print("(R2) a~x, b~y:", R2)
    # construcao explicita
    falhas = []
    for m in range(6, 62, 2):
        T, q = monta(m, C)
        n = m + 6
        L = box(0, n, 0, n) - box(0, m, 0, m)
        if not (ham(L, T) and q in T): falhas.append(m)
    print("construcao explicita m=6..60: falhas =", falhas)
    print("tempo %.1fs" % (time.time() - t0))
