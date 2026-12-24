"""Estados maximos por bloco de passos (um bloco = M/L passos ~ uma coluna) para tmE x periodica otima.
Mostra como a razao entre as ordens evolui com a profundidade na faixa (proxy -> regime estacionario).
uso: python por_coluna.py h L fim  -> grava por_coluna.json
"""
import json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ordens as O
import faixa as F

AQUI = os.path.dirname(os.path.abspath(__file__))


def perfil_estados(E, N, stop, maxst=12_000_000, timeout=80):
    inp = f"{N} {len(E)}\n" + "\n".join(f"{x} {y}" for x, y in E) + "\n"
    p = subprocess.run([F.BIN], input=inp, capture_output=True, text=True, timeout=timeout,
                       env=dict(os.environ, MAXST=str(maxst), STOP=str(stop)))
    return [int(l.split()[2]) for l in p.stdout.strip().split('\n') if not l.startswith('TOTAL')]


def main():
    h, L, fim = int(sys.argv[1]), int(sys.argv[2]), float(sys.argv[3])
    ords = {'tmE': O.ordem_tmE(h, L), 'periodica': O.ordem_melhor(h, L)}
    M = len(ords['tmE']); stop = int(fim * M); bloco = M / L
    out = {}
    for k, E in ords.items():
        est = perfil_estados(E, h * L, stop)
        out[k] = [max(est[int(i * bloco):int((i + 1) * bloco)]) for i in range(L) if int((i + 1) * bloco) <= len(est)]
    n = min(len(v) for v in out.values())
    out['razao'] = [round(out['periodica'][i] / out['tmE'][i], 3) for i in range(n)]
    print(h, L, out, flush=True)
    arq = os.path.join(AQUI, 'por_coluna.json')
    D = json.load(open(arq)) if os.path.exists(arq) else {}
    D[f"{h}x{L}"] = out
    json.dump(D, open(arq, 'w'), indent=1)


if __name__ == '__main__':
    main()
