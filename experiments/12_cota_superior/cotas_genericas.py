# Cotas superiores genéricas para N(n) (passeios fechados n x n), com verificação em inteiros.
#  Brégman:      N(n) <= 1/2 prod_v (d_v!)^(1/d_v)                                  [nota, observação antiga]
#  Feder–Subi:   N(n) <= 1/2 prod_v (d_v!)^(1/(2 d_v)) ((d_v-1)!)^(1/(2(d_v-1)))     [TR07-063, Thm 3, com graus d_v]
#  Teorema 2 de Feder–Subi (|U| par):  N(n) <= pm(n)^2/4.
# Uso: python3 cotas_genericas.py
import math
from fractions import Fraction
f = math.factorial
def graus(n):
    D = []
    for r in range(n):
        for c in range(n):
            D.append(sum(0 <= r+a < n and 0 <= c+b < n for a, b in
                         ((1,2),(2,1),(2,-1),(1,-2),(-1,2),(-2,1),(-2,-1),(-1,-2))))
    return D
breg = f(8)**(1/8)
fs = f(8)**(1/16) * f(7)**(1/14)
print(f"(8!)^(1/8)            = {breg:.9f}")
print(f"(8!)^(1/16)(7!)^(1/14) = {fs:.9f}")
# inteiros: (8!)^(1/16)(7!)^(1/14) < 3.567  <=>  (8!)^7 (7!)^8 < 3.567^112
print("check (8!)^7 (7!)^8 * 10000^112 < 35671^112 (constante < 3.5671):", f(8)**7 * f(7)**8 * 10000**112 < 35671**112)
print("check (8!)^7 (7!)^8 * 10000^112 > 35670^112 (constante > 3.5670; o 3.5669 do PROMPT esta errado):", f(8)**7 * f(7)**8 * 10000**112 > 35670**112)
print("check 40320 * 10^32 < 37644^8 (Brégman < 3.7644):", 40320 * 10**32 < 37644**8)
for n in (6, 8, 10):
    D = graus(n)
    lb = math.log(0.5) + sum(math.log(f(d))/d for d in D)
    lf = math.log(0.5) + sum(math.log(f(d))/(2*d) + math.log(f(d-1))/(2*(d-1)) for d in D)
    print(f"n={n}: Bregman = {math.exp(lb):.4e}   Feder-Subi (graus reais) = {math.exp(lf):.4e}"
          f"   por casa: {math.exp(lb/n/n):.4f} / {math.exp(lf/n/n):.4f}")
pm8 = 2849759680   # emparelhamentos perfeitos do 8x8 (cota_superior_permanente.py; = Schröer–Wegener)
print(f"n=8: pm^2/4 = {pm8**2/4:.4e}")
