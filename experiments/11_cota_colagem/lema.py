# Teste do lema de colagem com blocos 6x6 reais, num tabuleiro 12x12 (2x2 blocos).
# Losango (4-ciclo do cavalo) que cruza a fronteira horizontal entre linhas r+1 | r+2:
#   (r,c)-(r+1,c+2) em cima, (r+2,c-1)-(r+3,c+1) embaixo; cruzam (r+1,c+2)-(r+3,c+1) e (r+2,c-1)-(r,c).
import numpy as np, random
n=6; D=[(1,2),(2,1),(2,-1),(1,-2),(-1,-2),(-2,-1),(-2,1),(-1,2)]
ar=[]
for x in range(n):
    for y in range(n):
        for dx,dy in D:
            a,b=x+dx,y+dy
            if 0<=a<n and 0<=b<n and x*n+y<a*n+b: ar.append(((x,y),(a,b)))
idx={frozenset(e):i for i,e in enumerate(ar)}
M=np.fromfile('t6.bin',dtype=np.uint64).reshape(-1,2)
tours=[{ar[e] for e in range(len(ar)) if (int(M[t,e>>6])>>(e&63))&1} for t in range(len(M))]
tours=[{frozenset(e) for e in T} for T in tours]
def E(p,q): return frozenset([p,q])
h=L=6; rho=2; kap=2
porta={'baixo':E((h-2,kap),(h-1,kap+2)), 'cima':E((0,kap-1),(1,kap+1)),
       'dir':E((rho,L-2),(rho+2,L-1)), 'esq':E((rho-1,0),(rho+1,1))}
def knight(p,q): return {abs(p[0]-q[0]),abs(p[1]-q[1])}=={1,2}
# confere geometria: as 4 portas são arestas do cavalo
assert all(knight(*tuple(e)) for e in porta.values())
def com(*ps): return [T for T in tours if all(porta[p] in T for p in ps)]
for ps in (('dir',),('dir','baixo'),('esq',),('esq','dir'),('cima',),('cima','dir'),('esq','cima','dir','baixo')):
    print(f"tours 6x6 contendo portas {ps}: {len(com(*ps))}")
# monta 12x12: blocos B00 (dir,baixo), B01 (esq), B10 (cima,dir), B11 (esq); fusões: B00-B01, B10-B11, B00-B10
def desloca(T,dr,dc): return {frozenset((a+dr,b+dc) for a,b in e) for e in T}
def funde(G,rem1,rem2,add1,add2):
    assert rem1 in G and rem2 in G; G=set(G); G-= {rem1,rem2}; G|={add1,add2}; return G
def ham(G,N):
    adj={}
    for e in G:
        a,b=tuple(e); adj.setdefault(a,[]).append(b); adj.setdefault(b,[]).append(a)
    if len(adj)!=N*N or any(len(v)!=2 for v in adj.values()): return False
    s=next(iter(adj)); prev=None; cur=s; k=0
    while True:
        nx=adj[cur][0] if adj[cur][0]!=prev else adj[cur][1]; prev,cur=cur,nx; k+=1
        if cur==s: break
    return k==N*N and all(knight(*tuple(e)) for e in G)
random.seed(1); ok=0; vistos=set()
A,B,C,Dd=com('dir','baixo'),com('esq'),com('cima','dir'),com('esq')
for t in range(2000):
    T00,T01,T10,T11=random.choice(A),random.choice(B),random.choice(C),random.choice(Dd)
    G=desloca(T00,0,0)|desloca(T01,0,6)|desloca(T10,6,0)|desloca(T11,6,6)
    # horizontal (fronteira entre colunas 5|6), linha base rho
    def fh(G,r0):
        return funde(G,E((r0+rho,L-2),(r0+rho+2,L-1)),E((r0+rho-1,L),(r0+rho+1,L+1)),
                     E((r0+rho+2,L-1),(r0+rho+1,L+1)),E((r0+rho-1,L),(r0+rho,L-2)))
    G=fh(G,0); G=fh(G,6)
    # vertical (fronteira entre linhas 5|6), coluna base kap
    G=funde(G,E((h-2,kap),(h-1,kap+2)),E((h,kap-1),(h+1,kap+1)),E((h-1,kap+2),(h+1,kap+1)),E((h,kap-1),(h-2,kap)))
    ok+=ham(G,12); vistos.add(frozenset(G))
print(f"\nfusões testadas: {ok}/2000 viraram ciclo hamiltoniano do 12x12; tours distintos gerados: {len(vistos)}")
