"""valida_6x6.py — a cadeia de reencaixe (reencaixe_busca.c) no 6×6 contra a uniforme exata sobre os 9862 tours.

Uso: python valida_6x6.py saida.json arq1.bin [arq2.bin ...]
  (registros já espaçados; cada registro deve ser um dos 9862 tours)
Testes: χ² por tour (9861 gl), TV empírica × TV de S amostras i.i.d. uniformes (simulada, 20 réplicas),
marginais por aresta (z) e média de cruzamentos X contra o exato.
Os registros de uma cadeia são correlacionados (espaçamento finito); o χ² e a TV são válidos
quando o espaçamento é ≫ t_rel (ver analise_exata_6x6.json).
"""
# --- bootstrap: torna core/ importavel a partir de qualquer subpasta ---
import sys as _sys, pathlib as _pathlib
for _anc in _pathlib.Path(__file__).resolve().parents:
    if (_anc / "core").is_dir() and (_anc / "pyproject.toml").exists():
        _sys.path.insert(0, str(_anc / "core"))
        break
# --- fim do bootstrap ---
_sys.path.insert(0, str(_pathlib.Path(__file__).resolve().parent))

import json
import math
import sys

import numpy as np
from scipy import stats

import knight_tours as kt
from comum import tabela_arestas, le_mascaras, desempacota, arestas_observadas, observaveis


def main():
    saida = sys.argv[1]
    arqs = sys.argv[2:]
    R = L = 6
    ar = tabela_arestas(R, L)
    E = len(ar)
    eid = {frozenset((r1 * L + c1, r2 * L + c2)): i for i, (r1, c1, r2, c2) in enumerate(ar)}
    tours = kt.knight_tours(6, 10**6, seed=0)
    T = len(tours)
    assert T == 9862
    bitsT = np.zeros((T, E), dtype=np.uint8)
    for k, t in enumerate(tours):
        for a, b in zip(t, np.roll(t, -1)):
            bitsT[k, eid[frozenset((int(a), int(b)))]] = 1
    chaveT = {bitsT[k].tobytes(): k for k in range(T)}
    B = np.concatenate([desempacota(le_mascaras(f, E), E) for f in arqs])
    S = len(B)
    ids = np.array([chaveT.get(B[s].tobytes(), -1) for s in range(S)])
    fora = int((ids < 0).sum())
    cnt = np.bincount(ids[ids >= 0], minlength=T)
    esp = S / T
    chi2 = float(((cnt - esp) ** 2 / esp).sum())
    p = float(stats.chi2.sf(chi2, T - 1))
    tv = 0.5 * float(np.abs(cnt / S - 1 / T).sum())
    rng = np.random.default_rng(1)
    tv_iid = [0.5 * float(np.abs(np.bincount(rng.integers(0, T, S), minlength=T) / S - 1 / T).sum()) for _ in range(20)]
    marg_ex = bitsT.mean(0)
    marg = B.mean(0)
    sd = np.sqrt(marg_ex * (1 - marg_ex) / S)
    ok = sd > 0
    z = (marg[ok] - marg_ex[ok]) / sd[ok]
    aobs = arestas_observadas(R, L, ar)
    Xe = observaveis(bitsT, ar, aobs)[:, 1]
    X = observaveis(B, ar, aobs)[:, 1]
    res = {"arquivos": arqs, "amostras": S, "fora_dos_9862": fora, "tours_distintos": int((cnt > 0).sum()),
           "chi2_por_tour": chi2, "gl": T - 1, "p": p,
           "TV": tv, "TV_iid_media": float(np.mean(tv_iid)), "TV_iid_dp": float(np.std(tv_iid)),
           "marginais_max_abs_z": float(np.abs(z).max()), "marginais_frac_abs_z_maior_2": float((np.abs(z) > 2).mean()),
           "X_media": float(X.mean()), "X_exato": float(Xe.mean()),
           "X_z_ingenuo": float((X.mean() - Xe.mean()) / (Xe.std() / math.sqrt(S)))}
    print(json.dumps(res, indent=1, ensure_ascii=False))
    json.dump(res, open(saida, "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()
