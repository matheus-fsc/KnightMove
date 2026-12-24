import sys, itertools
w,N=int(sys.argv[1]),int(sys.argv[2])
L=open(f'base_{w}x{N}.txt').read().split('\n')
Es=[tuple(map(int,e.split(','))) for e in L[1].split()]; m=len(Es)
rows=[(int(l.split()[0][::-1],2),int(l.split()[1])) for l in L[2:] if l]
nm=lambda v:(v%w,v//w) # (linha, coluna)
col=[sum(((r>>i)&1)<<j for j,(r,_) in enumerate(rows)) for i in range(m)]
cst=sum(c<<j for j,(_,c) in enumerate(rows))
def show(i): return "%s-%s"%tuple(map(str,(nm(Es[i][0]),nm(Es[i][1])))).__class__(map(str,(nm(Es[i][0]),nm(Es[i][1])))) if 0 else f"{nm(Es[i][0])}-{nm(Es[i][1])}"
nunca=[i for i in range(m) if col[i]==0]; sempre=[i for i in range(m) if col[i]==cst]
print(f"== {w}x{N} m={m} nunca usadas:",[show(i) for i in nunca]); print("sempre:",[show(i) for i in sempre])
class Sp:
    def __init__(s): s.p={}
    def add(s,x):
        while x:
            h=x.bit_length()
            if h in s.p: x^=s.p[h]
            else: s.p[h]=x; return True
        return False
X=Sp()
V=w*N
for v in range(V): X.add(sum(1<<i for i,e in enumerate(Es) if v in e))
base=len(X.p)
deg=[sum(v in e for e in Es) for v in range(V)]
mand=[i for i,e in enumerate(Es) if deg[e[0]]==2 or deg[e[1]]==2]
for i in mand[1:]: X.add((1<<mand[0])|(1<<i))
print("Q =",len(X.p)-base,"deficit =",m-len(rows)-base)
# funcionais homogeneos novos, por peso crescente (aresta mand[0] faz papel de constante)
tot=m-len(rows)-base; k0=1<<mand[0]
def novo(S,par):
    x=sum(1<<i for i in S)
    if par: x^=k0
    if X.add(x): print("  novo peso",len(S),"soma =",int(par),[show(i) for i in S]); 
for r in (1,2,3,4):
    if len(X.p)-base==tot: break
    if r<4:
        D={}
        for S in itertools.combinations(range(m),r-1):
            s=0
            for i in S:s^=col[i]
            D.setdefault(s,[]).append(S)
        for i in range(m):
            for par in(0,1):
                for S in D.get(col[i]^(cst if par else 0),[]):
                    if i not in S: novo(sorted(S+(i,)),par)
    else:
        P={}
        for a,b in itertools.combinations(range(m),2):
            s=col[a]^col[b]
            for par in(0,1):
                for q in P.get(s^(cst if par else 0),[]):
                    if a not in q and b not in q: novo(sorted(q+(a,b)),par)
            P.setdefault(s,[]).append((a,b))
print("explicado:",len(X.p)-base,"de",tot)
