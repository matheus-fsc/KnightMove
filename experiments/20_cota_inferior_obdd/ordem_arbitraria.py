"""Exp. 20, Teorema 2 (ordem arbitraria, n x n): executa a prova construtiva para ordens concretas.

Para uma ordem pi das arestas do grafo do cavalo n x n (n par, n >= 32):
  1. ladrilhamentos T0 (limites 0,8,16,...) e T1 (limites 0,12,20,...), blocos de lado em {8,10,12,14};
  2. blocos internos de T0 (indices 1..k-2): R(t), U(t), M(t) relativos a E' (catalogo);
     t = menor prefixo com R(t) >= ceil(k'^2/2);
  3. conta blocos 8x8 mistos em T0 e em T1 e escolhe o ladrilhamento com mais;
  4. em cada bloco misto escolhe um 4-ciclo Q de S bicromatico e usa o par (C_Q, C'_Q);
  5. monta a familia {T_x : x em {0,1}^m} pelo Lema A e confere: tours, vetores de
     graus-esquerda distintos (=> todos os cruzados falham), amostra de cruzados pela checagem
     generica.  Confere tambem a cota garantida m >= ceil(ceil(k'/2)/5).
Grava ordem_arbitraria.json."""
import sys, os, json, random, math, itertools
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blocos import *
AQUI = os.path.dirname(os.path.abspath(__file__))
CAT = json.load(open(os.path.join(AQUI, "catalogo.json")))
ELIN = [tuple(map(tuple, e)) for e in CAT["Elinha"]]
TROCA = [{"Q": [tuple(v) for v in s["Q"]], "C": [tuple(v) for v in s["C"]], "Cl": [tuple(v) for v in s["Cl"]]} for s in CAT["troca8"]]

def lims(n, desl):
    k = n // 8
    if desl == 0:
        return [8*j for j in range(k)] + [n]
    r = n % 8; jmax = k - 1 if r >= 4 else k - 2
    return [0] + [8*j + 4 for j in range(1, jmax + 1)] + [n]

def arestas(n):
    E = []
    for r in range(n):
        for c in range(n):
            for dr, dc in MOV:
                q = (r+dr, c+dc)
                if 0 <= q[0] < n and 0 <= q[1] < n and (r, c) < q: E.append(frozenset(((r, c), q)))
    return E

def ordens(n, E, rng):
    out = {}
    o = E[:]; rng.shuffle(o); out["aleatoria"] = o
    out["colunas(max col)"] = sorted(E, key=lambda e: (max(p[1] for p in e), min(p[1] for p in e), sorted(e)))
    # adversaria: bloco a bloco de T0 (serpentina), arestas internas de cada bloco juntas
    def chave_bloco(e):
        p = min(e); bi, bj = min(p[0]//8, n//8 - 1), min(p[1]//8, n//8 - 1)
        return (bi, bj if bi % 2 == 0 else -bj, sorted(e))
    out["bloco-a-bloco T0"] = sorted(E, key=chave_bloco)
    # por distancia ao canto (frente de onda diagonal)
    out["diagonal"] = sorted(E, key=lambda e: (sum(map(sum, e)), sorted(e)))
    # espiral de fora para dentro
    out["espiral"] = sorted(E, key=lambda e: (min(min(p[0], p[1], n-1-p[0], n-1-p[1]) for p in e), sorted(e)))
    return out

def blocos_de(n, desl):
    lr = lims(n, desl)
    return [(lr[i], lr[j], lr[i+1]-lr[i], lr[j+1]-lr[j], i, j) for i in range(len(lr)-1) for j in range(len(lr)-1)], lr

def Elinha_global(r0, c0):
    return [frozenset(((p[0]+r0, p[1]+c0), (q[0]+r0, q[1]+c0))) for p, q in ELIN]

def roda(n, nome, ordem, rng, nmembros=200, namostra=2000):
    k = n // 8; kp = k - 2
    pos = {e: t for t, e in enumerate(ordem)}
    # passo 2: blocos internos de T0
    internos = [(8*i, 8*j) for i in range(1, k-1) for j in range(1, k-1)]
    Eb = {b: Elinha_global(*b) for b in internos}
    ultimo = sorted(max(pos[e] for e in Eb[b]) for b in internos)
    alvo = math.ceil(kp*kp/2)
    t = ultimo[alvo-1] + 1        # prefixo = primeiras t arestas; R(t) = alvo
    esq = lambda e: pos[e] < t
    cls = {}
    for b in internos:
        lidos = sum(esq(e) for e in Eb[b])
        cls[b] = "R" if lidos == len(Eb[b]) else ("U" if lidos == 0 else "M")
    nR = sum(v == "R" for v in cls.values()); nU = sum(v == "U" for v in cls.values()); nM = kp*kp - nR - nU
    adj = 0
    for (r0, c0) in internos:
        for (dr, dc) in ((8, 0), (0, 8)):
            v = (r0+dr, c0+dc)
            if v in cls and {cls[(r0, c0)], cls[v]} == {"R", "U"}: adj += 1
    mu = nM + adj
    # passo 3: blocos 8x8 mistos em cada ladrilhamento
    mistos = {}
    for desl in (0, 1):
        bl, lr = blocos_de(n, desl)
        ms = []
        for (r0, c0, a, b, i, j) in bl:
            if (a, b) != (8, 8): continue
            Ep = Elinha_global(r0, c0)
            s = {esq(e) for e in Ep}
            if len(s) == 2: ms.append((r0, c0))
        mistos[desl] = ms
    desl = 0 if len(mistos[0]) >= len(mistos[1]) else 1
    bl, lr = blocos_de(n, desl)
    # passo 4: par (C, C') por bloco misto
    pares = {}
    for (r0, c0) in mistos[desl]:
        for s in TROCA:
            Q = [(p[0]+r0, p[1]+c0) for p in s["Q"]]
            ladoQ = {esq(frozenset((Q[i], Q[(i+1) % 4]))) for i in range(4)}
            if len(ladoQ) == 2:
                pares[(r0, c0)] = (s["C"], s["Cl"]); break
        assert (r0, c0) in pares, "bloco misto sem Q bicromatico (contradiz Gamma_S conexo)"
    m = len(pares)
    garantido = math.ceil(math.ceil(kp/2)/5)
    # passo 5: familia
    chaves = sorted(pares)
    idx_bloco = {(r0, c0): (i, j) for (r0, c0, a, b, i, j) in bl}
    def membro(x):
        ciclos = {}
        for (r0, c0, a, b, i, j) in bl:
            if (r0, c0) in pares:
                ciclos[(i, j)] = pares[(r0, c0)][x[chaves.index((r0, c0))]]
            else:
                ciclos[(i, j)] = [tuple(v) for v in CAT["formas"][f"{a}x{b}"]]
        return junta_blocos(ciclos, lr, lr)
    xs = {tuple([0]*m)}
    for q in range(m):
        y = [0]*m; y[q] = 1; xs.add(tuple(y))
    while len(xs) < min(nmembros, 2**m): xs.add(tuple(rng.randrange(2) for _ in range(m)))
    xs = sorted(xs)
    V = [(r, c) for r in range(n) for c in range(n)]
    vid = {v: i for i, v in enumerate(V)}
    Es = [membro(x) for x in xs]
    tours = all(eh_ciclo_hamiltoniano(E, V) for E in Es)
    DL = np.zeros((len(Es), len(V)), np.int8)
    for kk, E in enumerate(Es):
        for e in E:
            if esq(e):
                for p in e: DL[kk, vid[p]] += 1
    distintos = len({DL[kk].tobytes() for kk in range(len(Es))}) == len(Es)
    falhas = 0
    for _ in range(namostra):
        i, j = rng.randrange(len(Es)), rng.randrange(len(Es))
        if i == j: continue
        U = {e for e in Es[i] if esq(e)} | {e for e in Es[j] if not esq(e)}
        if eh_ciclo_hamiltoniano(U, V): falhas += 1
    return {"n": n, "ordem": nome, "t": t, "k_linha": kp, "R": nR, "U": nU, "M": nM,
            "adj_RU": adj, "mu": mu, "mu_garantido_min": math.ceil(kp/2),
            "mistos_T0": len(mistos[0]), "mistos_T1": len(mistos[1]), "ladrilhamento": desl,
            "m": m, "m_garantido_min": garantido, "familia_2^m": f"2^{m}",
            "membros_conferidos": len(Es), "todos_tours": tours, "graus_esq_distintos": distintos,
            "cruzados_amostrados": namostra, "cruzados_que_sao_tour": falhas}

if __name__ == "__main__":
    rng = random.Random(2026)
    res = []
    for n in (32, 38, 48):
        E = arestas(n)
        for nome, o in ordens(n, E, rng).items():
            r = roda(n, nome, o, rng, nmembros=60 if n == 48 else 120, namostra=400)
            print(r, flush=True); res.append(r)
    json.dump(res, open(os.path.join(AQUI, "ordem_arbitraria.json"), "w"), indent=1)
