import sys; import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib_passo import *
rng=random.Random(1)
# ponta a ponta da colagem: 6x6 dentro de 12x12
n,m=12,6; L=box(0,12,0,12)-box(0,6,0,6); TL,q=tourL(12,rng)
S={E((0,5),(2,4)),q,E((0,5),(1,7)),E((2,4),(3,6))}
V=box(0,6,0,6); ts=[tour(V,random.Random(i)) for i in range(400)]
gl=[t^TL^S for t in ts]; full=box(0,12,0,12)
idx={e:i for i,e in enumerate(edges(full))}
print("colados hamiltonianos",all(ham(full,g) for g in gl),"diferencas preservadas",all(gl[0]^g==ts[0]^t for g,t in zip(gl,ts)))
print("rank diferencas",rank([gl[0]^g for g in gl],idx),"dim Z_bulk(6)=41")
