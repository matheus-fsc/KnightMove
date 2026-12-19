# Teste do lema com o conjunto EXATO que D conta: todo bloco 6x6 contém as 4 portas (κ = 2, ρ = 2).
# Grade 3x3 de blocos -> 18x18. Árvore geradora: cada linha de blocos em cadeia + a primeira coluna.
# Confere: (1) resultado é ciclo hamiltoniano; (2) volta: desfazer as fusões recupera os 9 blocos; (3) distintos.
import numpy as np, random
n=6; D=[(1,2),(2,1),(2,-1),(1,-2),(-1,-2),(-2,-1),(-2,1),(-1,2)]
ar=[]
for x in range(n):
    for y in range(n):
        for dx,dy in D:
            a,b=x+dx,y+dy
            if 0<=a<n and 0<=b<n and x*n+y<a*n+b: ar.append(((x,y),(a,b)))
M=np.fromfile('t6.bin',dtype=np.uint64).reshape(-1,2)
def E(p,q): return frozenset([p,q])
tours=[{E(*ar[e]) for e in range(len(ar)) if (int(M[t,e>>6])>>(e&63))&1} for t in range(len(M))]
h=L=6; rho=2; kap=2
P=[E((rho-1,0),(rho+1,1)),E((rho,L-2),(rho+2,L-1)),E((0,kap-1),(1,kap+1)),E((h-2,kap),(h-1,kap+2))]
T4=[T for T in tours if all(p in T for p in P)]
print("tours 6x6 com as 4 portas:",len(T4))
def sh(e,dr,dc): return frozenset((a+dr,b+dc) for a,b in e)
def knight(p,q): return {abs(p[0]-q[0]),abs(p[1]-q[1])}=={1,2}
# fusões: (removidas, adicionadas) em coordenadas absolutas
fus=[]
for I in range(3):
    for J in range(2):   # horizontal entre bloco (I,J) e (I,J+1)
        r0,c0=6*I,6*J
        fus.append(([sh(E((rho,L-2),(rho+2,L-1)),r0,c0), sh(E((rho-1,0),(rho+1,1)),r0,c0+6)],
                    [E((r0+rho+2,c0+L-1),(r0+rho+1,c0+L+1)), E((r0+rho-1,c0+L),(r0+rho,c0+L-2))]))
for I in range(2):       # vertical entre bloco (I,0) e (I+1,0)
    r0,c0=6*I,0
    fus.append(([sh(E((h-2,kap),(h-1,kap+2)),r0,c0), sh(E((0,kap-1),(1,kap+1)),r0+6,c0)],
                [E((r0+h-1,c0+kap+2),(r0+h+1,c0+kap+1)), E((r0+h,c0+kap-1),(r0+h-2,c0+kap))]))
assert all(knight(*tuple(e)) for _,add in fus for e in add)
conj=[{v for e in rem+add for v in e} for rem,add in fus]
print("cada fusão usa 4 vértices:", all(len(c)==4 for c in conj), "| fusões disjuntas entre si:", sum(map(len,conj))==len(set().union(*conj)))
def ham(G,N):
    adj={}
    for e in G:
        a,b=tuple(e); adj.setdefault(a,[]).append(b); adj.setdefault(b,[]).append(a)
    if len(adj)!=N*N or any(len(v)!=2 for v in adj.values()): return False
    s=next(iter(adj)); prev=None; cur=s; k=0
    while True:
        nx=adj[cur][0] if adj[cur][0]!=prev else adj[cur][1]; prev,cur=cur,nx; k+=1
        if cur==s: break
    return k==N*N
random.seed(7); ok=volta=0; vistos=set(); R=3000
for t in range(R):
    blocos=[[random.choice(T4) for J in range(3)] for I in range(3)]
    G=set()
    for I in range(3):
        for J in range(3): G|={sh(e,6*I,6*J) for e in blocos[I][J]}
    for rem,add in fus:
        assert all(e in G for e in rem); G-=set(rem); G|=set(add)
    ok+=ham(G,18) and all(knight(*tuple(e)) for e in G); vistos.add(frozenset(G))
    # volta
    H=set(G)
    for rem,add in fus: H-=set(add); H|=set(rem)
    rec=all({frozenset((a-6*I,b-6*J) for a,b in e) for e in H if all(6*I<=a<6*I+6 and 6*J<=b<6*J+6 for a,b in e)}==blocos[I][J] for I in range(3) for J in range(3))
    volta+=rec
print(f"{ok}/{R} viraram ciclo hamiltoniano do 18x18 | volta recuperou os 9 blocos em {volta}/{R} | tours distintos: {len(vistos)}")
