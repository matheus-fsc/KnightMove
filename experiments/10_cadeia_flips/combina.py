"""combina.py — Combina rodadas independentes de interp.py (média ponderada pelo inverso da variância + χ²).

Uso: python combina.py <n> <semente> [<semente> ...]
"""
import json
import math
import pathlib
import sys

from scipy.stats import chi2 as _chi2

AQUI = pathlib.Path(__file__).resolve().parent
N_EXATO = {6: 9862, 8: 13_267_364_410_532}

n = int(sys.argv[1])
sementes = [int(s) for s in sys.argv[2:]]
rs = [json.load(open(AQUI / "resultados" / f"interp{n}_s{s}.json")) for s in sementes]
# combina em log N (as barras são relativas e as estimativas são produtos de razões)
x = [math.log(r["N"]) for r in rs]
s = [r["rel"] for r in rs]
w = [1 / v ** 2 for v in s]
m = sum(wi * xi for wi, xi in zip(w, x)) / sum(w)
se = sum(w) ** -0.5
chi = sum(wi * (xi - m) ** 2 for wi, xi in zip(w, x))
gl = len(rs) - 1
saida = []
for r in rs:
    saida.append(f"  semente {r['semente']}: N = {r['N']:.5e} ± {100*r['rel']:.2f}%")
N = math.exp(m)
saida.append(f"  combinada ({len(rs)} rodadas): N = {N:.5e} ± {100*se:.2f}%   χ² = {chi:.2f} com {gl} gl (p = {_chi2.sf(chi, gl):.2f})")
if n in N_EXATO:
    saida.append(f"  exato = {N_EXATO[n]:.5e}   desvio = {100*(N/N_EXATO[n]-1):+.2f}% = {(m-math.log(N_EXATO[n]))/se:+.2f}σ")
print("\n".join(saida))
json.dump({"n": n, "sementes": sementes, "N": N, "rel": se, "chi2": chi, "gl": gl,
           "rodadas": [{"semente": r["semente"], "N": r["N"], "rel": r["rel"]} for r in rs]},
          open(AQUI / "resultados" / f"combinada_{n}.json", "w"), indent=1)
