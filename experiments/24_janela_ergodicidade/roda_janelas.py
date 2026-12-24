"""B1 + B2: roda janela.c em todas as (n, janela, posicao) e colar.c nos pares desconexos, t = 1, 2, 3.

Uso: python roda_janelas.py dir_binarios dir_trabalho saida.json
  dir_trabalho precisa ter b1_12.txt e b1_16.txt (300 passeios cada: 150 DnC + 150 Warnsdorff).
Grava tambem dificeis.txt (pares que nao ligaram com t = 3) no dir_trabalho.
"""
import json, os, subprocess, sys, time

BIN, DIR, SAIDA = sys.argv[1], sys.argv[2], sys.argv[3]
JANELAS = [(4, 4), (4, 5), (5, 5), (5, 6), (6, 6)]
LIMITE_B2 = 200000
res = {"limite_estados_por_lado_B2": LIMITE_B2, "casos": []}


def posicoes(n, k, l):
    return {"canto": (0, 0), "borda": (0, (n - l) // 2), "centro": ((n - k) // 2, (n - l) // 2)}


for n in (12, 16):
    tours = os.path.join(DIR, f"b1_{n}.txt")
    for (k, l) in JANELAS:
        for nome, (r0, c0) in posicoes(n, k, l).items():
            pares = os.path.join(DIR, f"pares_{n}_{k}x{l}_{nome}.txt")
            if os.path.exists(pares):
                os.remove(pares)
            t0 = time.time()
            out = subprocess.run([f"{BIN}/jan", str(n), str(n), str(r0), str(c0), str(k), str(l), tours, "300", pares],
                                 capture_output=True, text=True, check=True).stdout
            tj = time.time() - t0
            linhas = [x.split() for x in out.strip().split("\n")]
            est = [int(x[1]) for x in linhas if x[1] != "ESTOUROU"]
            estourou = sum(1 for x in linhas if x[1] == "ESTOUROU")
            comp = [int(x[2]) for x in linhas if x[1] != "ESTOUROU"]
            mesmo = sum(int(x[-2]) for x in linhas if x[1] != "ESTOUROU")
            dif = sum(int(x[-1]) for x in linhas if x[1] != "ESTOUROU")
            mais1 = [c for e, c in zip(est, comp) if e > 1]
            caso = dict(n=n, janela=f"{k}x{l}", posicao=nome, canto_janela=[r0, c0], bordas=len(linhas),
                        estourou=estourou, estados_medio=sum(est) / len(est), estados_max=max(est),
                        bordas_com_mais_de_1_estado=len(mais1),
                        conexas_entre_essas=sum(1 for c in mais1 if c == 1),
                        bordas_desconexas=sum(1 for c in comp if c > 1),
                        max_componentes=max(comp),
                        hist_componentes={str(c): comp.count(c) for c in sorted(set(comp))},
                        pares_desconexos_mesmo_pareamento=mesmo, pares_desconexos_pareamento_diferente=dif,
                        tempo_B1_s=round(tj, 1))
            # B2
            b2 = {}
            npares = sum(1 for _ in open(pares)) if os.path.exists(pares) else 0
            caso["pares_B2"] = npares
            if npares:
                for t in (1, 2, 3):
                    dif_arq = os.path.join(DIR, "dificeis.txt") if t == 3 else os.path.join(DIR, f"nao_ligou_t{t}.txt")
                    t0 = time.time()
                    o = subprocess.run([f"{BIN}/colar", str(n), str(n), str(r0), str(c0), str(k), str(l), tours, pares,
                                        str(t), str(LIMITE_B2), dif_arq], capture_output=True, text=True, check=True).stdout
                    rs = [x.split() for x in o.strip().split("\n")]
                    lig = [int(x[6]) for x in rs if x[3] == "LIGADO"]
                    b2[f"t{t}"] = dict(ligado=len(lig), inconclusivo=sum(1 for x in rs if x[3] == "INCONCLUSIVO"),
                                      desconexo=sum(1 for x in rs if x[3] == "DESCONEXO"),
                                      flips_max=max(lig) if lig else None, tempo_s=round(time.time() - t0, 1))
                # Hamming dos pares e pareamento igual?
                hs, mp = [], 0
                for x in open(pares):
                    y = x.split(); hs.append(int(y[3])); mp += int(y[-1])
                caso["hamming_pares"] = {str(h): hs.count(h) for h in sorted(set(hs))}
                caso["pares_B2_mesmo_pareamento"] = mp
            caso["B2"] = b2
            res["casos"].append(caso)
            print(json.dumps(caso), flush=True)
            json.dump(res, open(SAIDA, "w"), indent=1)
