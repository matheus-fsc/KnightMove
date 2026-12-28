# Teste da construcao B do BLUEPRINT_teoremaB.md (nao e premissa de nenhuma prova).
# Uso: compilar passeio.c (branch experimento/dnc-blocos, experiments/22_limite_moldura) e rodar
#   python3 simula_construcao_B.py /caminho/do/binario/passeio
# Construcao B: topo T de altura t; K faixas de altura h; cortes 6+jL (faixa par) e 8+jL (impar).
import json,os,random,subprocess,sys
from functools import lru_cache
W={tuple(map(int,k.split('x'))):v for k,v in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'testemunhas.json'))).items()}
fs=frozenset
def cav(u,v): return sorted((abs(u[0]-v[0]),abs(u[1]-v[1])))==[1,2]
def ham(E,cells):
    adj={c:[] for c in cells}
    for e in E:
        u,v=tuple(e)
        if not cav(u,v) or u not in adj or v not in adj: return False
        adj[u].append(v);adj[v].append(u)
    if any(len(x)!=2 for x in adj.values()): return False
    s=next(iter(adj));p,c,n=None,s,0
    while True:
        a,b=adj[c]; p,c=c,(b if a==p else a); n+=1
        if c==s: break
    return n==len(adj)
def cells(a,b): return [(r,c) for r in range(a) for c in range(b)]
def sh(E,r,c): return {fs((x+r,y+c) for x,y in e) for e in E}
def fuse(A,B,a1,a2,b1,b2):
    ea,eb=fs((a1,a2)),fs((b1,b2))
    assert ea in A,('porta pai',a1,a2); assert eb in B,('porta filho',b1,b2)
    assert cav(a1,b1) and cav(a2,b2)
    return ((A|B)-{ea,eb})|{fs((a1,b1)),fs((a2,b2))}
@lru_cache(None)
def E(a,b):   # enchimento com right' e down'
    if a>=12:
        X,Y=E(a-6,b),E(6,b) ; o=a-6
        R=fuse(X,sh(Y,o,0),(o-2,1),(o-1,3),(o,0),(o+1,2))
    elif b>=12:
        o=b-6; X,Y=E(a,o),E(a,6)
        R=fuse(X,sh(Y,0,o),(1,o-2),(3,o-1),(0,o),(2,o+1))
    else:
        c=[tuple(x) for x in W[a,b]]; R={fs((c[i],c[(i+1)%len(c)])) for i in range(len(c))}
    assert ham(R,cells(a,b)) and fs({(1,b-2),(3,b-1)}) in R and fs({(a-2,1),(a-1,3)}) in R,(a,b)
    return fs(R)
def mir(E_,b): return {fs((r,b-1-c) for r,c in e) for e in E_}
@lru_cache(None)
def livre(h,L,s):
    o=subprocess.run([sys.argv[1],str(h),str(L),str(s)],capture_output=True,text=True).stdout.split()
    c=[divmod(int(x),L) for x in o]; return fs(fs((c[i],c[(i+1)%len(c)])) for i in range(len(c)))
def monta(n,h,L):
    K=(n-6)//h; J=(n-14)//L; assert K>=1 and J>=1
    t=n-K*h; z=n-6-J*L; assert 6<=t<h+6 and 8<=z<L+8 and z%2==0
    # topo: ladrilhos T_i nos cortes 0,6,6+L,...,6+JL,n
    cp=[0]+[6+j*L for j in range(J+1)]+[n]
    ci=[0]+[8+j*L for j in range(J+1)]+[n]
    G=set(E(t,6))
    for i in range(1,J+2):
        x=cp[i]; G=fuse(G,sh(E(t,cp[i+1]-x),0,x),(1,x-2),(3,x-1),(0,x),(2,x+1))
    nb=0
    for k in range(K):
        y=t+k*h; cut=cp if k%2==0 else ci
        def peca(i,mirr=False):
            nonlocal nb
            w=cut[i+1]-cut[i]
            if 1<=i<=J: nb+=1; assert w==L; P=livre(h,L,random.randint(1,12))
            else: P=E(h,w)
            return sh(mir(P,w) if mirr else P,y,cut[i])
        for j in range(J+1):             # cadeia j
            if k%2==0:                   # P_j = peca j+1, comeca em x=6+jL
                x=cp[j+1]; Q=peca(j+1)
                if k==0: G=fuse(G,Q,(y-2,x+1),(y-1,x+3),(y,x),(y+1,x+2))
                else:    G=fuse(G,Q,(y-2,x-1),(y-1,x+1),(y,x),(y+1,x+2))  # pai Q_{j-1} termina em x+2
            else:                        # Q_{j-1} = peca j, termina em e=8+jL; pai P_j comeca em x=e-2
                e=ci[j+1]; x=e-2; Q=peca(j)
                G=fuse(G,Q,(y-1,x),(y-2,x+2),(y+1,x-1),(y,x+1))
        if k%2==0:                       # A^k = peca 0, a esquerda de P_0 (canto superior esquerdo de P_0)
            x=6; G=fuse(G,peca(0),(y,x),(y+2,x+1),(y+1,x-2),(y+3,x-1))
        else:                            # Z^k = peca J+1, a direita de Q_{J-1} (canto superior direito), espelhada
            x=ci[J+1]; G=fuse(G,peca(J+1,True),(y,x-1),(y+2,x-2),(y+1,x+1),(y+3,x))
    assert nb==K*J and ham(G,cells(n,n)); return K,J
tot=0; random.seed(5)
for h,L in [(6,6),(6,8),(6,10),(7,6),(7,8),(7,10),(7,12),(8,6),(8,10),(9,8),(9,10),(10,10),(11,8),(13,6),(6,14)]:
    n0=max(L+14,h+6); n0+=n0%2
    for n in list(range(n0,n0+2*max(h,L)+4,2)): monta(n,h,L); tot+=1
    print(h,L,'n',n0,'..',n,'ok',flush=True)
for n in (74,80,146,150): print('7x60',n,monta(n,7,60)); tot+=1
for a in range(6,40):
    for b in range(6,40,2): E(a,b)
print('colagens',tot,'falhas 0; enchimentos E(a,b) a=6..39,b=6..38 ok')
