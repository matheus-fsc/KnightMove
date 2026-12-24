"""razao_faixas.py: razão EXATA r = N_passeios / N_2fatores em faixas h x L.

N_passeios: contador do sorteador exato (experiments/15_amostrador_exato/
amostrador.c), que imprime log N (e N exato quando cabe em 64 bits).
N_2fatores: dp2f.cpp (este diretório): inteiro exato até ~1e38; acima disso
usa o valor em long double (erro relativo ~1e-18, irrelevante para log r).
Os dois binários precisam estar compilados; caminhos por variável de ambiente
AMOSTRADOR e DP2F.

Uso: razao_faixas.py h L1 L2 [passo] > saida.json
"""
import json
import math
import os
import re
import subprocess
import sys
import tempfile

AM = os.environ.get("AMOSTRADOR", "./amostrador")
DP = os.environ.get("DP2F", "./dp2f")


def log_passeios(h, L):
    with tempfile.TemporaryDirectory() as d:
        out = subprocess.run([AM, str(h), str(L), "1", "1", f"{d}/a", f"{d}/m", f"{d}/e"],
                             capture_output=True, text=True, timeout=3600).stdout
    logn = float(re.search(r"\blog_N=([0-9.eE+-]+)", out).group(1))
    return logn


def dois_fatores(h, L):
    out = subprocess.run([DP, str(h), str(L)], capture_output=True, text=True, timeout=3600).stdout.split()
    # out = R C exato_ou_NA valor_long_double etiqueta
    return out[2], math.log(float(out[3])), out[4] == "exato"


def main():
    h, L1, L2 = map(int, sys.argv[1:4])
    passo = int(sys.argv[4]) if len(sys.argv) > 4 else (1 if h % 2 == 0 else 2)
    linhas = []
    for L in range(L1, L2 + 1, passo):
        if (h * L) % 2:
            continue
        lt = log_passeios(h, L)
        f, lf, exato = dois_fatores(h, L)
        lr = lt - lf
        linhas.append({"h": h, "L": L, "log_passeios": lt, "dois_fatores": f, "log_dois_fatores": lf,
                       "dois_fatores_exato": exato, "r": math.exp(lr), "log_r": lr})
        print(f"{h}x{L}: r = {math.exp(lr):.6g}", file=sys.stderr, flush=True)
    # decaimento por coluna e por casa, entre pontos consecutivos
    for a, b in zip(linhas, linhas[1:]):
        por_col = (b["log_r"] - a["log_r"]) / (b["L"] - a["L"])
        b["log_r_por_coluna"] = por_col
        b["fator_por_casa"] = math.exp(por_col / h)
    json.dump(linhas, sys.stdout, indent=1)


if __name__ == "__main__":
    main()
