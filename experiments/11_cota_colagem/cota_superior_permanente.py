# Cota superior exata de N(h,L) (passeios fechados não orientados no tabuleiro h×L) via permanente.
#
# Ideia (Schröer–Wegener 1998, FMSD 13:235–253): cada passeio dá 2 coberturas por ciclos dirigidas
# (2 orientações). Como o grafo do cavalo é bipartido, uma cobertura dirigida = par (M1, M2) de
# emparelhamentos perfeitos (M1: brancas→pretas, M2: pretas→brancas). Logo
#     N ≤ perm(A)/2 = pm²/2,          pm = nº de emparelhamentos perfeitos do grafo do cavalo h×L.
# Refinamento de Schröer–Wegener: os 4 cantos têm grau 2; num passeio cada canto entra por um
# vizinho e sai pelo outro (sem 2-ciclo). Então, para cada canto, um dos emparelhamentos usa a
# aresta para o vizinho x e o outro usa a aresta para y. Somando as 2^4 escolhas s:
#     N ≤ ½ Σ_s m(s)·m(s̄),           m(s) = nº de emparelhamentos perfeitos com as arestas fixadas por s.
#
# Contagem de emparelhamentos: DP exata (inteiros Python) em ordem coluna a coluna; o estado é a
# máscara das próximas 2h+2 casas já emparelhadas.
#
# uso: python3 -I cota_superior_permanente.py            (validação 8×8 + tabela 6×L, L = 5..100)
import math, itertools, sys, json, time

MOV = [(1, 2), (2, 1), (-1, 2), (-2, 1), (1, -2), (2, -1), (-1, -2), (-2, -1)]


def vizinhos(h, L, r, c):
    return [(r + dr, c + dc) for dr, dc in MOV if 0 <= r + dr < h and 0 <= c + dc < L]


def emparelhamentos(h, L, proibidas=frozenset()):
    """Nº de emparelhamentos perfeitos do grafo do cavalo h×L sem as arestas proibidas."""
    n = h * L
    idx = lambda r, c: c * h + r
    fwd = []
    for i in range(n):
        c, r = divmod(i, h)
        ds = []
        for (r2, c2) in vizinhos(h, L, r, c):
            j = idx(r2, c2)
            if j > i and frozenset((i, j)) not in proibidas:
                ds.append(j - i)
        fwd.append(ds)
    dp = {0: 1}
    for i in range(n):
        novo = {}
        for m, v in dp.items():
            if m & 1:
                k = m >> 1
                novo[k] = novo.get(k, 0) + v
                continue
            for d in fwd[i]:
                if not (m >> d) & 1:
                    k = (m | (1 << d)) >> 1
                    novo[k] = novo.get(k, 0) + v
        dp = novo
    return dp.get(0, 0)


def cota_cantos(h, L):
    """½ Σ_s m(s)·m(s̄), com s = escolha, em cada canto, de qual vizinho vai para M1."""
    idx = lambda r, c: c * h + r
    cantos = [(0, 0), (0, L - 1), (h - 1, 0), (h - 1, L - 1)]
    viz = []
    for (r, c) in cantos:
        v = vizinhos(h, L, r, c)
        assert len(v) == 2, (r, c, v)
        viz.append((idx(r, c), [idx(*x) for x in v]))
    cache = {}

    def m(s):
        if s not in cache:
            # s[k] = vizinho escolhido no canto k: proíbe a outra aresta do canto
            proib = frozenset(frozenset((a, nb[1 - s[k]])) for k, (a, nb) in enumerate(viz))
            cache[s] = emparelhamentos(h, L, proib)
        return cache[s]

    tot = 0
    for s in itertools.product((0, 1), repeat=4):
        sb = tuple(1 - x for x in s)
        tot += m(s) * m(sb)
    assert tot % 2 == 0
    return tot // 2, cache


def bregman_ln(h, L):
    """ln de ½·∏_v (d_v!)^{1/d_v} (Brégman–Minc para perm(A), dividido por 2)."""
    return sum(math.lgamma(len(vizinhos(h, L, r, c)) + 1) / len(vizinhos(h, L, r, c))
               for r in range(h) for c in range(L)) - math.log(2)


def main():
    t0 = time.time()
    # --- validação contra Schröer–Wegener 1998 (8×8) ---
    pm8 = emparelhamentos(8, 8)
    print(f"8x8: pm = {pm8}  (Schröer–Wegener: alpha = 2849759680)  confere={pm8 == 2849759680}")
    u8, cache8 = cota_cantos(8, 8)
    vals = sorted(set(cache8.values()), reverse=True)
    print(f"8x8: m(s) distintos = {vals}  (S-W: 193405920, 187437120, 166119264, 177949568)")
    print(f"8x8: cota com cantos = {u8} = {u8:.4e}  (S-W: <= 2.544e17)")
    print(f"8x8: N exato = 13267364410532;  pm^2/2 = {pm8**2 // 2:.4e}")
    # --- 6×6: sanidade ---
    pm6 = emparelhamentos(6, 6); u6, _ = cota_cantos(6, 6)
    print(f"6x6: pm = {pm6}, pm^2/2 = {pm6**2 // 2}, cota cantos = {u6}, N = 9862")
    sys.stdout.flush()

    # --- tabela 6×L ---
    lnN = {}
    for r in open('lambda6_tmE_6_100.txt'):
        p = r.split()
        lnN[int(p[1])] = float(p[2]) if p[2] != '-inf' else float('-inf')
    res = {}
    print("\n L |   ln(pm²/2) |  ln U_cantos |   ln N(6,L) | ln(U/N) | U^(1/6L) | N^(1/6L) | Brégman^(1/6L)")
    for L in list(range(5, 21)) + [24, 30, 40, 50, 60, 70, 80, 90, 100]:
        pm = emparelhamentos(6, L)
        u, _ = cota_cantos(6, L)
        lu0 = math.log(pm) * 2 - math.log(2)
        lu = math.log(u)
        ln_n = lnN[L]
        lb = bregman_ln(6, L)
        res[L] = {"pm": str(pm), "U_cantos": str(u), "ln_pm2_2": lu0, "ln_U": lu, "ln_N": ln_n,
                  "ln_Bregman": lb}
        print(f"{L:3d} | {lu0:11.4f} | {lu:12.4f} | {ln_n:11.4f} | {lu - ln_n:7.3f} | "
              f"{math.exp(lu / (6 * L)):.6f} | {math.exp(ln_n / (6 * L)):.6f} | {math.exp(lb / (6 * L)):.6f}")
        sys.stdout.flush()
    # taxa por casa no limite: razão de colunas consecutivas
    a, b = 90, 100
    pa, pb = int(res[a]["pm"]), int(res[b]["pm"])
    taxa = math.exp(2 * (math.log(pb) - math.log(pa)) / (6 * (b - a)))
    taxaN = math.exp((lnN[b] - lnN[a]) / (6 * (b - a)))
    print(f"\ntaxa por casa (diferença L=90→100): permanente {taxa:.6f}   passeios {taxaN:.6f}")
    json.dump(res, open('cota_superior_permanente.json', 'w'), indent=1)
    print(f"tempo total {time.time() - t0:.1f}s")


if __name__ == '__main__':
    main()
