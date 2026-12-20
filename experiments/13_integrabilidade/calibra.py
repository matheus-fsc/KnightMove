# Calibração das referências do Teste C com a MESMA função de razões do espectro.py:
# Poisson 2D (pontos uniformes num disco) e Ginibre complexa (autovalores de matriz gaussiana), com o mesmo corte de bordas.
import numpy as np
from scipy.spatial import cKDTree
def razoes(ev):
    o=np.argsort(np.abs(ev)); n=len(ev); ev=ev[o[int(.1*n):int(.9*n)]]
    tr=cKDTree(np.c_[ev.real,ev.imag]); d,i=tr.query(np.c_[ev.real,ev.imag],k=3)
    z=(ev[i[:,1]]-ev)/(ev[i[:,2]]-ev); return len(ev), np.abs(z).mean(), np.cos(np.angle(z)).mean()
rng=np.random.default_rng(0)
for n in (2000,5000):
    r=np.sqrt(rng.random(n)); t=2*np.pi*rng.random(n); print('Poisson 2D n=%d  N=%d |z|=%.3f cos=%.3f'%((n,)+razoes(r*np.exp(1j*t))))
for n in (1000,2000):
    A=(rng.normal(size=(n,n))+1j*rng.normal(size=(n,n)))/np.sqrt(2*n); print('Ginibre n=%d  N=%d |z|=%.3f cos=%.3f'%((n,)+razoes(np.linalg.eigvals(A))))
    A=rng.normal(size=(n,n))/np.sqrt(n); ev=np.linalg.eigvals(A); ev=ev[np.abs(ev.imag)>1e-8]; print('Ginibre REAL (só complexos) n=%d  N=%d |z|=%.3f cos=%.3f'%((n,)+razoes(ev)))
