import sys
from collections import defaultdict
from construcao import constroi
from moldura import fusoes
n,h,L=map(int,sys.argv[1:4])
R,bl=constroi(n,h,L)
F=fusoes(R)
adj=defaultdict(set)
for f in F: adj[f[0]].add(f[1]); adj[f[1]].add(f[0])
comp=[-1]*len(R); c=0
for s in range(len(R)):
    if comp[s]>=0: continue
    st=[s]; comp[s]=c
    while st:
        x=st.pop()
        for y in adj[x]:
            if comp[y]<0: comp[y]=c; st.append(y)
    c+=1
print('componentes',c)
for k in range(c):
    m=[R[i] for i in range(len(R)) if comp[i]==k]
    print(k,len(m),m[:8])
