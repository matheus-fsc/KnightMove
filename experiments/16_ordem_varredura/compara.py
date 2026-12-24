"""Roda o contador de fronteira em varias ordens e guarda estados por passo, largura e contagem.
uso: python compara.py h L [h L ...]   (resultados acrescentados em resultados.json)
Binario: variavel FRONTEIRA_BIN (padrao: scratchpad). Cada execucao tem timeout de 60 s.
"""
import json, os, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ordens as O

BIN = os.environ.get('FRONTEIRA_BIN', '/tmp/claude-1000/s/148765434146/scratchpad/bin/fronteira')
AQUI = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(AQUI, 'resultados.json')
A175881 = {5: 0, 6: 9862, 7: 1067638, 8: 55488142}   # 6 x n (OEIS A175881)


def roda(E, N, timeout=60, maxst=25_000_000):
    w = O.perfil(E, N)
    if max(w) > 32:
        return {'largura_max': max(w), 'status': 'fronteira>32'}
    inp = f"{N} {len(E)}\n" + "\n".join(f"{a} {b}" for a, b in E) + "\n"
    t0 = time.time()
    try:
        p = subprocess.run([BIN], input=inp, capture_output=True, text=True, timeout=timeout,
                           env=dict(os.environ, MAXST=str(maxst)))
    except subprocess.TimeoutExpired:
        return {'largura_max': max(w), 'status': 'timeout', 'segundos': timeout}
    linhas = p.stdout.strip().split('\n')
    est = [int(l.split()[2]) for l in linhas if not l.startswith('TOTAL')]
    tot = [l for l in linhas if l.startswith('TOTAL')][0].split()
    r = {'largura_max': max(w), 'soma_2w': sum(2.0 ** x for x in w), 'soma_3w': sum(3.0 ** x for x in w),
         'segundos': round(time.time() - t0, 2), 'estados_max': max(est) if est else 0,
         'estados_soma': sum(est), 'n_passos': len(est)}
    if int(tot[1]) < 0:
        r['status'] = ' '.join(tot[4:])
    else:
        r['status'] = 'ok'
        r['contagem_mod2_64'] = int(tot[3])
    return r


def main():
    args = list(map(int, sys.argv[1:]))
    dados = json.load(open(RES)) if os.path.exists(RES) else {}
    for h, L in zip(args[::2], args[1::2]):
        chave = f"{h}x{L}"
        dados.setdefault(chave, {})
        N = h * L
        for nome, E in O.ordens_base(h, L).items():
            r = roda(E, N)
            dados[chave][nome] = r
            print(chave, nome, r, flush=True)
        json.dump(dados, open(RES, 'w'), indent=1, ensure_ascii=False)


if __name__ == '__main__':
    main()
