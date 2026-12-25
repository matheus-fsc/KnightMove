"""Teste geometrico da reflexao das linhas usada em portas.c.

uso: python -I testa_reflexao.py passeio.txt caminho/do/portas

Para cada passeio fechado P (o do arquivo, e o seu refletido sigma(P), sigma(linha) = R-1-linha) e
cada comprimento de prefixo a = 2..L-1, calcula o estado de fronteira do prefixo de P e o do prefixo
de sigma(P), no formato do lb.c, com a mesma codificacao do confere_passeio.py (recalculada aqui a
partir das arestas), e confere que `portas sigma` aplicado ao primeiro da o segundo.
Isso testa que a sigma do portas.c e de fato a reflexao geometrica (e nao, por exemplo, a identidade,
que tambem deixaria qualquer conjunto invariante).
"""
import subprocess
import sys


def estado(arestas, R, a):
    pref = [((c1, r1), (c2, r2)) for c1, r1, c2, r2 in arestas if c1 <= a and c2 <= a]
    vp = {}
    for u, v in pref:
        vp.setdefault(u, []).append(v)
        vp.setdefault(v, []).append(u)
    ponta = {}
    for u in vp:
        if len(vp[u]) == 1 and u not in ponta:
            ant, cur = None, u
            while True:
                nx = [w for w in vp[cur] if w != ant]
                if not nx:
                    break
                ant, cur = cur, nx[0]
                assert cur != u
            ponta[u], ponta[cur] = cur, u
    casas = [(a - 1, r) for r in range(R)] + [(a, r) for r in range(R)]
    rot, prox, k = {}, 0, 0
    for i, u in enumerate(casas):
        g = len(vp.get(u, []))
        if g == 0:
            cod = 0
        elif g == 2:
            cod = 1
        else:
            p = ponta[u]
            assert p in casas
            if p in rot:
                cod = 2 + rot[p]
            else:
                rot[u] = prox
                prox += 1
                cod = 2 + rot[u]
        k |= cod << (4 * i)
    return k


linhas = [ln.split() for ln in open(sys.argv[1]) if ln.strip() and not ln.startswith('#')]
R, L = int(linhas[0][1]), int(linhas[0][3])
arestas = [tuple(map(int, ln)) for ln in linhas[1:]]
refl = [(c1, R - 1 - r1, c2, R - 1 - r2) for c1, r1, c2, r2 in arestas]
n = 0
nao_fixos = 0
for P, Q in ((arestas, refl), (refl, arestas)):
    for a in range(2, L):
        s, t = estado(P, R, a), estado(Q, R, a)
        out = subprocess.run([sys.argv[2], 'sigma', str(R), f"{s >> 64:016x}", f"{s & (2**64 - 1):016x}"],
                             capture_output=True, text=True, check=True).stdout.split()
        sig = (int(out[0], 16) << 64) | int(out[1], 16)
        assert sig == t, (a, hex(s), hex(t), hex(sig))
        n += 1
        nao_fixos += s != t
print(f"ok: sigma(estado(prefixo)) = estado(prefixo refletido) em {n} prefixos ({nao_fixos} com estado nao simetrico)")
print("RESULTADO: PASSOU")
