"""checador.py -- checador independente dos passeios despejados pelo patching.c.

Não importa nada do repositório nem do C: lê cada linha (sequência das n*m casas),
confere que é uma permutação de 0..n*m-1, que casas consecutivas (inclusive a última
e a primeira) estão a um salto de cavalo, e que não há passeio repetido (como conjunto
de arestas).

Uso: python -I checador.py n m arquivo [arquivo ...]
"""
import sys


def confere(n, m, caminho):
    V = n * m
    vistos = set()
    total = falhas = repetidos = 0
    with open(caminho) as f:
        for linha in f:
            if not linha.strip():
                continue
            total += 1
            seq = [int(x) for x in linha.split()]
            ok = len(seq) == V and sorted(seq) == list(range(V))
            if ok:
                for i in range(V):
                    a, b = seq[i], seq[(i + 1) % V]
                    dr, dc = abs(a // m - b // m), abs(a % m - b % m)
                    if {dr, dc} != {1, 2}:
                        ok = False
                        break
            if not ok:
                falhas += 1
                continue
            chave = frozenset(frozenset((seq[i], seq[(i + 1) % V])) for i in range(V))
            if chave in vistos:
                repetidos += 1
            vistos.add(chave)
    return total, falhas, repetidos


def main():
    n, m = int(sys.argv[1]), int(sys.argv[2])
    tf = tr = 0
    for arq in sys.argv[3:]:
        t, f, r = confere(n, m, arq)
        print(f"{arq}: passeios={t} falhas={f} repetidos={r}")
        tf += f
        tr += r
    print(f"TOTAL falhas={tf} repetidos={tr}")
    sys.exit(1 if tf or tr else 0)


if __name__ == "__main__":
    main()
