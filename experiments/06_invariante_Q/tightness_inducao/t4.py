import sys; import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib_passo import *
# rank direto da soma dos 4 Z_bulk em n=16,18,20
def ciclos(Es):
    ad={}
    for e in Es:
        a,b=e; ad.setdefault(a,[]).append(b); ad.setdefault(b,[]).append(a)
    r=min(ad); P={r:frozenset()}; st=[r]; tr=set()
    for u in st:
        for w in ad[u]:
            if w not in P: P[w]=P[u]^{E(u,w)}; tr.add(E(u,w)); st.append(w)
    return [P[tuple(e)[0]]^P[tuple(e)[1]]^{e} for e in Es-tr]
for n in(14,16,18,20):
    m=n-6; tudo=bulk(0,n,0,n); idx={e:i for i,e in enumerate(tudo)}
    g=[c for b in((0,m,0,m),(0,m,6,n),(6,n,0,m),(6,n,6,n)) for c in ciclos(bulk(*b))]
    print("n",n,*["rank soma",rank(g,idx),"dim Z_bulk",3*n*n-12*n+5],flush=True)
