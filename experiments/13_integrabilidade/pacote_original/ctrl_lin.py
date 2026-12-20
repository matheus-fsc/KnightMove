import numpy as np, sys
h=6; S=1<<h
idx={(1,1,0,0):0,(0,0,1,1):1,(1,0,1,0):2,(1,0,0,1):3,(0,1,1,0):4,(0,1,0,1):5}
# lista de transições com contagem de cada tipo de vértice
trans=[]
for s in range(S):
    for v in range(1<<h):
        for sp in range(S):
            cnt=[0]*6; ok=True
            for r in range(h):
                key=((s>>r)&1,(sp>>r)&1,(v>>r)&1,(v>>((r-1)%h))&1)
                if key not in idx: ok=False;break
                cnt[idx[key]]+=1
            if ok: trans.append((s,sp,*cnt))
tr=np.array(trans); R=tr[:,0];C=tr[:,1];K=tr[:,2:].astype(float)
def Tm(d): M=np.zeros((S,S)); np.add.at(M,(R,C),d); return M
rng=np.random.default_rng(5)
def teste(nome,par,trials=4):
    for t in range(trials):
        p=np.exp(rng.normal(0,0.4,par.shape[1]))
        lw=par@np.log(p)          # log dos 6 pesos de vértice
        d=np.exp(K@lw); T=Tm(d)
        cols=[]
        for j in range(par.shape[1]):
            dj=d*(K@par[:,j]); Tj=Tm(dj); cols.append((T@Tj-Tj@T).ravel())
        A=np.array(cols).T/np.linalg.norm(T@T); sv=np.linalg.svd(A,compute_uv=False)
        print(nome,' '.join('%.1e'%x for x in sv))
# pesos de vértice livres (6 parâmetros)
teste('6v pesos de vertice:',np.eye(6))
# só pesos de aresta: H reto = wH, V reto = wV, cantos = sqrt(wH wV)
teste('6v pesos de aresta :',np.array([[1,0],[0,1],[.5,.5],[.5,.5],[.5,.5],[.5,.5]]))
