"""A3-ii: distribuicao de referencia do numero de fatores irredutiveis (e do maior grau) de polinomios
monicos aleatorios mod p. Uso: python referencia_aleatoria.py grau quantos p semente saida.json
Precisa de python-flint (instalado fora do venv, via PYTHONPATH)."""
import sys, json, random, time
import flint

g, N, p, sem, saida = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
rng = random.Random(sem)
res = []
t0 = time.time()
for k in range(N):
    f = flint.nmod_poly([rng.randrange(p) for _ in range(g)] + [1], p)
    graus = sorted(d.degree() for d, e in f.factor()[1] for _ in range(e))
    res.append(graus)
    if k % 10 == 0:
        print(k, len(graus), graus[-1], f"{time.time() - t0:.0f}s", file=sys.stderr, flush=True)
json.dump({"grau": g, "p": p, "semente": sem, "n": N, "graus_dos_fatores": res,
           "tempo_s": round(time.time() - t0, 1)}, open(saida, "w"))
