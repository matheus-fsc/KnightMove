"""Construcao explicita do anel (moldura) + faixas de blocos h x L, para todo n par.

Layout (linhas x colunas), tudo semiaberto:
  colunas: F1=[0,6) F2=[6,12) | interior [12, n-12) | G2=[n-12,n-6) G1=[n-6,n)
  linhas do interior: T1=[0,6) T2=[6,12) | faixas de blocos [12, Y1) | B2=[Y1, n-s1) B1=[n-s1, n)
Escadas (pares de colunas/faixas de pecas de largura 6 com fronteiras defasadas de 4 mod 6).
Faixas de blocos: altura h, offsets alternados beta, beta+2 (cadeias verticais em zigue-zague).
Ver prova.md para as escolhas de residuos.
"""
from moldura import faixa_h, faixa_v


def lista(ini, fim_max, passo=6):
    out = []
    x = ini
    while x <= fim_max:
        out.append(x)
        x += passo
    return out


def faixa_blocos(W, beta, L, J):
    """Fronteiras 0, beta, beta+L, ..., beta+J*L, W (ultima peca de largura >= 6)."""
    return [0] + [beta + j * L for j in range(J + 1)] + [W]


def constroi(n, h, L, beta=None):
    assert n % 2 == 0
    t1 = 6
    Y0 = 12
    if h % 2 == 0:
        s1 = next(s for s in (6, 8, 10) if (n - s) % 6 == 4)
        K = (n - Y0 - s1 - 6) // h
        if (n - Y0 - K * h - s1) % 6 == 2:   # s2 = 2 (mod 6) desliga B2 de F2; tira uma faixa
            K -= 1
        assert K >= 1
        Y1 = Y0 + K * h
        s2 = n - Y1 - s1
        F2in = lista(8, n - s1 - 2)
    else:
        # h impar: K par, B2 com altura 10, F2 com lacunas 6/8 de periodo 2h
        s2 = 10
        K = (n - Y0 - s2 - 6) // h
        K -= K % 2
        assert K >= 2
        Y1 = Y0 + K * h
        s1 = n - Y1 - s2
        F2in = [8]
        for i in range(K // 2 + 1):
            E = Y0 + 2 * h * i
            for p in (E - 4, E + 2):
                while p - F2in[-1] > 8:
                    F2in.append(F2in[-1] + (6 if p - F2in[-1] - 6 != 10 and p - F2in[-1] - 6 >= 6 else 8))
                if p > F2in[-1]:
                    assert p - F2in[-1] in (6, 8), (p, F2in[-1])
                    F2in.append(p)
        F2in.append(n - s1 - 2)          # = Y1 + 8: lacuna final 6
        assert F2in[-1] - F2in[-2] == 6
    X0, X1 = 12, n - 12
    W = X1 - X0
    # escadas verticais (linhas absolutas): F1 = F2 + 4, cortada no fim
    F2 = [0] + F2in + [n]
    F1 = [0] + [a + 4 for a in F2in if a + 4 <= F2in[-1] - 2] + [n]
    assert F1[-2] == F2in[-1] - 2
    # escadas horizontais (colunas relativas a X0)
    u1 = next(u for u in (8, 10, 12) if (u - (n - 4)) % 6 == 0)
    T1 = [0] + lista(u1, W - 10) + [W]
    T2 = [0] + lista(u1 - 2, W - 6) + [W]
    assert T1[-2] == W - 10 and T2[-2] == W - 6
    if beta is None:
        beta = u1
    R = []
    R += faixa_v(0, n, 0, 6, F1)
    R += faixa_v(0, n, 6, 12, F2)
    R += faixa_v(0, n, X1, X1 + 6, F2)
    R += faixa_v(0, n, X1 + 6, n, F1)
    R += faixa_h(0, 6, X0, X1, T1)
    R += faixa_h(6, 12, X0, X1, T2)
    R += faixa_h(Y1, Y1 + s2, X0, X1, T2)     # B2 = espelho de T2
    R += faixa_h(Y1 + s2, n, X0, X1, T1)      # B1 = espelho de T1
    # ultima fronteira lambda = beta + J*L da faixa par: W - lambda >= 10 e
    # lambda != fronteiras de T2 (mod 6), para que a cadeia J encoste no zigue-zague de T2
    tau = (u1 - 2) % 6
    J = (W - 10 - beta) // L
    if (beta + J * L - tau) % 6 == 0:
        J -= 1
    assert J >= 0
    blocos = []
    for k in range(K):
        bnd = faixa_blocos(W, beta + (2 if k % 2 else 0), L, J)
        for (r0, r1, c0, c1) in faixa_h(Y0 + k * h, Y0 + (k + 1) * h, X0, X1, bnd):
            if c1 - c0 == L:
                blocos.append(len(R))
            R.append((r0, r1, c0, c1))
    return R, blocos
