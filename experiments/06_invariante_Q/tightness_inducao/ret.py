import sys; import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib_passo import *
import signal
class TO(Exception): pass
def h(*a): raise TO
signal.signal(signal.SIGALRM,h)
M=24; faixa={}
for s in(3,5,6,7,8):
    for a in range(6,M+1):
        if a*s%2: continue
        if s==3 and a<10: continue
        signal.setitimer(signal.ITIMER_REAL,1.0)
        try:
            T=tour(box(0,a,0,s),random.Random(a),E((3,0),(1,1))); faixa[a,s]=ham(box(0,a,0,s),T)
        except TO: pass
        signal.setitimer(signal.ITIMER_REAL,0)
print("faixas com porta:",{s:[a for a in range(6,M+1) if faixa.get((a,s))] for s in(3,5,6,7,8)})
def passo(a,k,b):
    s=b-k; A,B=bulk(0,a,0,k),bulk(0,a,s,b)
    return s<k and (A|B)==bulk(0,a,0,b) and comps(verts(A)&verts(B),A&B)==1
ok={}
for a in range(6,M+1):
    for b in range(6,M+1):
        if a*b%2==0:
            ok[a,b]=[k for s in(3,5,6,7,8) for k in[b-s] if k>=6 and faixa.get((a,s)) and passo(a,k,b)]
base=[(a,b) for a in range(6,M+1) for b in range(a,M+1) if a*b%2==0 and not ok[a,b] and not ok[b,a]]
print("casos-base:",base)
