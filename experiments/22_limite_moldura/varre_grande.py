"""Conexidade para n grandes (n = 242..600) em tamanhos selecionados."""
import json
from varre import checa
out = {}
for (h, L) in [(6, 6), (7, 60), (8, 10), (9, 14), (6, 100), (12, 12), (20, 20), (13, 8)]:
    ruins = [n for n in range(242, 601, 2) if checa(n, h, L)[0] != 'ok']
    out[f'{h}x{L}'] = {'n': [242, 600], 'falhas': ruins}
    print(h, L, ruins, flush=True)
json.dump(out, open('varredura_grande.json', 'w'), indent=1)
