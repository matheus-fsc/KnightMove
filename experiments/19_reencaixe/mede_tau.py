"""mede_tau.py — τ_int (janela de Sokal) dos observáveis comuns, a partir das máscaras gravadas.

Uso:
  python mede_tau.py R L rotulo segundos_por_passo passos_por_registro arq1 [arq2 ...] [--saida x.json]
    arq: binário do reencaixe_busca (uint64) ou .npy do flips_ret.py; várias cadeias = vários arquivos.
Descarta os primeiros 10 % de cada cadeia. τ em passos = τ em registros × passos_por_registro.
Segundos por amostra efetivamente independente = pior τ (em passos) × segundos por passo.
(Convenção do 10/VALIDOS.md: τ_int, não 2τ_int.)
"""
import json
import math
import sys

import numpy as np

from comum import tabela_arestas, le_mascaras, desempacota, arestas_observadas, observaveis, nomes_obs, tau_int


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    saida = None
    if "--saida" in sys.argv:
        saida = sys.argv[sys.argv.index("--saida") + 1]
        args = [a for a in args if a != saida]
    R, L = int(args[0]), int(args[1])
    rot, sp, ppr = args[2], float(args[3]), float(args[4])
    arqs = args[5:]
    ar = tabela_arestas(R, L)
    E = len(ar)
    aobs = arestas_observadas(R, L, ar)
    nomes = nomes_obs(aobs)
    por_cadeia = []
    medias = []
    for f in arqs:
        m = np.load(f) if f.endswith(".npy") else le_mascaras(f, E)
        b = desempacota(m, E)
        assert (b.sum(1) == R * L).all()
        O = observaveis(b, ar, aobs)[len(b) // 10:]
        por_cadeia.append({nm: tau_int(O[:, j]) * ppr for j, nm in enumerate(nomes)})
        medias.append(O.mean(0))
    res = {"rotulo": rot, "R": R, "L": L, "segundos_por_passo": sp, "passos_por_registro": ppr,
           "registros_por_cadeia": int(len(b)), "cadeias": len(arqs), "tau_passos": {}, "media_obs": {}}
    pior = 0.0
    for j, nm in enumerate(nomes):
        ts = [c[nm] for c in por_cadeia if not math.isnan(c[nm])]
        if not ts:
            continue
        res["tau_passos"][nm] = {"mediana": float(np.median(ts)), "max": float(max(ts))}
        pior = max(pior, max(ts))
        res["media_obs"][nm] = float(np.mean([m[j] for m in medias]))
    res["pior_tau_passos"] = pior
    res["registros_por_pior_tau"] = res["registros_por_cadeia"] * 0.9 * ppr / pior
    res["segundos_por_amostra_independente"] = pior * sp
    print(json.dumps(res, ensure_ascii=False))
    if saida:
        json.dump(res, open(saida, "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()
