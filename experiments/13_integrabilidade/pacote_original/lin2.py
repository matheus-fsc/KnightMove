import numpy as np, sys
h=int(sys.argv[1]); f=open(f't{h}.bin','rb'); nb=np.frombuffer(f.read(8),dtype=np.int64)[0]
rec=np.frombuffer(f.read(),dtype=np.dtype([('s','<i4'),('sp','<i4'),('k','u1',4)]),count=nb)
S=3**(2*h); R=rec['s'].astype(np.int64); C=rec['sp'].astype(np.int64); K4=rec['k'].astype(np.float64); del rec
def digits(x):
    D=np.zeros((len(x),2*h),dtype=np.int64); q=x.copy()
    for i in range(2*h): D[:,i]=q%3; q//=3
    return D
Dn=digits(C)[:,h:]                     # graus (para trás) da coluna nova
Kv=np.stack([(Dn==v).sum(1) for v in range(3)],1).astype(float)   # casas com 0,1,2 arestas para trás
K=np.hstack([K4,Kv])                   # 7 parâmetros: wA wB wC wD phi0 phi1 phi2
Ds=digits(np.arange(S))
Gs=[((Ds[:,:h]==v).sum(1)).astype(float) for v in (1,2)]+[((Ds[:,h:]==v).sum(1)).astype(float) for v in (1,2)]
def mv(d,X):
    Y=np.empty_like(X)
    for j in range(X.shape[1]): Y[:,j]=np.bincount(R,weights=d*X[C,j],minlength=S)
    return Y
rng=np.random.default_rng(11); X=rng.normal(size=(S,3))
for trial in range(5):
    p=np.exp(rng.normal(0,0.4,7)) if trial else np.ones(7)
    d=np.exp(K@np.log(p)); T=lambda Y: mv(d,Y)
    TX=T(X); TTX=T(TX); nrm=np.linalg.norm(TTX)
    cols=[]
    for i in range(7):
        di=d*K[:,i]; Ti=lambda Y: mv(di,Y)
        cols.append((T(Ti(X))-Ti(TX)).ravel()/nrm)
    for g in Gs:                        # [T,[G,T]] = 2TGT - TTG - GTT
        g=g[:,None]
        cols.append((2*T(g*TX)-T(T(g*X))-g*TTX).ravel()/nrm)
    A=np.array(cols).T; U,sv,Vt=np.linalg.svd(A,full_matrices=False)
    v=Vt[-1]; 
    print('teste %d  sv: %s'%(trial,' '.join('%.1e'%x for x in sv)))
    print('        vetor do menor sv: pesos=%s gauge=%s'%(np.round(v[:7],3),np.round(v[7:],3)),flush=True)
