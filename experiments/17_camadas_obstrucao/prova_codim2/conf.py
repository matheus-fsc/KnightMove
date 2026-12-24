import json
D=[(1,2),(2,1),(1,-2),(2,-1)]
def G(V):
    V=set(V);return V,{frozenset(((r,c),(r+a,c+b))) for r,c in V for a,b in D if (r+a,c+b) in V}
R=lambda a,b,c,d:{(r,k) for r in range(a,b) for k in range(c,d)}
def bulk(a,b,c,d): return G(R(a,b,c,d)-{(a,c),(a,d-1),(b-1,c),(b-1,d-1)})
def con(V,E):
    p={v:v for v in V}
    def f(x):
        while p[x]!=x:p[x]=p[p[x]];x=p[x]
        return x
    for e in E:
        a,b=e;p[f(a)]=f(b)
    return len({f(v) for v in V})==1
def ham(V,T):
    d={v:0 for v in V}
    for e in T:
        for v in e:d[v]+=1
    return T<=G(V)[1] and set(d.values())=={2} and con(V,T)
bad=[]
for n in range(16,62,2):
    m=n-6;A,B,C,X=bulk(0,m,0,m),bulk(0,m,6,n),bulk(6,n,0,m),bulk(6,n,6,n)
    I=lambda P,Q:(P[0]&Q[0],P[1]&Q[1]);U=lambda P,Q:(P[0]|Q[0],P[1]|Q[1])
    t=[I(A,B),I(C,X),I(U(A,B),U(C,X))]
    if not(U(U(A,B),U(C,X))==bulk(0,n,0,n) and all(con(*x) for x in t)):bad.append(n)
print('cobertura+3 intersecoes conexas n=16..60, falhas:',bad)
J=json.load(open(str(__import__('pathlib').Path(__file__).resolve().parents[3]/'experiments')+'/06_invariante_Q/tightness_inducao/certificado_L.json'))
S=lambda L:{frozenset(map(tuple,e)) for e in L}
ed=lambda *p:frozenset(p);tr=lambda e:frozenset((b,a) for a,b in e);sh=lambda e,k:frozenset((a+k,b) for a,b in e)
eb=ed(tuple(J['a']),tuple(J['b']));et=ed(tuple(J['x']),tuple(J['y']));q=ed((3,0),(1,1))
M,K=S(J['M']),S(J['K']);kn=lambda a,b:sorted((abs(a[0]-b[0]),abs(a[1]-b[1])))==[1,2]
print('padrao',J['a'],J['b'],J['x'],J['y'],'R2',kn(J['a'],J['x']) and kn(J['b'],J['y']))
print('R1',ham(R(0,6,0,6),M),{et,sh(eb,6)}<=M,ham(R(0,6,0,6),K),{et,tr(et)}<=K,[ham(R(0,int(r),0,6),S(T)) and {q,sh(eb,int(r))}<=S(T) for r,T in J['B'].items()])
# codimensao dos losangos e de losangos+hexagonos
def codim(a,b):
    V,E=G(R(0,a,0,b));idx={e:i for i,e in enumerate(E)};nb={v:[] for v in V}
    for e in E:
        x,y=e;nb[x].append(y);nb[y].append(x)
    pv={};rk=0;out=[]
    def add(x):
        nonlocal rk
        while x:
            h=x.bit_length()
            if h in pv:x^=pv[h]
            else:pv[h]=x;rk+=1;return
    for L in(4,6):
        def go(p):
            if len(p)==L:
                if p[0] in nb[p[-1]] and p[1]<p[-1]:add(sum(1<<idx[ed(p[i],p[(i+1)%L])] for i in range(L)))
                return
            for y in nb[p[-1]]:
                if y>p[0] and y not in p:go(p+[y])
        for v in V:go([v])
        out.append(len(E)-len(V)+1-rk)
    return out,con(V,E)
for a,b in[(5,5),(5,6),(6,6),(5,7),(7,7),(6,9),(9,11)]:print((a,b),'codim [los, los+hex], conexo:',codim(a,b))
