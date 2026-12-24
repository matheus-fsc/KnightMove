"""combina2.py — Combina rodadas de interp2.py por modo (pt / sempt) e estimador (razoes / wham).

Para cada combinação: média ponderada em log N, χ² entre rodadas, desvio do exato
e a dispersão EMPÍRICA entre rodadas comparada com a barra média declarada.

Uso: python combina2.py <n> <modos, ex. sempt,pt> <semente> [<semente> ...]
"""
import json, math, pathlib, sys
import numpy as np
from scipy.stats import chi2 as _chi2

AQUI = pathlib.Path(__file__).resolve().parent
N_EXATO = {6: 9862, 8: 13_267_364_410_532}
n = int(sys.argv[1]); sementes = [int(s) for s in sys.argv[3:]]
saida = {}
for modo in sys.argv[2].split(","):
    rs = [json.load(open(AQUI / "resultados" / f"interp2_{n}_{modo}_s{s}.json")) for s in sementes]
    for est in ("razoes", "wham"):
        x = np.array([math.log(r[f"N_{est}"]) for r in rs]); s = np.array([r[f"rel_{est}"] for r in rs])
        w = 1 / s ** 2; m = (w * x).sum() / w.sum(); se = w.sum() ** -0.5
        chi = float((w * (x - m) ** 2).sum()); gl = len(rs) - 1
        disp = float(x.std(ddof=1))
        linha = (f"{modo:5s} {est:6s}: N = {math.exp(m):.5e} ± {100*se:.2f}%  χ²={chi:.2f}/{gl} (p={_chi2.sf(chi, gl):.2f})  "
                 f"barra média/rodada={100*s.mean():.2f}%  dispersão empírica/rodada={100*disp:.2f}%")
        if n in N_EXATO:
            linha += f"  desvio={100*(math.exp(m)/N_EXATO[n]-1):+.2f}% = {(m-math.log(N_EXATO[n]))/se:+.2f}σ"
        tempo = float(np.mean([r["segundos"] for r in rs]))
        print(linha + f"  ({tempo:.0f}s/rodada)")
        saida[f"{modo}_{est}"] = dict(N=math.exp(m), rel=se, chi2=chi, gl=gl, barra_media=float(s.mean()),
                                      dispersao=disp, segundos_por_rodada=tempo,
                                      rodadas=[dict(semente=r["semente"], N=r[f"N_{est}"], rel=r[f"rel_{est}"]) for r in rs])
json.dump(saida, open(AQUI / "resultados" / f"combinada2_{n}_{sys.argv[2].replace(',', '+')}.json", "w"), indent=1)
