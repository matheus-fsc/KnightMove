"""Confirma pela contagem real de estados os melhores candidatos periodicos (periodica_h{h}.json).
uso: python verifica.py h L ini fim n_cand   -> grava verifica_h{h}.json
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ordens as O
import periodica as P
import faixa as F

AQUI = os.path.dirname(os.path.abspath(__file__))


def main():
    h, L = int(sys.argv[1]), int(sys.argv[2])
    ini, fim, ncand = float(sys.argv[3]), float(sys.argv[4]), int(sys.argv[5])
    top = json.load(open(os.path.join(AQUI, f'periodica_h{h}.json')))['top'][:ncand]
    arq = os.path.join(AQUI, f'verifica_h{h}.json')
    out = json.load(open(arq)) if os.path.exists(arq) else {}
    chave = f"{h}x{L}[{ini},{fim}]"
    out.setdefault(chave, {})
    cands = {'tmE (coluna, por casa antiga)': O.ordem_tmE(h, L),
             'coluna, para a frente': O.por_vertice_frente(h, L, O.v_colunas(h, L))}
    for c in top:
        o = P.ordem_v(h, L, c['s'], c['p'])
        E = O.por_vertice(h, L, o) if c['regra'] == 'tras' else O.por_vertice_frente(h, L, o)
        cands[f"s={tuple(c['s'])} p={tuple(c['p'])} {c['regra']}"] = E
    for nome, E in cands.items():
        if nome in out[chave]:
            continue
        r = F.roda(E, h * L, ini, fim)
        r.pop('perfil_janela', None)
        out[chave][nome] = r
        print(nome, r.get('largura_max_janela'), r.get('estados_max_janela'), r.get('estados_soma_janela'),
              r['status'], r.get('segundos'), flush=True)
        json.dump(out, open(arq, 'w'), indent=1, ensure_ascii=False)


if __name__ == '__main__':
    main()
