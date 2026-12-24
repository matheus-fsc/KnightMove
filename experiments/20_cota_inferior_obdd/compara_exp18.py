"""Exp. 20: consistencia com o exp. 18 (so leitura de experiments/18_dag_reduzido/saidas).

Para o tabuleiro INTEIRO (sem portas), o numero de vetores de graus-esquerda distintos no corte
'maior coluna <= c' e uma cota inferior para a largura do QOBDD reduzido (red) na camada
(j = c+1, t = 0) do exp. 18 (Lemas 0 e 3).  Conferimos isso com enumeracao completa (hc enum) e
registramos tambem as familias com portas usadas no Teorema 1."""
import sys, os, subprocess, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from blocos import *
AQUI = os.path.dirname(os.path.abspath(__file__))
SAI = os.path.join(AQUI, "..", "18_dag_reduzido", "saidas")

def red(R, L, j):
    for lin in open(os.path.join(SAI, f"saida_{R}x{L}.txt")):
        x = lin.split()
        if x and x[0] == "CAM" and int(x[3]) == j and int(x[4]) == 0:
            return {"alc": int(x[6]), "poda": int(x[7]), "red": int(x[8]), "zdd": int(x[9])}

res = []
for a, b, c in [(6, 6, 3), (5, 8, 4), (5, 10, 5), (5, 10, 4), (6, 6, 2), (5, 8, 3)]:
    out = subprocess.run([HC, "enum", str(c), "100"], input=entrada(a, b), capture_output=True, text=True).stdout
    m = re.search(r"total (\d+) completo (\d) chaves (\d+)", out)
    r = red(a, b, c + 1)
    d = {"tabuleiro": f"{a}x{b}", "corte_c": c, "tours": int(m.group(1)), "completo": m.group(3) and m.group(2) == "1",
         "vetores_graus_esq_distintos": int(m.group(3)), "exp18_camada_j": c + 1, **r,
         "cota_respeitada": int(m.group(3)) <= r["red"]}
    print(d, flush=True); res.append(d)
json.dump(res, open(os.path.join(AQUI, "compara_exp18.json"), "w"), indent=1)
