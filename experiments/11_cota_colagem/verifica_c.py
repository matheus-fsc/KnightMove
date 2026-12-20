# Verificação exata (só inteiros) de que c^(6L) <= D(6xL) para o c truncado na 6ª casa,
# e de que (c + 10^-6)^(6L) > D (ou seja, o c truncado é o maior possível com 6 casas).
# uso: python3 -I verifica_c.py
import json, hashlib
for L in [10, 14, 20, 30, 40, 60, 80, 100]:
    j = json.load(open(f'D6x{L}_exato.json')); D = int(j['D']); e = 6 * L
    lo, hi = 1000000, 4000000          # c em milionésimos
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if mid ** e <= D * 10 ** (6 * e): lo = mid
        else: hi = mid
    assert lo ** e <= D * 10 ** (6 * e) < (lo + 1) ** e
    print(f"L={L:3d}  c >= {lo // 10**6}.{lo % 10**6:06d}  (exato: c^{e} <= D < (c+1e-6)^{e})"
          f"  sha256={hashlib.sha256(j['D'].encode()).hexdigest()}")
