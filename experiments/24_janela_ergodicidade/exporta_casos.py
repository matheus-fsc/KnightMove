"""Exporta para JSON os pares do B2 que NAO ligaram com colar t (material para achar o movimento que falta).

Uso: python exporta_casos.py dir_binarios dir_trabalho t saida.json
Para cada (n, janela, posicao) com arquivo de pares, roda colar.c com o t dado e guarda os que nao ligaram:
exterior (passeio original e janela), estado 1, estado 2 (arestas internas a W, em coordenadas) e S1 xor S2.
"""
import glob, json, os, re, subprocess, sys

BIN, DIR, t, SAIDA = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
out = []
for pares in sorted(glob.glob(os.path.join(DIR, "pares_*.txt"))):
    n, k, l, pos = re.findall(r"pares_(\d+)_(\d+)x(\d+)_(\w+)\.txt", pares)[0]
    n, k, l = int(n), int(k), int(l)
    r0, c0 = {"canto": (0, 0), "borda": (0, (n - l) // 2), "centro": ((n - k) // 2, (n - l) // 2)}[pos]
    tours = os.path.join(DIR, f"b1_{n}.txt")
    o = subprocess.run([f"{BIN}/colar", str(n), str(n), str(r0), str(c0), str(k), str(l), tours, pares, str(t), "200000"],
                       capture_output=True, text=True, check=True).stdout
    ruins = {(int(x.split()[0]), int(x.split()[1])): x.split()[3] for x in o.strip().split("\n") if x.strip() and x.split()[3] != "LIGADO"}
    if not ruins:
        continue
    # arestas do grafo na numeracao do cavalo.h (v = r*n + c; arestas em ordem de v crescente, w > v)
    D = [(1, 2), (2, 1), (2, -1), (1, -2), (-1, -2), (-2, -1), (-2, 1), (-1, 2)]
    E = []
    for v in range(n * n):
        r, c = divmod(v, n)
        for dr, dc in D:
            r2, c2 = r + dr, c + dc
            if 0 <= r2 < n and 0 <= c2 < n and r2 * n + c2 > v:
                E.append(((r, c), (r2, c2)))
    seqs = open(tours).read().strip().split("\n")
    for x in open(pares):
        y = list(map(int, x.split()))
        caso, comp = y[0], y[1]
        if (caso, comp) not in ruins:
            continue
        n1 = y[4]; s1 = y[5:5 + n1]; n2 = y[5 + n1]; s2 = y[6 + n1:6 + n1 + n2]
        out.append(dict(n=n, janela=[k, l], canto_janela=[r0, c0], posicao=pos, t=t, resultado=ruins[(caso, comp)],
                        passeio=list(map(int, seqs[caso].split())),
                        estado1=[E[e] for e in s1], estado2=[E[e] for e in s2],
                        diferenca=[E[e] for e in sorted(set(s1) ^ set(s2))], mesmo_pareamento=bool(y[-1])))
json.dump(out, open(SAIDA, "w"))
print(len(out), "casos", file=sys.stderr)
