"""Confere as pecas do passo tight(n-6) => tight(n), n par >= 16."""
import random, itertools, sys
sys.setrecursionlimit(10000)
MV=[(1,2),(2,1),(-1,2),(-2,1),(1,-2),(2,-1),(-1,-2),(-2,-1)]
def E(a,b): return frozenset((a,b))
def adj(a,b): return (abs(a[0]-b[0]),abs(a[1]-b[1])) in((1,2),(2,1))
def edges(V): return {E(v,(v[0]+d,v[1]+e)) for v in V for d,e in MV if (v[0]+d,v[1]+e) in V}
def box(r0,r1,c0,c1): return {(r,c) for r in range(r0,r1) for c in range(c0,c1)}
def cantos(r0,r1,c0,c1): return {(r,c) for r in(r0,r1-1) for c in(c0,c1-1)}
def bulk(*b): return edges(box(*b)-cantos(*b))
def comps(V,Es):
    p={v:v for v in V}
    def f(x):
        while p[x]!=x: p[x]=p[p[x]]; x=p[x]
        return x
    for e in Es:
        a,b=e; p[f(a)]=f(b)
    return len({f(v) for v in V})
def verts(Es): return {v for e in Es for v in e}
def ham(V,T):
    if len(T)!=len(V) or not T<=edges(V): return False
    g={v:0 for v in V}
    for e in T:
        for v in e: g[v]+=1
    return all(x==2 for x in g.values()) and comps(V,T)==1
def tour(V,rng,req=None):
    nb={v:[(v[0]+d,v[1]+e) for d,e in MV if (v[0]+d,v[1]+e) in V] for v in V}
    while True:
        s,x=tuple(req) if req else (min(V),None)
        path=[s]+([x] if req else []); seen=set(path); cnt=0
        def go():
            nonlocal cnt
            cnt+=1
            if cnt>1500: return False
            u=path[-1]
            if len(path)==len(V): return adj(u,s)
            livre=lambda z: z not in seen or z==s or z==path[-1]
            c=[w for w in nb[u] if w not in seen]
            r=[z for z in nb[s] if z not in seen]
            if not r: return False
            if len(r)==1 and len(path)<len(V)-1: c=[w for w in c if w!=r[0]]
            # vizinhos nao visitados que so fecham se forem o proximo
            def falta(w): return sum(livre(z) for z in nb[w])
            if any(falta(w)<2 for w in c): return False
            f=[w for w in c if falta(w)==2 and w not in nb[s]]
            if len(f)>1: return False
            if f: c=f
            c.sort(key=lambda w:(falta(w),rng.random()))
            for w in c:
                path.append(w); seen.add(w)
                if go(): return True
                path.pop(); seen.discard(w)
            return False
        if go(): return {E(path[i],path[(i+1)%len(path)]) for i in range(len(path))}
def cola(T1,T2,proib):
    for e in T1-proib:
        a,b=e
        for f in T2-proib:
            c,d=f
            for x,y in((c,d),(d,c)):
                if adj(a,x) and adj(b,y): return T1^T2^{e,f,E(a,x),E(b,y)}
def rank(vs,idx):
    piv={}
    for v in vs:
        x=0
        for e in v: x^=1<<idx[e]
        while x:
            h=x.bit_length()
            if h in piv: x^=piv[h]
            else: piv[h]=x; break
    return len(piv)
def cortes(m): # particao de m em 6,8,10
    r={0:6,2:8,4:10}[m%6]; return [r]+[6]*((m-r)//6)
def tourL(n,rng):
    m=n-6; q=E((3,m),(1,m+1)); bl=[]; r=0
    for h in cortes(m): bl.append((r,r+h,m,n)); r+=h
    bl.append((m,n,m,n)); c=m
    for h in reversed(cortes(m)): bl.append((m,n,c-h,c)); c-=h
    while True:
        T=None; ok=True
        for i,b in enumerate(bl):
            U=tour(box(*b),rng,q if i==0 else None)
            T=U if T is None else cola(T,U,{q})
            if T is None: ok=False;break
        if ok: return T,q
