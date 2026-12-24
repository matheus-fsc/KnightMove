"""valida_marginais.py — reencaixe (ou flips) em 6×L contra as marginais EXATAS por aresta do amostrador (15).

Uso: python valida_marginais.py R L marg_exatas.txt saida.json arq1 [arq2 ...]
  marg_exatas.txt: saída arq_marginais do amostrador.c (i r1 c1 r2 c2 marg).
Erro de cada média: médias por lotes (20 lotes por cadeia, primeiros 10 % descartados), que
incorporam a autocorrelação. Também compara deitadas (exato = soma das marginais) e cruzamentos
(referência: demo_6x*.json do 15, amostras exatas i.i.d.).
"""
import json
import math
import sys

import numpy as np

from comum import tabela_arestas, le_mascaras, desempacota, arestas_observadas, observaveis

REF_X = {20: (173.72, 0.19), 40: (339.94825, 0.062456)}   # demo_6x20.json e demo_6x40_semente4040.json


def lotes(x, nl=20):
    k = len(x) // nl
    return x[: k * nl].reshape(nl, k, *x.shape[1:]).mean(1)


def main():
    R, L = int(sys.argv[1]), int(sys.argv[2])
    fm, saida, arqs = sys.argv[3], sys.argv[4], sys.argv[5:]
    ar = tabela_arestas(R, L)
    E = len(ar)
    eid = {frozenset(((r1, c1), (r2, c2))): i for i, (r1, c1, r2, c2) in enumerate(ar)}
    ex = np.full(E, np.nan)
    for ln in open(fm):
        c = ln.split()
        r1, c1, r2, c2 = map(int, c[1:5])
        ex[eid[frozenset(((r1, c1), (r2, c2)))]] = float(c[5])
    assert not np.isnan(ex).any()
    aobs = arestas_observadas(R, L, ar)
    LM, LO = [], []
    for f in arqs:
        m = np.load(f) if f.endswith(".npy") else le_mascaras(f, E)
        b = desempacota(m, E)[len(m) // 10:].astype(float)
        LM.append(lotes(b))
        LO.append(lotes(observaveis(b.astype(np.uint8), ar, aobs)[:, :2].astype(float)))
    LM = np.concatenate(LM)
    LO = np.concatenate(LO)
    nl = len(LM)
    med = LM.mean(0)
    ep = LM.std(0, ddof=1) / math.sqrt(nl)
    ok = ep > 0
    z = (med[ok] - ex[ok]) / ep[ok]
    deit_ex = float(ex[np.abs(ar[:, 1] - ar[:, 3]) == 2].sum())
    om, oe = LO.mean(0), LO.std(0, ddof=1) / math.sqrt(nl)
    res = {"R": R, "L": L, "arquivos": arqs, "lotes": nl,
           "marginais": {"arestas": int(ok.sum()), "max_abs_z": float(np.abs(z).max()),
                         "frac_abs_z_maior_2": float((np.abs(z) > 2).mean()),
                         "frac_abs_z_maior_3": float((np.abs(z) > 3).mean()),
                         "chi2_sobre_gl": float((z ** 2).mean())},
           "deitadas": {"media": float(om[0]), "erro": float(oe[0]), "exato": deit_ex, "z": float((om[0] - deit_ex) / oe[0])}}
    if L in REF_X:
        mx, sx = REF_X[L]
        res["cruzamentos"] = {"media": float(om[1]), "erro": float(oe[1]), "ref_amostrador": mx, "erro_ref": sx,
                              "z": float((om[1] - mx) / math.hypot(oe[1], sx))}
    print(json.dumps(res, indent=1, ensure_ascii=False))
    json.dump(res, open(saida, "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()
