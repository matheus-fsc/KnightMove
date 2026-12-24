import sys; import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from lib_passo import *

for n in range(16,42,2):
    m=n-6
    A,B,C,D=bulk(0,m,0,m),bulk(0,m,6,n),bulk(6,n,0,m),bulk(6,n,6,n)
    vA,vB,vC,vD=map(verts,(A,B,C,D))
    print(n,"cobre",(A|B|C|D)==bulk(0,n,0,n),"comps",comps(vA&vB,A&B),comps(vC&vD,C&D),comps((vA|vB)&(vC|vD),(A|B)&(C|D)),flush=True)
