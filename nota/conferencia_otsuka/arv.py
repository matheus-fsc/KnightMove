"""Conferencia de dois numeros da dissertacao de F. Otsuka (YNU, 2022) citados na nota.

1. Arvores geradoras da grade i x i: log tau(i x i) contra 1.1662436 i^2 (Lema 2.3 da
   dissertacao, usado como igualdade T = e^{1.1662436 i^2}). tau pelo teorema matriz-arvore
   (log-determinante do laplaciano reduzido, numpy.linalg.slogdet).
2. A constante (e^{4G/pi} * 213613)^{1/36}, com G a constante de Catalan.

Uso: python arv.py  (numpy). Saida em arv.txt.
"""
import math
import numpy as np

G = 0.915965594177219015054603514932384110774  # constante de Catalan
C = 1.1662436  # valor usado na dissertacao
print(f"4G/pi = {4*G/math.pi:.10f}  (dissertacao: {C})")

B = 213613  # 76020 + 67595 + min(71066, 69998), Tabelas 2.1 a 2.4 da dissertacao
assert 76020 + 67595 + min(71066, 69998) == B
k = (math.exp(4 * G / math.pi) * B) ** (1 / 36)
k2 = (math.exp(C) * B) ** (1 / 36)
print(f"(e^(4G/pi) * {B})^(1/36) = {k:.8f};  com 1.1662436: {k2:.8f}")


def log_tau(i):
    n = i * i
    L = np.zeros((n, n))
    for r in range(i):
        for c in range(i):
            v = r * i + c
            for dr, dc in ((0, 1), (1, 0)):
                rr, cc = r + dr, c + dc
                if rr < i and cc < i:
                    w = rr * i + cc
                    L[v, v] += 1; L[w, w] += 1; L[v, w] -= 1; L[w, v] -= 1
    s, ld = np.linalg.slogdet(L[1:, 1:])
    assert s > 0
    return ld


print("i  log tau(i x i)  1.1662436*i^2  diferenca  diferenca/i")
for i in [2, 3, 4, 5, 6, 8, 10, 15, 20, 30, 40]:
    lt = log_tau(i)
    d = lt - C * i * i
    print(f"{i:2d} {lt:14.4f} {C*i*i:14.4f} {d:10.4f} {d/i:10.4f}")
# conferencia pequena: tau(2x2) = 4, tau(3x3) = 192
assert round(math.exp(log_tau(2))) == 4 and round(math.exp(log_tau(3))) == 192
print("ok: tau(2x2)=4, tau(3x3)=192")
