# Transcrição literal de Defs.lean (Config, TemEstado, Passo, Fecha); compara com N(h x w) conhecidos.
import sys, itertools
from collections import defaultdict
from functools import lru_cache
def KM(u,v): return {abs(u[0]-v[0]),abs(u[1]-v[1])}=={1,2}
def edges(h,cols,cond):
    V=[(r,c) for c in range(cols) for r in range(h)]
    return [(u,v) for i,u in enumerate(V) for v in V[i+1:] if KM(u,v) and cond(u,v)]
class UF(dict):
    def f(s,x):
        s.setdefault(x,x)
        while s[x]!=x: x=s[x]
        return x
def subsets(es,cap,need):
    # subconjuntos com grau<=cap; need(d) no fim
    out=[]; d=defaultdict(int); cur=[]
    def rec(i):
        if i==len(es):
            if need(d): out.append((tuple(cur)))
            return
        u,v=es[i]; rec(i+1)
        if d[u]<cap.get(u,2) and d[v]<cap.get(v,2):
            d[u]+=1;d[v]+=1;cur.append(es[i]);rec(i+1);cur.pop();d[u]-=1;d[v]-=1
    rec(0); return out
def acic(es):
    U=UF()
    for u,v in es:
        a,b=U.f(u),U.f(v)
        if a==b: return None
        U[a]=b
    return U
def deg(es):
    d=defaultdict(int)
    for u,v in es: d[u]+=1;d[v]+=1
    return d
def estado(h,g,U,base):
    A=[(r,base+c) for r in range(h) for c in range(2)]
    dd=tuple(g(x) for x in A)
    P=[x for x in A if g(x)==1]
    M=frozenset(((x[0],x[1]-base),(y[0],y[1]-base)) for i,x in enumerate(P) for y in P[i+1:] if U.f(x)==U.f(y))
    return (dd,M)
def conta(h,w,b):
    V2=[(r,c) for r in range(h) for c in range(2)]
    vec=defaultdict(int)
    for F in subsets(edges(h,2,lambda u,v:True),{},lambda d:True):
        U=acic(F)
        if U is None: continue
        d=deg(F); vec[estado(h,lambda x:d[x],U,0)]+=1
    E1=edges(h,3,lambda u,v:u[1]>=2 or v[1]>=2)
    for _ in range(w-2-b):
        nx=defaultdict(int)
        for (dd,M),n in vec.items():
            old=dict(zip(V2,dd)); cap={x:2-old[x] for x in V2}
            for E in subsets(E1,cap,lambda d:all(old[(r,0)]+d[(r,0)]==2 for r in range(h))):
                U=acic(list(M)+list(E))
                if U is None: continue
                d=deg(E); nx[estado(h,lambda x:old.get(x,0)+d[x],U,1)]+=n
        vec=nx
    Cb=edges(h,2+b,lambda u,v:u[1]>=2 or v[1]>=2); tot=0
    for (dd,M),n in vec.items():
        old=dict(zip(V2,dd)); cap={x:2-old[x] for x in V2}
        AL=[(r,c) for r in range(h) for c in range(2+b)]
        for C in subsets(Cb,cap,lambda d:all(old.get(x,0)+d[x]==2 for x in AL)):
            U=UF()
            for u,v in list(M)+list(C): U[U.f(u)]=U.f(v)
            if len({U.f(x) for x in AL if old.get(x,0)!=2})==1: tot+=n
    return tot
h,w,b,e=map(int,sys.argv[1:]); r=conta(h,w,b); print(h,w,'b',b,r,'ok' if r==e else 'DIFERE de %d'%e)
