"""B3: leva passeios gerados SEM flips ate um alvo fixo, so com flips validos (recozimento.c).

Uso: python roda_b3.py dir_binarios dir_trabalho saida.json
dir_trabalho: dnc_<n>.txt, wd_<n>.txt, col_<n>.txt (quando existe), T0w_<n>.txt (8, 10), alvoL<n>.txt (12, 14).
  8x8, 10x10: alvo = T0 (primeiro passeio de T0w_<n>.txt, Warnsdorff com semente separada).
  12x12, 14x14: alvo = F = T_L - q + {ax, by} (alvo_L.py): chegar = ter a forma g(t), teste de R(n).
Controle negativo: 5x6 (8 passeios, alvo = um deles); os 4 da outra componente tem de falhar.
"""
import json, os, statistics, subprocess, sys, time

BIN, DIR, SAIDA = sys.argv[1], sys.argv[2], sys.argv[3]
SCHED = ["6:20000", "3:200000", "10:100000", "2:500000"]


def alvo_de_seq(arq, i, saida):
    s = list(map(int, open(arq).readlines()[i].split()))
    with open(saida, "w") as f:
        f.write(f"{len(s)}\n")
        for k in range(len(s)):
            f.write(f"{s[k]} {s[(k + 1) % len(s)]}\n")


def roda(n, tours, alvo, sem):
    t0 = time.time()
    o = subprocess.run([f"{BIN}/rec", str(n), str(n), tours, alvo, str(sem), "1000000000"] + SCHED,
                       capture_output=True, text=True, check=True).stdout
    linhas = [list(map(float, x.split())) for x in o.strip().split("\n")]
    return linhas, time.time() - t0


res = {"agenda_lambda_passos": SCHED, "tabuleiros": {}}
# controle negativo 5x6
alvo_de_seq(os.path.join(DIR, "w_5x6.txt"), 0, os.path.join(DIR, "alvo_5x6.txt"))
o = subprocess.run([f"{BIN}/rec", "5", "6", os.path.join(DIR, "w_5x6.txt"), os.path.join(DIR, "alvo_5x6.txt"), "1", "8"] + SCHED,
                   capture_output=True, text=True, check=True).stdout
ok = [int(x.split()[1]) for x in o.strip().split("\n")]
res["controle_5x6"] = {"sucessos": sum(ok), "falhas": len(ok) - sum(ok), "por_passeio": ok}
print("controle 5x6:", ok, flush=True)

for n in (8, 10, 12, 14):
    if n in (8, 10):
        alvo = os.path.join(DIR, f"alvoT0_{n}.txt"); alvo_de_seq(os.path.join(DIR, f"T0w_{n}.txt"), 0, alvo)
        tipo = "T0 (Warnsdorff, semente 999999)"
    else:
        alvo = os.path.join(DIR, f"alvoL{n}.txt"); tipo = "F = T_L - q + {ax, by} (forma g(t))"
    B = {"alvo": tipo, "origens": {}}
    for orig in ("dnc", "wd", "col"):
        arq = os.path.join(DIR, f"{orig}_{n}.txt")
        if not os.path.exists(arq):
            continue
        linhas, dt = roda(n, arq, alvo, 1)
        suc = [x for x in linhas if x[1] == 1]
        fl = [int(x[3]) for x in suc]
        B["origens"][orig] = dict(passeios=len(linhas), sucessos=len(suc),
                                  por_tentativa={str(k): sum(1 for x in suc if int(x[2]) == k) for k in range(len(SCHED))},
                                  flips_mediana=statistics.median(fl) if fl else None, flips_max=max(fl) if fl else None,
                                  falhas=[int(x[0]) for x in linhas if x[1] == 0], tempo_s=round(dt, 1))
        print(n, orig, B["origens"][orig]["passeios"], B["origens"][orig]["sucessos"], B["origens"][orig]["flips_mediana"],
              B["origens"][orig]["flips_max"], round(dt, 1), flush=True)
        json.dump(res, open(SAIDA, "w"), indent=1)
    if n in (8, 10):   # o segundo alvo T0' (outro Warnsdorff) tambem chega em T0?
        alvo_de_seq(os.path.join(DIR, f"T0w_{n}.txt"), 1, os.path.join(DIR, f"T0b_{n}.txt"))
        o = subprocess.run([f"{BIN}/rec", str(n), str(n), os.path.join(DIR, f"T0w_{n}.txt"), alvo, "7", "2"] + SCHED,
                           capture_output=True, text=True, check=True).stdout
        B["T0_segundo_chega_em_T0"] = o.strip().split("\n")[1]
    res["tabuleiros"][f"{n}x{n}"] = B
    json.dump(res, open(SAIDA, "w"), indent=1)
