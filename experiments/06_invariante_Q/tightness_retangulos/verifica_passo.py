"""verifica_passo.py: verificações finitas do passo da prova dos retângulos.

Independente de faixas.py / certificado_L.json: os blocos são procurados aqui
mesmo, por busca aleatorizada, e toda conferência (passeio hamiltoniano,
cobertura, interseção, conexidade) é refeita com código deste arquivo.

Coordenadas (linha, coluna). Tabuleiro a x b = a linhas, b colunas.
Núcleo N(a x b): sem os 4 cantos; se a = 5, também sem (2,1) e (2,b-2).

  1. Blocos para a faixa a x 6 com q = (3,0)-(1,1): B_r (r x 6, r = 6..11)
     com q e e_bot; M (6 x 6) com e_top e e_bot. Colagem vertical:
     tira e_bot = (h-2,3)-(h-1,1) do bloco de cima e e_top = (0,2)-(1,0) do
     de baixo, põe (h-2,3)-(h,2) e (h-1,1)-(h+1,0). Monta a faixa para
     a = 6..200 e confere ciclo hamiltoniano com q.
  2. Faixa 5 x 8 com q (e a refletida, para o lado B).
  3. Lema 1 ponta a ponta em alguns tabuleiros: g(t) = t + T_faixa + troca.
  4. Cobertura N(A) u N(B) = N(a x b) e interseção N(A) n N(B) = N(a x (m-w))
     transladado, como conjuntos de casas e de arestas.
  5. Conexidade dos núcleos: bases {6,7}x{6,7} e 5x{6,7}, mais varredura.
"""
import random
import sys

sys.setrecursionlimit(100000)
MOV = [(1, 2), (2, 1), (-1, 2), (-2, 1), (1, -2), (2, -1), (-1, -2), (-2, -1)]


def A(u, v):
    return (u, v) if u <= v else (v, u)


def casas(r0, r1, c0, c1):
    return {(r, c) for r in range(r0, r1) for c in range(c0, c1)}


def arestas(S):
    return {A(p, (p[0] + dr, p[1] + dc)) for p in S for dr, dc in MOV if (p[0] + dr, p[1] + dc) in S}


def eh_hamiltoniano(S, T):
    """T (conjunto de arestas) é ciclo hamiltoniano de S?"""
    viz = {p: [] for p in S}
    for u, v in T:
        if u not in viz or v not in viz or abs((u[0] - v[0]) * (u[1] - v[1])) != 2:
            return False
        viz[u].append(v)
        viz[v].append(u)
    if any(len(x) != 2 for x in viz.values()):
        return False
    ini = next(iter(S))
    ant, x, k = None, ini, 0
    while True:
        y = viz[x][0] if viz[x][0] != ant else viz[x][1]
        ant, x, k = x, y, k + 1
        if x == ini:
            break
    return k == len(S)


def busca(S, exigidas, rng, lim=20000, tentativas=2000):
    """Ciclo hamiltoniano de S contendo as arestas exigidas (disjuntas), por DFS
    aleatorizada com Warnsdorff. Devolve conjunto de arestas ou None."""
    viz = {p: [(p[0] + dr, p[1] + dc) for dr, dc in MOV if (p[0] + dr, p[1] + dc) in S] for p in S}
    par = {}
    for u, v in exigidas:
        par[u] = v
        par[v] = u
    n = len(S)
    for _ in range(tentativas):
        u0, v0 = exigidas[0]
        cam = [u0, v0]
        usado = {u0, v0}
        cont = [0]

        def dfs():
            cont[0] += 1
            if cont[0] > lim:
                return False
            x = cam[-1]
            if len(cam) == n:
                return cam[0] in viz[x] and (par.get(x) in (None, cam[-2], cam[0]))
            # se x tem par exigido ainda não visitado, é obrigatório ir a ele
            if x in par and par[x] != cam[-2]:
                y = par[x]
                if y in usado:
                    return False
                cand = [y]
            else:
                cand = [y for y in viz[x] if y not in usado]
                rng.shuffle(cand)
                cand.sort(key=lambda y: sum(z not in usado for z in viz[y]))
            for y in cand:
                if y in usado:
                    continue
                # chegar a y por uma aresta que não é a exigida de y: então y precisa
                # sair pela exigida, a menos que y já tenha o par atrás (impossível)
                if y in par and par[y] != x and par[y] in usado:
                    continue
                cam.append(y)
                usado.add(y)
                # poda: casas livres vizinhas de x perderam x como ponta
                morto = False
                for z in viz[x]:
                    if z not in usado:
                        op = sum(t not in usado for t in viz[z]) + (y in viz[z]) + (cam[0] in viz[z])
                        if op < 2:
                            morto = True
                            break
                if not morto and dfs():
                    return True
                usado.discard(y)
                cam.pop()
            return False

        if dfs():
            T = {A(cam[i], cam[(i + 1) % n]) for i in range(n)}
            if all(A(u, v) in T for u, v in exigidas):
                return T
    return None


def desloca(T, dr, dc=0):
    return {A((u[0] + dr, u[1] + dc), (v[0] + dr, v[1] + dc)) for u, v in T}


Q = A((3, 0), (1, 1))
E_TOP = A((0, 2), (1, 0))


def e_bot(h):
    return A((h - 2, 3), (h - 1, 1))


def blocos(rng):
    B = {}
    for r in range(6, 12):
        T = busca(casas(0, r, 0, 6), [Q, e_bot(r)], rng)
        assert T is not None, f"sem B_{r}"
        B[r] = T
    M = busca(casas(0, 6, 0, 6), [E_TOP, e_bot(6)], rng)
    assert M is not None
    return B, M


def faixa(a, B, M):
    """Faixa a x 6 com q: B_r em cima, depois cópias de M."""
    r = 6 + (a - 6) % 6
    T = set(B[r])
    h = r
    while h < a:
        U = desloca(M, h)
        assert e_bot(h) in T and desloca({E_TOP}, h).pop() in U
        T = (T | U) - {e_bot(h), desloca({E_TOP}, h).pop()}
        T |= {A((h - 2, 3), (h, 2)), A((h - 1, 1), (h + 1, 0))}
        h += 6
    assert h == a
    return T


def nucleo(a, c0, c1):
    S = casas(0, a, c0, c1) - {(0, c0), (a - 1, c0), (0, c1 - 1), (a - 1, c1 - 1)}
    if a == 5:
        S -= {(2, c0 + 1), (2, c1 - 2)}
    return S


def conexo(S):
    if not S:
        return False
    E = arestas(S)
    viz = {p: [] for p in S}
    for u, v in E:
        viz[u].append(v)
        viz[v].append(u)
    ini = next(iter(S))
    vis = {ini}
    pilha = [ini]
    while pilha:
        x = pilha.pop()
        for y in viz[x]:
            if y not in vis:
                vis.add(y)
                pilha.append(y)
    return len(vis) == len(S)


def passo_ok(a, b, w):
    m = b - w
    NA, NB, NF, NI = nucleo(a, 0, m), nucleo(a, w, b), nucleo(a, 0, b), nucleo(a, w, m)
    EA, EB, EF, EI = arestas(NA), arestas(NB), arestas(NF), arestas(NI)
    cob = (NA | NB) == NF and (EA | EB) == EF
    inter = (NA & NB) == NI and (EA & EB) == EI
    return cob, inter, conexo(NI)


def main():
    rng = random.Random(20261224)
    B, M = blocos(rng)
    print("blocos achados: B_r (r = 6..11) com q e e_bot; M com e_top e e_bot")
    # R1: arestas exigidas presentes e distintas; R2: arestas novas são de cavalo
    assert all(Q in B[r] and e_bot(r) in B[r] and Q != e_bot(r) for r in B)
    assert E_TOP in M and e_bot(6) in M and E_TOP != e_bot(6)
    for h in (6, 7, 8):
        for u, v in [((h - 2, 3), (h, 2)), ((h - 1, 1), (h + 1, 0))]:
            assert abs((u[0] - v[0]) * (u[1] - v[1])) == 2
    falhas = [a for a in range(6, 201) if not (eh_hamiltoniano(casas(0, a, 0, 6), faixa(a, B, M)) and Q in faixa(a, B, M))]
    print("faixa a x 6 com q, a = 6..200, falhas:", falhas)

    T58 = busca(casas(0, 5, 0, 8), [Q], rng)
    print("5 x 8 com q:", T58 is not None and eh_hamiltoniano(casas(0, 5, 0, 8), T58))
    print("5 x 6 com q:", busca(casas(0, 5, 0, 6), [Q], rng, lim=100000, tentativas=50) is not None)

    # Lema 1 ponta a ponta: A = [0,m) colunas, faixa = [m,b) colunas
    for a, b, w in [(6, 18, 6), (7, 18, 6), (8, 18, 6), (6, 21, 6), (5, 22, 8), (5, 26, 8)]:
        m = b - w
        F = faixa(a, B, M) if w == 6 else T58
        # a faixa é a x w em (linha, coluna); a colagem usa q = (3,m)-(1,m+1)
        F = desloca(F, 0, m)
        assert A((3, m), (1, m + 1)) in F
        ab = A((0, m - 1), (2, m - 2))
        ok = True
        for _ in range(6):
            t = busca(casas(0, a, 0, m), [ab], rng)
            t2 = busca(casas(0, a, 0, m), [ab], rng)
            if t is None or t2 is None:
                ok = None
                break
            g = lambda x: (x | F) ^ {ab, A((3, m), (1, m + 1)), A((0, m - 1), (1, m + 1)), A((2, m - 2), (3, m))}
            S = casas(0, a, 0, b)
            ok &= eh_hamiltoniano(S, g(t)) and eh_hamiltoniano(S, g(t2)) and (g(t) ^ g(t2)) == (t ^ t2)
        print(f"Lema 1 ponta a ponta {a}x{b} (w={w}):", ok)

    # cobertura, interseção e conexidade da interseção
    ruins = []
    for a in range(6, 31):
        for b in range(18, 61):
            if not all(passo_ok(a, b, 6)):
                ruins.append((a, b))
    print("passo a x b, w = 6, a = 6..30, b = 18..60, falhas:", ruins)
    print("passo a x b, w = 6, b = 17 (abaixo do limiar):", [a for a in range(6, 12) if not all(passo_ok(a, 17, 6))])
    print("passo 5 x b, w = 8, b = 22..80, falhas:", [b for b in range(22, 81) if not all(passo_ok(5, b, 8))])
    print("passo 5 x b, w = 8, b = 20, 21 (abaixo do limiar):", [(b, passo_ok(5, b, 8)) for b in (20, 21)])

    # conexidade dos núcleos: bases e varredura
    print("núcleos conexos, bases {6,7}x{6,7}:", all(conexo(nucleo(a, 0, k)) for a in (6, 7) for k in (6, 7)))
    print("núcleos conexos, bases 5x6, 5x7:", [conexo(nucleo(5, 0, k)) for k in (6, 7)])
    print("núcleos conexos a,k em 6..30:", all(conexo(nucleo(a, 0, k)) for a in range(6, 31) for k in range(6, 31)))
    print("núcleos conexos 5 x k, k = 6..60:", all(conexo(nucleo(5, 0, k)) for k in range(6, 61)))
    # passo da indução da conexidade: N(a x k) = N(a x [0,k-2)) u N(a x [2,k)) como casas, com interseção não vazia
    def split_cols(a, k):
        S1, S2 = nucleo(a, 0, k - 2), nucleo(a, 2, k)
        return (S1 | S2) == nucleo(a, 0, k) and bool(S1 & S2)
    print("divisão por colunas cobre (a = 5..30, k = 8..40):", all(split_cols(a, k) for a in range(5, 31) for k in range(8, 41)))
    print("divisão por colunas em k = 7 (deve falhar para a = 5?):", [a for a in range(5, 12) if not split_cols(a, 7)])


if __name__ == "__main__":
    main()
