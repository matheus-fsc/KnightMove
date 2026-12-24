"""Validacao: a contagem nao pode depender da ordem.
Roda todas as ordens viaveis (fronteira <= 32, < 60 s, < 20M estados) em tabuleiros com contagem conhecida
(6x6 = 9862, 6x7 = 7x6 = 1.067.638, 6x8 = 8x6 = 55.488.142; OEIS A175881) e consistencia entre ordens em 5x6.
uso: python valida.py h L [h L ...] -> acrescenta em validacao.json
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ordens as O
import compara as C

AQUI = os.path.dirname(os.path.abspath(__file__))
CONHECIDO = {(6, 6): 9862, (6, 7): 1067638, (7, 6): 1067638, (6, 8): 55488142, (8, 6): 55488142}


def main():
    args = list(map(int, sys.argv[1:]))
    arq = os.path.join(AQUI, 'validacao.json')
    D = json.load(open(arq)) if os.path.exists(arq) else {}
    for h, L in zip(args[::2], args[1::2]):
        chave = f"{h}x{L}"
        D.setdefault(chave, {'esperado': CONHECIDO.get((h, L)), 'ordens': {}})
        for nome, E in O.ordens_base(h, L).items():
            if nome in D[chave]['ordens']:
                continue
            w = max(O.perfil(E, h * L))
            if w > 22:   # ordens largas demais para caber em 1 minuto nesses tabuleiros
                D[chave]['ordens'][nome] = {'status': f'pulada (largura {w})'}
                continue
            r = C.roda(E, h * L, timeout=60, maxst=20_000_000)
            D[chave]['ordens'][nome] = {k: r.get(k) for k in ('status', 'contagem_mod2_64', 'estados_max', 'largura_max', 'segundos')}
            print(chave, nome, D[chave]['ordens'][nome], flush=True)
            json.dump(D, open(arq, 'w'), indent=1, ensure_ascii=False)
        cs = {v.get('contagem_mod2_64') for v in D[chave]['ordens'].values() if v.get('status') == 'ok'}
        D[chave]['contagens_distintas'] = sorted(cs)
        D[chave]['confere'] = (len(cs) == 1) and (D[chave]['esperado'] is None or cs == {D[chave]['esperado']})
        print(chave, 'contagens:', cs, 'confere:', D[chave]['confere'], flush=True)
        json.dump(D, open(arq, 'w'), indent=1, ensure_ascii=False)


if __name__ == '__main__':
    main()
