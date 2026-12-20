import numpy as np, sys
h=int(sys.argv[1]); f=open(f't{h}.bin','rb'); nb=np.frombuffer(f.read(8),dtype=np.int64)[0]
rec=np.frombuffer(f.read(),dtype=np.dtype([('s','<i4'),('sp','<i4'),('k','u1',4)]),count=nb)
S=3**(2*h); R=rec['s'].astype(np.int64); C=rec['sp'].astype(np.int64); K=rec['k'].astype(np.float64); del rec
def mv(d,X):
    Y=np.empty_like(X)
    for j in range(X.shape[1]): Y[:,j]=np.bincount(R,weights=d*X[C,j],minlength=S)
    return Y
rng=np.random.default_rng(3); X=rng.normal(size=(S,3))
for trial in range(6):
    w=np.exp(rng.normal(0,0.4,4)) if trial else np.ones(4)
    d=np.exp(K@np.log(w)); TX=mv(d,X)
    cols=[]
    for i in range(4):
        di=d*K[:,i]                      # T_i = w_i dT/dw_i
        G=mv(d,mv(di,X))-mv(di,TX)       # [T, T_i] X
        cols.append(G.ravel())
    A=np.array(cols).T; A/=np.linalg.norm(mv(d,TX))
    sv=np.linalg.svd(A,compute_uv=False)
    print('pesos=%s  valores singulares de [T,∂T]: %s'%(np.round(w,3),' '.join('%.2e'%x for x in sv)),flush=True)
