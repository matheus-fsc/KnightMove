"""A largura de fronteira de vertices (barata) preve o numero de estados (caro)?
Usa todas as ordens periodicas cuja contagem real foi feita em busca_real_h{h}.json e mede a correlacao
de Spearman entre (largura max, soma 3^largura) na janela e (estados max, soma de estados) na janela.
Grava analise.json.
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ordens as O
import periodica as P

AQUI = os.path.dirname(os.path.abspath(__file__))


def rank(x):
    o = sorted(range(len(x)), key=lambda i: x[i]); r = [0.0] * len(x)
    i = 0
    while i < len(o):   # postos medios para empates
        j = i
        while j + 1 < len(o) and x[o[j + 1]] == x[o[i]]:
            j += 1
        for k in range(i, j + 1):
            r[o[k]] = (i + j) / 2
        i = j + 1
    return r


def spearman(a, b):
    ra, rb = rank(a), rank(b)
    n = len(a); ma, mb = sum(ra) / n, sum(rb) / n
    cov = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    va = sum((x - ma) ** 2 for x in ra) ** .5; vb = sum((y - mb) ** 2 for y in rb) ** .5
    return cov / (va * vb) if va and vb else float('nan')


out = {}
for h in (6, 7, 8):
    arq = os.path.join(AQUI, f'busca_real_h{h}.json')
    if not os.path.exists(arq):
        continue
    st = json.load(open(arq))
    L, ini, fim = st['L'], st['ini'], st['fim']
    av = P.Avaliador(h, L)
    W, S3, EM, ES = [], [], [], []
    for k, c in st['cache'].items():
        if c[0] >= 1e17:
            continue
        s, p, regra = k.split('|')
        s, p = eval(s), eval(p)
        w, _ = av.perfil(P.ordem_v(h, L, s, p), regra)
        j = w[int(ini * av.M):int(fim * av.M)]
        W.append(int(j.max())); S3.append(float((3.0 ** j).sum())); EM.append(c[0]); ES.append(c[1])
    r = {'n_ordens': len(W), 'janela': f"{h}x{L}[{ini},{fim}]",
         'spearman_largmax_estmax': spearman(W, EM), 'spearman_soma3w_estmax': spearman(S3, EM),
         'spearman_soma3w_estsoma': spearman(S3, ES),
         'estados_max_min_max': [min(EM), max(EM)], 'larguras_vistas': sorted(set(W))}
    # dentro da mesma largura maxima, quanto variam os estados?
    r['variacao_por_largura'] = {str(x): [min(e for w_, e in zip(W, EM) if w_ == x), max(e for w_, e in zip(W, EM) if w_ == x)]
                                 for x in sorted(set(W))}
    out[h] = r
    print(h, r)
json.dump(out, open(os.path.join(AQUI, 'analise.json'), 'w'), indent=1)
