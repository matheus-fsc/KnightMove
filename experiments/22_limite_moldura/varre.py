"""Varredura da conexidade do grafo de fusoes: para cada (h, L) e cada n par no
intervalo, constroi, valida o ladrilhamento (pecas com passeio garantido),
checa conexidade, portas distintas e unicidade. Saida: varredura.json"""
import sys, json, time
from moldura import valida_tiling, fusoes, arvore, unicidade
from construcao import constroi

def checa(n, h, L):
    try:
        R, bl = constroi(n, h, L)
    except AssertionError:
        return 'indef', 0
    ok, g = valida_tiling(n, R)
    if not ok:
        return 'tiling', 0
    F = fusoes(R)
    ordem, con, dist, iso = arvore(len(R), F)
    if not (con and dist and unicidade(F) <= 1):
        return 'desconexo', 0
    return 'ok', len(bl) * h * L / n**2

if __name__ == '__main__':
    nmax = int(sys.argv[1])
    pares = [(h, L) for h in range(6, 21) for L in range(6, 25, 2)] + [(6, 30), (6, 60), (6, 100), (7, 30), (7, 60), (8, 40), (30, 30), (40, 40)]
    out = {}
    t0 = time.time()
    for (h, L) in pares:
        res = {}
        for n in range(42, nmax + 1, 2):
            r, fr = checa(n, h, L)
            res[n] = (r, round(fr, 4))
        indef = [n for n, v in res.items() if v[0] == 'indef']
        ruins = [n for n, v in res.items() if v[0] not in ('ok', 'indef')]
        n0 = max(indef) + 2 if indef else 42
        out[f'{h}x{L}'] = {'n_min_definido': n0, 'falhas_apos_n0': [n for n in ruins if n >= n0], 'ruins': ruins,
                          'fracao_blocos_em_nmax': res[nmax][1]}
        print(h, L, 'n0', n0, 'falhas', ruins, f'{time.time()-t0:.0f}s', flush=True)
    json.dump({'nmax': nmax, 'resultado': out}, open('varredura.json', 'w'), indent=1)
