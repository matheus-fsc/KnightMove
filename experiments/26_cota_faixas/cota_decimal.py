"""Decimal certificado: maior d = D/10^6 com d^(2h) <= P/Q, conferido em inteiros exatos.

uso: python -I cota_decimal.py h P Q
Se o checador passou com mu = P/Q, o lema da faixa (lema.md) da c >= mu^(1/(2h)) >= d.
"""
import sys

h, P, Q = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
E = 2 * h
esc = 10**6
# busca binaria em D inteiro: D^E * Q <= P * esc^E
lo, hi = 0, 10 * esc
while lo < hi:
    m = (lo + hi + 1) // 2
    if m**E * Q <= P * esc**E:
        lo = m
    else:
        hi = m - 1
D = lo
assert D**E * Q <= P * esc**E < (D + 1)**E * Q
print(f"h={h} mu=P/Q={P}/{Q}: c >= mu^(1/{E}) >= {D // esc}.{D % esc:06d}  (conferido: {D}^{E}*Q <= P*10^{6*E} < ({D}+1)^{E}*Q)")
