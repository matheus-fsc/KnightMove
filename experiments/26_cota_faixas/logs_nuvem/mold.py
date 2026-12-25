import sys;sys.path.insert(0,'/tmp/kmx/experiments/22_limite_moldura')
from construcao import constroi
K=[(1,2),(2,1),(-1,2),(-2,1),(1,-2),(2,-1),(-1,-2),(-2,-1)];kn=lambda a,b:(a[0]-b[0],a[1]-b[1]) in K
def chk(n,h,L):
    P,B=constroi(n,h,L);own={}
    ar=0
    for i,(a,b,c,d) in enumerate(P):
        assert b-a>=5 and d-c>=5 and (b-a)*(d-c)%2==0,(a,b,c,d); ar+=(b-a)*(d-c)
        for r,s in((a,1),(b-1,-1)):
            for k,t in((c,1),(d-1,-1)):
                for u,v in((1,2),(2,1)): own.setdefault((r,k),[]).append((i,(r+u*s,k+v*t)))
    # particao: area + sem sobreposicao por casa
    occ=bytearray(n*n)
    for a,b,c,d in P:
        assert 0<=a and b<=n and 0<=c and d<=n
        for r in range(a,b):
            assert not any(occ[r*n+c:r*n+d]); occ[r*n+c:r*n+d]=b'\1'*(d-c)
    assert ar==n*n
    E={}
    for p,l in own.items():
        for i,q in l:
            for m in (p,q): E.setdefault(m,[]).append((i,p,q))
    p=list(range(len(P)));uso={}
    def f(x):
        while p[x]!=x:p[x]=p[p[x]];x=p[x]
        return x
    for x,l in own.items():
        for i,q in l:
            for u,v in K:
                y=(x[0]+u,x[1]+v)
                for j,a,b in E.get(y,[]):
                    if j==i: continue
                    z=b if a==y else a
                    if kn(q,z):
                        e=frozenset((x,q));g=frozenset((a,b))
                        uso.setdefault(e,set()).add(g); uso.setdefault(g,set()).add(e); p[f(i)]=f(j)
    return len({f(i) for i in range(len(P))}),max(map(len,uso.values()))
bad=[];ok=0;pul=0
for h in range(6,16):
    for L in range(6,19,2):
        for n in range(60,190,2):
            try: c,u=chk(n,h,L)
            except AssertionError as e: pul+=1;bad.append((n,h,L,'assert'));continue
            ok+=1
            if c!=1 or u!=1: bad.append((n,h,L,c,u))
for n in range(150,330,2):
    c,u=chk(n,7,60);ok+=1
    if c!=1 or u!=1:bad.append((n,7,60,c,u))
print('conexos e portas unicas:',ok,'excecoes',len(bad),bad[:12],'maior n nas excecoes',max([b[0] for b in bad] or [0]))
