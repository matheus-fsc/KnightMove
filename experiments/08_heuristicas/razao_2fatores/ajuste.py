"""ajuste.py: ajustes de ln r(n) nos quadrados (dados de cadeia2f.txt e o exato do 6x6).

Mínimos quadrados ponderados por 1/erro(ln r). Imprime coeficientes e χ².
"""
import re

import numpy as np

dados = {6: (0.27216, 0.0002)}  # 6x6 exato (9862 / 36236); erro simbólico
for linha in open(__file__.replace("ajuste.py", "cadeia2f.txt")):
    m = re.match(r"(\d+)x(\d+) r=([0-9.]+) \+- ([0-9.]+)", linha)
    if m and m.group(1) == m.group(2) and int(m.group(1)) not in dados:  # primeira rodada de cada n
        dados[int(m.group(1))] = (float(m.group(3)), float(m.group(4)))
n = np.array(sorted(dados), dtype=float)
r = np.array([dados[k][0] for k in sorted(dados)])
e = np.array([dados[k][1] for k in sorted(dados)])
y, s = np.log(r), e / r
for corte in (6, 8):
    sel = n >= corte
    for nome, X in [("a + b n", np.c_[np.ones_like(n), n]),
                    ("a + c n^2", np.c_[np.ones_like(n), n ** 2]),
                    ("a + b n + c n^2", np.c_[np.ones_like(n), n, n ** 2])]:
        X = X[sel]
        w = 1 / s[sel]
        c, *_ = np.linalg.lstsq(X * w[:, None], y[sel] * w, rcond=None)
        chi = float(np.sum(((X @ c - y[sel]) / s[sel]) ** 2))
        print(f"n >= {corte}: {nome:16s} coef = {np.round(c, 5)}  chi2 = {chi:.1f} ({sel.sum() - X.shape[1]} gl)")
