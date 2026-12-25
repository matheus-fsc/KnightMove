"""diversidade.py -- quão parecidos são os passeios que um método produz em sequência.

Para os K primeiros passeios de um despejo (uma sequência de casas por linha), mede a
distância entre passeios = número de arestas de um que não estão no outro (0 a V), em
pares consecutivos e em 2000 pares aleatórios, e divide por V.
Não importa nada do repositório.

Uso: python -I diversidade.py rotulo arquivo [K]
"""
import random
import statistics
import sys


def arestas(seq):
    V = len(seq)
    return frozenset(frozenset((seq[i], seq[(i + 1) % V])) for i in range(V))


def main():
    rot, arq = sys.argv[1], sys.argv[2]
    K = int(sys.argv[3]) if len(sys.argv) > 3 else 1000
    T = []
    with open(arq) as f:
        for ln in f:
            if len(T) >= K:
                break
            T.append(arestas([int(x) for x in ln.split()]))
    V = len(next(iter(T)))
    cons = [len(T[i] - T[i + 1]) / V for i in range(len(T) - 1)]
    rng = random.Random(1)
    ale = []
    for _ in range(2000):
        a, b = rng.sample(range(len(T)), 2)
        ale.append(len(T[a] - T[b]) / V)
    print(f"{rot}: K={len(T)} V={V} consecutivos mediana={statistics.median(cons):.4f} media={statistics.mean(cons):.4f} "
          f"pares_aleatorios mediana={statistics.median(ale):.4f} min={min(ale):.4f}")


if __name__ == "__main__":
    main()
