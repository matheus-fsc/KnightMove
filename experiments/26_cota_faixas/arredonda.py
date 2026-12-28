"""Arredonda o vetor x (double, saida de lbx.c) para inteiros u64 e grava o certificado.

uso: python -I arredonda.py entrada_x.bin saida_cert.bin D [lista_de_exclusao.txt]

x_int(s) = floor(x(s) / max x * 2^D). Estados que viram 0 saem de S. A lista de exclusao
(linhas "hi lo" em hex, formato das falhas do checador) remove estados de S explicitamente.
Este passo usa ponto flutuante, mas ele so FABRICA o certificado: a conferencia (checador.c)
le apenas os inteiros gravados aqui.
"""
import sys
import numpy as np

ent, sai, D = sys.argv[1], sys.argv[2], int(sys.argv[3])
excl = set()
if len(sys.argv) > 4:
    for ln in open(sys.argv[4]):
        p = ln.split()
        if len(p) == 2:
            excl.add((int(p[0], 16), int(p[1], 16)))

with open(ent, 'rb') as f:
    n = int(np.frombuffer(f.read(8), dtype=np.uint64)[0])
    reg = np.frombuffer(f.read(24 * n), dtype=np.dtype([('lo', '<u8'), ('hi', '<u8'), ('w', '<f8')]))
assert len(reg) == n
w = reg['w']
assert np.all(np.isfinite(w)) and np.all(w >= 0)
xi = np.floor(w / w.max() * float(2 ** D)).astype(np.uint64)
mant = xi > 0
if excl:
    tira = np.array([(int(h), int(l)) in excl for l, h in zip(reg['lo'], reg['hi'])])
    mant &= ~tira
out = np.zeros(int(mant.sum()), dtype=np.dtype([('lo', '<u8'), ('hi', '<u8'), ('x', '<u8')]))
out['lo'] = reg['lo'][mant]
out['hi'] = reg['hi'][mant]
out['x'] = xi[mant]
with open(sai, 'wb') as f:
    f.write(np.array([len(out)], dtype=np.uint64).tobytes())
    f.write(out.tobytes())
print(f"estados: {n}, mantidos: {len(out)}, zerados: {int((xi == 0).sum())}, excluidos: {len(excl)}, max = 2^{D}")
