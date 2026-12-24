import itertools,time,collections
n=6;V=n*n;M=[(1,2),(2,1),(-1,2),(-2,1),(1,-2),(2,-1),(-1,-2),(-2,-1)]
adj=[[] for _ in range(V)]
for r in range(n):
 for c in range(n):
  for dr,dc in M:
   a,b=r+dr,c+dc
   if 0<=a<n and 0<=b<n: adj[r*n+c].append(a*n+b)
E={};
for u in range(V):
 for w in adj[u]:
  if u<w: E[(u,w)]=len(E)
eid=lambda u,w:E[(min(u,w),max(u,w))]
# enumerar 2-fatores: vertice a vertice, escolhe arestas para vizinhos posteriores
deg=[0]*V;cur=[];F=[]
def rec(v):
 if v==V: F.append(sum(1<<eid(*e) for e in cur));return
 need=2-deg[v]
 if need<0:return
 later=[w for w in adj[v] if w>v and deg[w]<2]
 for ch in itertools.combinations(later,need):
  for w in ch: deg[w]+=1;cur.append((v,w))
  ok=all(deg[u]==2 or sum(1 for x in adj[u] if x>v)>=2-deg[u] for u in range(v+1,min(V,v+n*2+3)))
  if ok: rec(v+1)
  for w in ch: deg[w]-=1;cur.pop()
t=time.time();rec(0);print('2-fatores 6x6:',len(F),f'{time.time()-t:.1f}s')
idx={f:i for i,f in enumerate(F)}
def ciclos(k):
 S=set()
 for s in range(V):
  def dfs(p):
   if len(p)==k:
    if p[0] in adj[p[-1]]:
     c=frozenset(eid(p[i],p[(i+1)%k]) for i in range(k))
     if len(c)==k:S.add(c)
    return
   for w in adj[p[-1]]:
    if w>s and w not in p: dfs(p+[w])
  dfs([s])
 out=[]
 for c in S:
  m=sum(1<<e for e in c); L=sorted(c); out.append((m,c))
 return out
C4=ciclos(4);C6=ciclos(6);print('4-ciclos',len(C4),'6-ciclos',len(C6))
def eh_tour(f):
 es=[e for e,i in E.items() if f>>i&1];a=collections.defaultdict(list)
 for u,w in es:a[u].append(w);a[w].append(u)
 seen={0};st=[0]
 while st:
  x=st.pop()
  for y in a[x]:
   if y not in seen:seen.add(y);st.append(y)
 return len(seen)==V
tour=[eh_tour(f) for f in F];print('tours entre eles:',sum(tour))
def comps(nos,movs):
 p={i:i for i in nos}
 def fd(x):
  while p[x]!=x:p[x]=p[p[x]];x=p[x]
  return x
 grau=collections.Counter()
 for i in nos:
  f=F[i]
  for m,c in movs:
   # alternante: metade das arestas do ciclo em f, e f^m continua 2-fator (sempre, se alternar em cada vertice)
   g=f^m
   j=idx.get(g)
   if j is not None and j in p and j!=i:
    grau[i]+=1; a,b=fd(i),fd(j)
    if a!=b:p[a]=b
 r=collections.Counter(fd(i) for i in nos)
 g=[grau[i] for i in nos]
 return len(r),max(r.values()),sum(g)/len(g),sum(1 for x in g if x==0)
todos=list(range(len(F)));ts=[i for i in todos if tour[i]]
for nome,movs in (('losangos',C4),('losangos+hexagonos',C4+C6)):
 print(f'{nome}: 2-fatores -> comps,maior,grau medio,isolados =',comps(todos,movs),'| tours ->',comps(ts,movs))

# invariante linear? classes de coset de span(losangos)
piv={}
def red(x):
 while x:
  h=x.bit_length()
  if h in piv:x^=piv[h]
  else:return x
 return 0
for m,c in C4:
 x=red(m)
 if x:piv[x.bit_length()]=x
print('dim span(losangos) =',len(piv))
def canon(x):
 for h in sorted(piv,reverse=True):
  if x>>(h-1)&1: x^=piv[h]
 return x
cos=collections.Counter(canon(f) for f in F); cost=collections.Counter(canon(F[i]) for i in ts)
print('cosets ocupados: 2-fatores',len(cos),'| tours',len(cost))

# beta1 e checagem
print('beta1 =',len(E)-V+1)
# por componente (losangos), quantos cosets
p=list(range(len(F)))
def fd(x):
 while p[x]!=x:p[x]=p[p[x]];x=p[x]
 return x
for i,f in enumerate(F):
 for m,c in C4:
  j=idx.get(f^m)
  if j is not None: p[fd(i)]=fd(j)
comp_cos=collections.defaultdict(set)
for i,f in enumerate(F): comp_cos[canon(f)].add(fd(i))
print('componentes de losangos por coset (2-fatores):',sorted(len(v) for v in comp_cos.values()))
