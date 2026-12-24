"""funcionais.py: análise exata de rank Ham a partir da enumeração completa.

Lê a saída de enumera_ret (todos os passeios fechados de R x C) e calcula:
  - rank Ham exato e deficit beta1 - rank;
  - arestas sempre usadas / nunca usadas (dados) e as previstas pela
    propagação de grau (local);
  - o espaço A = {f em F2^E : f.T = 0 para todo passeio T} e o subespaço
    K gerado pelas restrições locais: cortes de casa delta(v), proibidas e
    somas de pares de forçadas. deficit = dim A - (V - 1); o "previsto" é
    dim K - (V - 1);
  - representantes de peso mínimo de A fora de K (os funcionais que faltam),
    por busca exaustiva de conjuntos pequenos de arestas.

Uso: funcionais.py saida_enumera.txt [peso_max]
Escrito para a auditoria de 24/12/2026. Álgebra sobre GF(2) com inteiros
Python como vetores de bits.
"""
import sys
from itertools import combinations


def le(caminho):
    with open(caminho) as f:
        R, C, V, E, N = map(int, f.readline().split())
        ar = [tuple(map(int, f.readline().split())) for _ in range(E)]
        tours = [int(f.readline(), 16) for _ in range(N)]
    return R, C, V, E, ar, tours


class Base:
    """Base reduzida incremental (pivô = bit mais alto)."""

    def __init__(self):
        self.piv = {}

    def reduz(self, x):
        while x:
            h = x.bit_length() - 1
            if h not in self.piv:
                return x
            x ^= self.piv[h]
        return 0

    def soma(self, x):
        x = self.reduz(x)
        if x:
            self.piv[x.bit_length() - 1] = x
            return True
        return False

    @property
    def posto(self):
        return len(self.piv)


def nucleo(linhas, E):
    """Base do espaço {f : f.l = 0 para toda linha l} (complemento ortogonal)."""
    # forma escalonada reduzida
    piv = {}
    for l in linhas:
        for p, v in piv.items():
            if (l >> p) & 1:
                l ^= v
        if l:
            p = l.bit_length() - 1
            for q in list(piv):
                if (piv[q] >> p) & 1:
                    piv[q] ^= l
            piv[p] = l
    livres = [e for e in range(E) if e not in piv]
    base = []
    for j in livres:
        f = 1 << j
        for p, v in piv.items():
            if (v >> j) & 1:
                f |= 1 << p
        base.append(f)
    return base, len(piv)


def propaga(V, E, ar):
    viz = [[] for _ in range(V)]
    for i, (u, v) in enumerate(ar):
        viz[u].append(i)
        viz[v].append(i)
    st = [0] * E
    mud = True
    while mud:
        mud = False
        for x in range(V):
            f = sum(st[e] == 1 for e in viz[x])
            nao_p = sum(st[e] != -1 for e in viz[x])
            if nao_p == 2:
                for e in viz[x]:
                    if st[e] == 0:
                        st[e] = 1
                        mud = True
            if f == 2:
                for e in viz[x]:
                    if st[e] == 0:
                        st[e] = -1
                        mud = True
    return st, viz


def main():
    R, C, V, E, ar, tours = le(sys.argv[1])
    pmax = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    nome = lambda e: f"({ar[e][0] // C},{ar[e][0] % C})-({ar[e][1] // C},{ar[e][1] % C})"
    beta1 = E - V + 1
    A, rank = nucleo(tours, E)
    print(f"{R}x{C}: V={V} E={E} beta1={beta1} passeios={len(tours)} rank Ham={rank} deficit={beta1 - rank}")
    tudo = 0
    comum = (1 << E) - 1
    for t in tours:
        tudo |= t
        comum &= t
    nunca = [e for e in range(E) if not (tudo >> e) & 1]
    sempre = [e for e in range(E) if (comum >> e) & 1]
    st, viz = propaga(V, E, ar)
    forc = [e for e in range(E) if st[e] == 1]
    proib = [e for e in range(E) if st[e] == -1]
    print(f"  dados: sempre={len(sempre)} nunca={len(nunca)} | propagação: forçadas={len(forc)} proibidas={len(proib)}")
    if set(sempre) != set(forc) or set(nunca) != set(proib):
        print("  sempre fora da propagação:", [nome(e) for e in sorted(set(sempre) - set(forc))])
        print("  nunca fora da propagação:", [nome(e) for e in sorted(set(nunca) - set(proib))])

    def subesp(proibidas, forcadas):
        K = Base()
        for x in range(V):
            K.soma(sum(1 << e for e in viz[x]))
        for e in proibidas:
            K.soma(1 << e)
        for e in forcadas[1:]:
            K.soma((1 << e) | (1 << forcadas[0]))
        return K

    K = subesp(proib, forc)
    print(f"  previsto pela propagação: {K.posto - (V - 1)}  | com sempre/nunca dos dados: {subesp(nunca, sempre).posto - (V - 1)}")
    # todo gerador de K está em A (conferência)
    TA = Base()
    for f in A:
        TA.soma(f)
    assert all(TA.reduz(v) == 0 for v in K.piv.values()), "restrição local fora de A?"
    extra = Base()
    for v in K.piv.values():
        extra.soma(v)
    faltam = len(A) - K.posto
    print(f"  dim A = {len(A)}, dim K = {K.posto}: faltam {faltam} funcionais")
    if faltam == 0:
        return
    # busca de representantes de peso mínimo: conjuntos de <= pmax arestas
    # com f.T = 0 para todo T. Coluna e = vetor (bits = passeios da base de linhas).
    linhas = list(Base_linhas(tours))
    col = [0] * E
    for i, l in enumerate(linhas):
        for e in range(E):
            if (l >> e) & 1:
                col[e] |= 1 << i
    achados = []
    for k in range(1, pmax + 1):
        # meio a meio: XOR de k colunas = 0
        k1 = k // 2
        tab = {}
        for S in combinations(range(E), k1):
            x = 0
            for e in S:
                x ^= col[e]
            tab.setdefault(x, []).append(S)
        for S2 in combinations(range(E), k - k1):
            x = 0
            for e in S2:
                x ^= col[e]
            for S1 in tab.get(x, ()):
                if S1 and S1[-1] >= S2[0]:
                    continue
                f = 0
                for e in S1 + S2:
                    f |= 1 << e
                if extra.soma(f):
                    achados.append(S1 + S2)
                    print(f"  funcional novo (peso {k}):", [nome(e) for e in S1 + S2])
        if len(achados) >= faltam:
            break
    if len(achados) < faltam:
        print(f"  só {len(achados)} de {faltam} com peso <= {pmax}")


def Base_linhas(tours):
    B = Base()
    for t in tours:
        B.soma(t)
    return B.piv.values()


if __name__ == "__main__":
    main()
