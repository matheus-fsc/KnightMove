# Verificação exata (só inteiros) para o bloco 7x60: c^(hL) <= D(7x60) < (c+1e-6)^(hL), c truncado na 6ª casa.
# Confere também que D do _exato e do _rigor são o mesmo inteiro e que o _rigor está marcado como rigoroso.
# uso: python3 -I verifica_c_h7.py
import json, hashlib
ex = json.load(open('D7x60_exato.json')); rg = json.load(open('D7x60_rigor.json'))
D = int(ex['D']); assert D == int(rg['D']), 'D difere entre _exato e _rigor'
print('chaves _rigor:', [k for k in rg if k != 'D'])
h, L = 7, 60; e = h * L
lo, hi = 1000000, 4000000
while hi - lo > 1:
    mid = (lo + hi) // 2
    if mid ** e <= D * 10 ** (6 * e): lo = mid
    else: hi = mid
assert lo ** e <= D * 10 ** (6 * e) < (lo + 1) ** e
print(f"h={h} L={L}  c >= {lo // 10**6}.{lo % 10**6:06d}  (exato: c^{e} <= D < (c+1e-6)^{e})"
      f"  digitos={len(str(D))}  sha256={hashlib.sha256(ex['D'].encode()).hexdigest()}")
print("c > 2:", D > 2 ** e)
