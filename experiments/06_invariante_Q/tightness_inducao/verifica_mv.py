"""Verifica as pecas geometricas do passo tight(n-6) => tight(n) (prova_passo.md, Lemas 2-4).

Para cada n par:
  (L2) cobertura: A u B u C u D = bulk(n) (como conjuntos de arestas);
  (L3) as tres intersecoes A^B, C^D, (AuB)^(CuD) (complexos: vertices em comum,
       arestas em comum) sao EXATAMENTE o bulk de um retangulo
       m x (m-6), m x (m-6) e (m-6) x n, transladado;
  (L4) essas intersecoes sao conexas.
E, para n pequeno, confere o rank direto da soma dos 4 espacos de ciclos contra
dim Z_bulk(n) = 3n^2-12n+5 (mesmo teste que t4.py, independente).
Tambem testa o Lema de Mayer-Vietoris em instancias aleatorias pequenas.
"""
import sys, os, random, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib_passo import E, edges, box, cantos, bulk, comps, verts, rank


def retbulk(r0, r1, c0, c1):
    """vertices e arestas do bulk do retangulo [r0,r1)x[c0,c1)."""
    V = box(r0, r1, c0, c1) - cantos(r0, r1, c0, c1)
    return V, edges(V)


def pecas(n):
    m = n - 6
    bs = [(0, m, 0, m), (0, m, 6, n), (6, n, 0, m), (6, n, 6, n)]
    A, B, C, D = [bulk(*b) for b in bs]
    vA, vB, vC, vD = [box(*b) - cantos(*b) for b in bs]
    return m, (A, B, C, D), (vA, vB, vC, vD)


def checa(n):
    m, (A, B, C, D), (vA, vB, vC, vD) = pecas(n)
    cobre = (A | B | C | D) == bulk(0, n, 0, n)
    out = {"cobre": cobre}
    # intersecoes como complexos
    I = [((vA & vB), A & B, (0, m, 6, m)),
         ((vC & vD), C & D, (6, n, 6, m)),
         (((vA | vB) & (vC | vD)), (A | B) & (C | D), (6, m, 0, n))]
    for nome, (VI, EI, ret) in zip(("AB", "CD", "ABCD"), I):
        VR, ER = retbulk(*ret)
        out[nome + "_eh_retbulk"] = (VI == VR and EI == ER)
        out[nome + "_conexa"] = comps(VI, EI) == 1
    return out


def ciclos(Es):
    """base de ciclos fundamentais (floresta geradora) de um grafo dado por arestas."""
    ad = {}
    for e in Es:
        a, b = tuple(e); ad.setdefault(a, []).append(b); ad.setdefault(b, []).append(a)
    P, tr = {}, set()
    for r in ad:
        if r in P: continue
        P[r] = frozenset(); st = [r]
        for u in st:
            for w in ad[u]:
                if w not in P:
                    P[w] = P[u] ^ {E(u, w)}; tr.add(E(u, w)); st.append(w)
    return [P[tuple(e)[0]] ^ P[tuple(e)[1]] ^ {e} for e in Es - tr]


def dimZ(Es):
    V = verts(Es)
    return len(Es) - len(V) + comps(V, Es)


def mv_aleatorio(rng, trials=200):
    """Lema MV: se G1^G2 (complexo) e conexo e nao vazio, Z(G1)+Z(G2)=Z(G1uG2).
    Testa em subgrafos aleatorios do grafo do cavalo 7x7; conta tambem os casos
    com intersecao desconexa (onde a igualdade pode falhar) para contraste."""
    U = box(0, 7, 0, 7); EU = sorted(edges(U), key=lambda e: sorted(e))
    ok = falhas_desc = desc = conex = 0
    for _ in range(trials):
        # duas regioes retangulares sobrepostas, com ~8% das arestas apagadas
        def reg():
            r0, c0 = rng.randrange(0, 3), rng.randrange(0, 3)
            R = box(r0, r0 + rng.randrange(4, 8 - r0), c0, c0 + rng.randrange(4, 8 - c0))
            return {e for e in edges(R) if rng.random() < 0.92}
        E1, E2 = reg(), reg()
        V1, V2 = verts(E1), verts(E2)
        VI, EI = V1 & V2, E1 & E2
        idx = {e: i for i, e in enumerate(EU)}
        soma = rank(ciclos(E1) + ciclos(E2), idx)
        alvo = dimZ(E1 | E2)
        if VI and comps(VI, EI) == 1:
            conex += 1; ok += (soma == alvo)
        else:
            desc += 1; falhas_desc += (soma < alvo)
    return conex, ok, desc, falhas_desc


if __name__ == "__main__":
    t0 = time.time()
    print("(L2-L4) geometria, n par de 14 a 80:")
    for n in range(14, 82, 2):
        o = checa(n)
        tudo = all(o.values())
        if not tudo or n <= 22 or n % 20 == 0:
            print(" n=%d m=%d" % (n, n - 6), o, flush=True)
    print("tempo geometria %.1fs" % (time.time() - t0))
    print("conexidade dos retangulos de lado curto 4 usados em n=16:",
          {r: comps(*retbulk(0, r[0], 0, r[1])) == 1 for r in ((10, 4), (4, 10), (4, 16), (16, 4))})
    print("lado curto 2 (n=14) -- deve falhar:",
          {r: comps(*retbulk(0, r[0], 0, r[1])) for r in ((8, 2), (2, 14))}, "componentes")
    rng = random.Random(2026)
    c, ok, d, fd = mv_aleatorio(rng)
    print("MV aleatorio 7x7: intersecao conexa %d casos, igualdade em %d;"
          " desconexa %d casos, soma < Z(uniao) em %d" % (c, ok, d, fd))
    print("rank direto da soma (independente de t4.py):")
    for n in (14, 16, 18, 20, 22):
        m, Ps, _ = pecas(n)
        tudo = bulk(0, n, 0, n); idx = {e: i for i, e in enumerate(tudo)}
        g = [c for P in Ps for c in ciclos(P)]
        print("  n=%d rank soma %d  dim Z_bulk %d  formula %d" %
              (n, rank(g, idx), dimZ(tudo), 3 * n * n - 12 * n + 5), flush=True)
    print("tempo total %.1fs" % (time.time() - t0))
