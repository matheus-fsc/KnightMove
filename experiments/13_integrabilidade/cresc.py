# taxa de crescimento por casa (iteração de potência) — validação de gen_cil
import sys, numpy as np, scipy.sparse as sp
arq,h,P=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
with open(arq,'rb') as f:
    nb=int(np.frombuffer(f.read(8),np.int64)[0]); nd=int(np.frombuffer(f.read(4),np.int32)[0])
    rec=np.frombuffer(f.read(),np.dtype([('s','<i4'),('sp','<i4'),('k','u1',8)]),count=nb)
S=3**(P*h); T=sp.csr_matrix((np.ones(nb),(rec['s'],rec['sp'])),shape=(S,S))
x=np.ones(S)
for it in range(3000):
    y=T.T@x; l=y.max(); x=y/l
print(arq,'transicoes',nb,'lambda',l,'por casa',l**(1/h))
