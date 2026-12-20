# Otimiza (θα, θβ, θγ) para altura m usando fmaxw (double, sem certificação). Uso: python3 opt.py m colunas
import subprocess, sys, math
from scipy.optimize import minimize
m, cols = sys.argv[1], sys.argv[2]
x0 = [math.log(t) for t in (0.75, 0.70, 0.75)]
def f(v):
    a, b, g = [math.exp(t) for t in v]
    o = subprocess.run(['./fmaxw', m, cols, '0', str(a), str(b), str(g)], capture_output=True, text=True).stdout
    return float(o.split('por_casa=')[1])
r = minimize(f, x0, method='Nelder-Mead', options={'xatol': 1e-3, 'fatol': 1e-6, 'maxfev': 60})
print(m, r.fun, [math.exp(t) for t in r.x])
