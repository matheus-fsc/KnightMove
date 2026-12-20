# Controle positivo: 2-fatores da rede quadrada (= modelo de 6 vértices pela regra do gelo) num cilindro de largura h,
# matriz de transferência coluna a coluna com PESOS DE VÉRTICE (H reto, V reto, 4 cantos).
# Se o método funciona, deve achar b != a com [T(a),T(b)] = 0 (a família integrável do 6-vértices).
import numpy as np, itertools, sys
from scipy.optimize import minimize
h=int(sys.argv[1]) if len(sys.argv)>1 else 6
S=1<<h
# cada vértice da coluna nova: esquerda (do estado s), direita (estado s'), cima, baixo (verticais periódicas)
# configurações com grau 2: LR, UD, LU, LD, RU, RD  -> índices 0..5
def T(w):
    M=np.zeros((S,S))
    for s in range(S):
        for v in range(1<<h):          # v bit r = aresta vertical entre linha r e r+1 (mod h)
            for sp in range(S):
                wt=1.0
                for r in range(h):
                    L=(s>>r)&1; R=(sp>>r)&1; U=(v>>r)&1; D=(v>>((r-1)%h))&1
                    if L+R+U+D!=2: wt=0;break
                    k={(1,1,0,0):0,(0,0,1,1):1,(1,0,1,0):2,(1,0,0,1):3,(0,1,1,0):4,(0,1,0,1):5}[(L,R,U,D)]
                    wt*=w[k]
                if wt: M[s,sp]+=wt
    return M
def comm(a,b):
    A=T(a);B=T(b); C=A@B-B@A; return np.linalg.norm(C)/np.linalg.norm(A@B)
rng=np.random.default_rng(1)
la=rng.normal(0,0.4,6); a=np.exp(la)
print('h=%d  [T(a),T(a)] sanity=%.1e'%(h,comm(a,a)))
for r in [0.3,1.0]:
    best=1
    for t in range(6):
        v0=rng.normal(size=6)
        f=lambda v: comm(a,np.exp(la+r*v/np.linalg.norm(v)))
        res=minimize(f,v0,method='Nelder-Mead',options={'maxfev':1500,'xatol':1e-10,'fatol':1e-14})
        best=min(best,res.fun)
    print('raio %.1f: min ||[T(a),T(b)]||/||T(a)T(b)|| = %.2e'%(r,best))
