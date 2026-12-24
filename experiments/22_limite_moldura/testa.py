import sys
from moldura import valida_tiling, fusoes, arvore, unicidade
from construcao import constroi
h, L = int(sys.argv[1]), int(sys.argv[2])
nmin, nmax = int(sys.argv[3]), int(sys.argv[4])
falhas = 0
for n in range(nmin, nmax + 1, 2):
    try:
        R, bl = constroi(n, h, L)
    except AssertionError as e:
        print(n, 'assert', e); falhas += 1; continue
    ok, g = valida_tiling(n, R)
    if not ok:
        print(n, 'tiling', g); falhas += 1; continue
    F = fusoes(R)
    ordem, con, dist, iso = arvore(len(R), F)
    u = unicidade(F)
    frac = len(bl) * h * L / n**2
    if not (con and dist and u <= 1):
        falhas += 1
        print(n, 'conexo', con, 'distintas', dist, 'unic', u, 'isoladas', [R[i] for i in iso][:6])
print(f'h={h} L={L} n={nmin}..{nmax}: falhas={falhas}')
