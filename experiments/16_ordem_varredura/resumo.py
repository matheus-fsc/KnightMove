"""Tabela resumida de faixas.json (e resultados.json): estados max/soma na janela, relativo ao tmE."""
import json, os, math
AQUI = os.path.dirname(os.path.abspath(__file__))
REF = 'tmE (coluna, por casa antiga)'


def tabela(arq, kmax, ksoma, kw):
    D = json.load(open(os.path.join(AQUI, arq)))
    for chave, ords in D.items():
        print(f"\n## {chave}")
        ref = ords.get(REF, {})
        print(f"| ordem | largura max | estados max | soma | max/tmE | soma/tmE | status |")
        print("|---|---|---|---|---|---|---|")
        for nome, r in sorted(ords.items(), key=lambda kv: kv[1].get(kmax, 1e30)):
            em, es = r.get(kmax), r.get(ksoma)
            rm = f"{em / ref[kmax]:.2f}" if em and ref.get(kmax) else '-'
            rs = f"{es / ref[ksoma]:.2f}" if es and ref.get(ksoma) else '-'
            print(f"| {nome} | {r.get(kw)} | {em if em else r.get('estados_max_ate_parar', '-')} | {es if es else '-'} | {rm} | {rs} | {r['status']} |")


def correlacao(arq, kmax, kw2):
    """Spearman entre soma_3w (barata) e estados (real), por tabuleiro e no conjunto."""
    D = json.load(open(os.path.join(AQUI, arq)))
    def rank(x):
        o = sorted(range(len(x)), key=lambda i: x[i]); r = [0] * len(x)
        for k, i in enumerate(o): r[i] = k
        return r
    def sp(a, b):
        ra, rb = rank(a), rank(b); n = len(a)
        if n < 3: return float('nan')
        return 1 - 6 * sum((x - y) ** 2 for x, y in zip(ra, rb)) / (n * (n * n - 1))
    for chave, ords in D.items():
        xs = [(r[kw2], r[kmax]) for r in ords.values() if r.get('status') == 'ok' and r.get(kmax)]
        lw = [(r['largura_max_janela' if 'largura_max_janela' in r else 'largura_max'], r[kmax]) for r in ords.values() if r.get('status') == 'ok' and r.get(kmax)]
        print(f"{chave}: n={len(xs)}  Spearman(soma 3^w, estados max) = {sp(*zip(*xs)):.2f}  "
              f"Spearman(largura max, estados max) = {sp(*zip(*lw)):.2f}")


if __name__ == '__main__':
    import sys
    if os.path.exists(os.path.join(AQUI, 'resultados.json')):
        tabela('resultados.json', 'estados_max', 'estados_soma', 'largura_max')
        correlacao('resultados.json', 'estados_max', 'soma_3w')
    tabela('faixas.json', 'estados_max_janela', 'estados_soma_janela', 'largura_max_janela')
    correlacao('faixas.json', 'estados_max_janela', 'soma_3w_janela')
