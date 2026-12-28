"""Confere, de forma independente do C, o passeio explicito impresso por `checador passeio`.

uso: python -I confere_passeio.py passeio.txt cert.bin [c1,r1,c2,r2 ...]
     python -I confere_passeio.py passeio.txt nenhum [c1,r1,c2,r2 ...]

1. As arestas formam um ciclo hamiltoniano de saltos de cavalo no tabuleiro R x L.
2. As arestas do prefixo (as duas pontas nas colunas 1..a) deixam as colunas 1..a-2 com grau 2,
   nao fecham ciclo, e o estado de fronteira (colunas a-1, a), escrito no formato do lb.c
   (4 bits por casa, 0 = grau 0, 1 = grau 2, 2+k = ponta do caminho k, rotulos por ordem de
   aparicao), e exatamente o estado anunciado.
3. Esse estado esta no certificado (portanto em S, com peso > 0).
Isso exibe a condicao (c) do lema: um estado de S que se completa em b colunas num passeio fechado.

Extensao (Teorema A, teorema_A.md): com "nenhum" no lugar de cert.bin o passo 3 e pulado; cada
argumento extra "c1,r1,c2,r2" (colunas a partir de 1, linhas a partir de 0, mesmo formato das arestas
do arquivo) e uma aresta que tem de estar no passeio (4.), e o script diz se ela esta no prefixo
(as duas pontas nas colunas 1..a) ou no completamento. Os passos 1 a 3 nao mudaram.
"""
import sys
import numpy as np

linhas = [ln.split() for ln in open(sys.argv[1]) if ln.strip() and not ln.startswith('#')]
cab = linhas[0]
assert cab[0] == 'R'
R, L, a, b = int(cab[1]), int(cab[3]), int(cab[5]), int(cab[7])
chave = (int(cab[9], 16) << 64) | int(cab[10], 16)
arestas = [tuple(map(int, ln)) for ln in linhas[1:]]
assert a + b == L

# 1. ciclo hamiltoniano
viz = {}
vistas = set()
for c1, r1, c2, r2 in arestas:
    u, v = (c1, r1), (c2, r2)
    assert 1 <= c1 <= L and 1 <= c2 <= L and 0 <= r1 < R and 0 <= r2 < R, (u, v)
    assert sorted((abs(c1 - c2), abs(r1 - r2))) == [1, 2], ('nao e salto de cavalo', u, v)
    e = frozenset((u, v))
    assert e not in vistas, ('aresta repetida', u, v)
    vistas.add(e)
    viz.setdefault(u, []).append(v)
    viz.setdefault(v, []).append(u)
assert len(viz) == R * L and all(len(l) == 2 for l in viz.values()), 'grau diferente de 2'
assert len(arestas) == R * L
ini = (1, 0) if (1, 0) in viz else next(iter(viz))
ant, cur, n = None, ini, 0
while True:
    prox = viz[cur][0] if viz[cur][0] != ant else viz[cur][1]
    ant, cur, n = cur, prox, n + 1
    if cur == ini:
        break
assert n == R * L, 'mais de um ciclo'
print(f"ok: ciclo hamiltoniano de saltos de cavalo em {R} x {L} ({n} casas)")

# 2. estado do prefixo
pref = [((c1, r1), (c2, r2)) for c1, r1, c2, r2 in arestas if c1 <= a and c2 <= a]
vp = {}
for u, v in pref:
    vp.setdefault(u, []).append(v)
    vp.setdefault(v, []).append(u)
for c in range(1, a - 1):
    for r in range(R):
        assert len(vp.get((c, r), [])) == 2, ('casa antiga sem grau 2', c, r)
ponta = {}
visit = set()
for u in vp:
    if len(vp[u]) == 1 and u not in visit:
        ant, cur = None, u
        while True:
            visit.add(cur)
            nx = [w for w in vp[cur] if w != ant]
            if not nx:
                break
            ant, cur = cur, nx[0]
            assert cur != u, 'ciclo no prefixo'
        ponta[u] = cur
        ponta[cur] = u
        visit.add(cur)
# todo vertice de grau 2 no prefixo esta num caminho (sem ciclos): confere contando
assert all(len(l) <= 2 for l in vp.values())
casas = [(a - 1, r) for r in range(R)] + [(a, r) for r in range(R)]
rot, prox_rot, k = {}, 0, 0
for i, u in enumerate(casas):
    g = len(vp.get(u, []))
    if g == 0:
        cod = 0
    elif g == 2:
        cod = 1
    else:
        p = ponta[u]
        assert p in casas, 'ponta de caminho fora da fronteira'
        if p in rot:
            cod = 2 + rot[p]
        else:
            rot[u] = prox_rot
            prox_rot += 1
            cod = 2 + rot[u]
    k |= cod << (4 * i)
assert k == chave, (hex(k), hex(chave))
print(f"ok: o prefixo de {a} colunas termina no estado {chave:032x}")

# 3. estado no certificado
if sys.argv[2] != 'nenhum':
    with open(sys.argv[2], 'rb') as f:
        nn = int(np.frombuffer(f.read(8), dtype=np.uint64)[0])
        reg = np.frombuffer(f.read(24 * nn), dtype=np.dtype([('lo', '<u8'), ('hi', '<u8'), ('x', '<u8')]))
    achou = np.nonzero((reg['lo'] == np.uint64(chave & (2**64 - 1))) & (reg['hi'] == np.uint64(chave >> 64)))[0]
    assert len(achou) == 1, 'estado fora do certificado'
    print(f"ok: estado em S com peso x = {int(reg['x'][achou[0]])}; completamento em b = {b} colunas")
else:
    print("(passo 3 pulado: sem certificado)")

# 4. arestas exigidas (portas)
for arg in sys.argv[3:]:
    c1, r1, c2, r2 = map(int, arg.split(','))
    e = frozenset(((c1, r1), (c2, r2)))
    assert e in vistas, ('aresta exigida ausente do passeio', arg)
    onde = 'prefixo' if max(c1, c2) <= a else ('completamento' if min(c1, c2) >= a - 1 else '???')
    assert onde != '???'
    print(f"ok: aresta exigida (col {c1}, linha {r1})-(col {c2}, linha {r2}) presente, no {onde}")
print("RESULTADO: PASSOU")
