"""Subida de encosta na familia periodica (s, p, regra) usando a CONTAGEM REAL de estados como custo.
Custo: (estados max na janela, soma na janela) numa faixa curta h x L (proxy do regime estacionario).
Retomavel: cada chamada roda ~orcamento segundos e grava o estado em busca_real_h{h}.json.
uso: python busca_real.py h L ini fim orcamento_s [s0 p0 regra0]
"""
import json, os, sys, time, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ordens as O
import periodica as P
import faixa as F

AQUI = os.path.dirname(os.path.abspath(__file__))


def avalia(h, L, ini, fim, s, p, regra, cache):
    k = f"{tuple(s)}|{tuple(p)}|{regra}"
    if k in cache:
        return cache[k]
    o = P.ordem_v(h, L, s, p)
    E = O.por_vertice(h, L, o) if regra == 'tras' else O.por_vertice_frente(h, L, o)
    r = F.roda(E, h * L, ini, fim, timeout=40, maxst=8_000_000)
    c = [r['estados_max_janela'], r['estados_soma_janela'], r['largura_max_janela']] if r['status'] == 'ok' else [1e18, 1e18, r['largura_max_janela']]
    cache[k] = c
    return c


def vizinhos(h, s, p, regra):
    for i in range(h):
        for j in range(i + 1, h):
            q = list(p); q[i], q[j] = q[j], q[i]
            yield list(s), q, regra
    for i in range(h):
        for d in (-1, 1):
            t = list(s); t[i] += d
            if min(t) < 0 or max(t) - min(t) > 2:
                continue
            m = min(t); t = [x - m for x in t]
            yield t, list(p), regra
    yield list(s), list(p), 'frente' if regra == 'tras' else 'tras'


def main():
    h, L = int(sys.argv[1]), int(sys.argv[2])
    ini, fim, orc = float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5])
    arq = os.path.join(AQUI, f'busca_real_h{h}.json')
    st = json.load(open(arq)) if os.path.exists(arq) else None
    if st is None or len(sys.argv) > 6:
        s0 = json.loads(sys.argv[6]); p0 = json.loads(sys.argv[7]); r0 = sys.argv[8]
        st = st or {'cache': {}, 'historico': []}
        st.update(cur={'s': s0, 'p': p0, 'regra': r0}, h=h, L=L, ini=ini, fim=fim, viz_feitos=0)
        if 'otimo_local' in st:
            st.setdefault('otimos_anteriores', []).append(st.pop('otimo_local'))
    cache = st['cache']
    t0 = time.time()
    cur = st['cur']
    cc = avalia(h, L, ini, fim, cur['s'], cur['p'], cur['regra'], cache)
    while time.time() - t0 < orc:
        viz = list(vizinhos(h, cur['s'], cur['p'], cur['regra']))
        melhorou = False
        for i in range(st['viz_feitos'], len(viz)):
            s, p, regra = viz[i]
            c = avalia(h, L, ini, fim, s, p, regra, cache)
            st['viz_feitos'] = i + 1
            if c[:2] < cc[:2]:
                cur = {'s': s, 'p': p, 'regra': regra}; cc = c
                st['historico'].append({'cur': cur, 'custo': c})
                print('melhora', cur, c, flush=True)
                st['viz_feitos'] = 0; melhorou = True
                break
            if time.time() - t0 > orc:
                break
        st['cur'] = cur
        json.dump(st, open(arq, 'w'), indent=0)
        if not melhorou and st['viz_feitos'] >= len(viz):
            print('otimo local', cur, cc, flush=True)
            st['otimo_local'] = {'cur': cur, 'custo': cc}
            json.dump(st, open(arq, 'w'), indent=0)
            return
    print('pausa', cur, cc, 'vizinhos feitos', st['viz_feitos'], flush=True)


if __name__ == '__main__':
    main()
