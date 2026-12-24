import sys; import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib_passo import *

import time
rng=random.Random(1)
for b in((6,6),(8,6),(10,6)):
    t=time.time(); T=tour(box(0,b[0],0,b[1]),rng,E((3,0),(1,1))); print("bloco",b,ham(box(0,b[0],0,b[1]),T),round(time.time()-t,2),flush=True)
for n in range(16,42,2):
    m=n-6; L=box(0,n,0,n)-box(0,m,0,m); TL,q=tourL(n,rng)
    a,b,x,y=(0,m-1),(2,m-2),(1,m+1),(3,m)
    print(n,"L ok",ham(L,TL) and q in TL and adj(a,x) and adj(b,y),flush=True)
