# Integrabilidade do controle: a matriz linha-a-linha t(λ) dos pesos de MNR comuta para λ diferentes;
# controle do controle: com w_c (cruzamento) fora da fórmula, não comuta.
import sys; sys.path.insert(0, '.')
from mnr import *
for L in (6, 8):
    M = LinhaALinha(L)
    for n in (0.001, 0.5, 1.0, 2 ** 0.5):
        k = 1 - n / 2; nc = lambda A, B: abs(A @ B - B @ A).max() / abs(A @ B).max()
        A, B2 = M.t_int(0.21 * k, n), M.t_int(0.63 * k, n)
        l = 0.21 * k; Ae = M.t(0.8 * l * (k - l), k - l, l, n)
        print('L=%d n=%.3f  [t(λ),t(λ\')] = %.1e   com w_c×0,8: %.1e' % (L, n, nc(A, B2), nc(Ae, B2)))
