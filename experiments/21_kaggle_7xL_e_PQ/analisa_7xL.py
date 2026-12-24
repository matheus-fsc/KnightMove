#!/usr/bin/env python3
"""
analisa_7xL.py -- le resultados_7.json (saida do kernel knight-dag-7xl), confere N exato contra
OEIS A193054 (7 x 2n; DATA da pagina, consultada em 2026-12-24) e imprime a tabela por tabuleiro,
fronteiras e o incremento por coluna em regime (Delta total / Delta L).

Uso: python analisa_7xL.py saidas_kaggle/resultados_7.json
"""
import json
import sys

A193054 = [0, 0, 1067638, 34524432316, 1250063279938854, 38350427205194670084,
           1254934986399237346242334, 40157773188600794694366079616,
           1293153423896688571314211086231916]   # a(n) = N(7 x 2n), n = 1..9
res = json.load(open(sys.argv[1]))
tabs = sorted((v for k, v in res.items() if isinstance(v, dict)), key=lambda v: v["L"])
med = ["alc", "poda", "red", "zdd"]
print("tabuleiro | N | = A193054 | " + " | ".join("max " + m for m in med) + " | " + " | ".join("total " + m for m in med))
for v in tabs:
    L, N = v["L"], int(v["N"])
    oe = (N == A193054[L // 2 - 1]) if L % 2 == 0 and L // 2 <= len(A193054) else None
    print(f"7x{L} | {N} | {oe} | " + " | ".join(f"{v['max_camada'][m]:,}" for m in med) + " | "
          + " | ".join(f"{v['total'][m]:,}" for m in med))
for v in tabs:
    print(f"\n7x{v['L']}: fronteira B_j [alc, poda, red, zdd], soma por coluna e max por coluna")
    for j in range(v["L"]):
        j = str(j)
        print(f"  j={j:>2} B={v['fronteiras'][j]}  col={[v['por_coluna'][j][m] for m in med]}"
              f"  maxcol={[v['max_por_coluna'][j][m] for m in med]}")
for a, b in zip(tabs, tabs[1:]):
    dL = b["L"] - a["L"]
    print(f"\nDelta total / Delta L entre 7x{a['L']} e 7x{b['L']}: "
          + ", ".join(f"{m} {(b['total'][m] - a['total'][m]) / dL:,.0f}" for m in med))
