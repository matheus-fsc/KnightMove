"""Regime estacionario em faixas h x L longas: roda cada ordem ate a fracao `fim` dos passos e mede o
maximo e a soma (por coluna) dos estados na janela [ini, fim] dos passos.
uso: python faixa.py h L ini fim [ordem1|ordem2...]   -> acrescenta em faixas.json
As ordens extras 'sift' e 'sift+SA' sao achadas por busca local na largura de fronteira de vertices.
"""
import json, os, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ordens as O

BIN = os.environ.get('FRONTEIRA_BIN', '/tmp/claude-1000/s/148765434146/scratchpad/bin/fronteira')
AQUI = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(AQUI, 'faixas.json')


def todas(h, L):
    D = O.ordens_base(h, L)
    col = O.v_colunas(h, L)
    s, _ = O.sifting(h, L, col, passes=3)
    D['sift (de coluna)'] = O.por_vertice(h, L, s)
    b, _ = O.busca_local(h, L, s, iters=4000, semente=1)
    D['sift+SA'] = O.por_vertice(h, L, b)
    return D, {'sift (de coluna)': s, 'sift+SA': b}


def roda(E, N, ini, fim, timeout=75, maxst=20_000_000):
    M = len(E)
    w = O.perfil(E, N)
    a, b = int(ini * M), int(fim * M)
    r = {'largura_max': max(w), 'largura_max_janela': max(w[a:b]),
         'soma_2w_janela': sum(2.0 ** x for x in w[a:b]), 'soma_3w_janela': sum(3.0 ** x for x in w[a:b]),
         'passos_janela': b - a}
    if max(w[:b]) > 32:
        r['status'] = 'fronteira>32'
        return r
    inp = f"{N} {M}\n" + "\n".join(f"{x} {y}" for x, y in E) + "\n"
    t0 = time.time()
    try:
        p = subprocess.run([BIN], input=inp, capture_output=True, text=True, timeout=timeout,
                           env=dict(os.environ, MAXST=str(maxst), STOP=str(b)))
    except subprocess.TimeoutExpired:
        r['status'] = 'timeout'
        return r
    ls = p.stdout.strip().split('\n')
    est = [int(l.split()[2]) for l in ls if not l.startswith('TOTAL')]
    tot = [l for l in ls if l.startswith('TOTAL')][0]
    r['segundos'] = round(time.time() - t0, 2)
    if 'excede' in tot:
        r['status'] = 'excede_MAXST'
        r['estados_max_ate_parar'] = max(est)
        return r
    jan = est[a:b]
    r.update(status='ok', estados_max_janela=max(jan), estados_soma_janela=sum(jan),
             perfil_janela=jan)
    return r


def main():
    h, L = int(sys.argv[1]), int(sys.argv[2])
    ini, fim = float(sys.argv[3]), float(sys.argv[4])
    filtro = sys.argv[5].split('|') if len(sys.argv) > 5 else None
    dados = json.load(open(RES)) if os.path.exists(RES) else {}
    chave = f"{h}x{L}[{ini},{fim}]"
    dados.setdefault(chave, {})
    D, vords = todas(h, L)
    for nome, E in D.items():
        if filtro and nome not in filtro:
            continue
        r = roda(E, h * L, ini, fim)
        if nome in vords:
            r['ordem_vertices'] = vords[nome]
        dados[chave][nome] = r
        print(chave, nome, {k: v for k, v in r.items() if k not in ('perfil_janela', 'ordem_vertices')}, flush=True)
        json.dump(dados, open(RES, 'w'), indent=1, ensure_ascii=False)


if __name__ == '__main__':
    main()
