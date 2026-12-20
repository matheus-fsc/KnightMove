# Recalcula log2 B (B = prod_v (d_v!)^(1/d_v), Brégman–Minc) e log2(B/2) para os blocos da nota,
# e confere a comparação exata (2M)^lcm > B^lcm  <=>  M > B/2, com M dos *_rigor.json.
# (Os *_rigor.json gravam log2(B/2) no campo log2_bregman — revisão v1.2, tarefa 3.)
import math, json
D8=[(1,2),(2,1),(2,-1),(1,-2),(-1,-2),(-2,-1),(-2,1),(-1,2)]
def bregman(h,L):
    cont={}
    for r in range(h):
        for c in range(L):
            d=sum(1 for a,b in D8 if 0<=r+a<h and 0<=c+b<L); cont[d]=cont.get(d,0)+1
    lcm=1
    for d in cont: lcm=lcm*d//math.gcd(lcm,d)
    num=1
    for d,n in cont.items(): num*=math.factorial(d)**(n*lcm//d)
    return lcm,num
print("bloco | log2 B | log2(B/2) | log2 M | (2M)^lcm > B^lcm | campo log2_bregman do json")
for h,L in [(6,10),(6,14),(6,20),(6,30),(6,40),(6,60),(6,80),(6,100),(7,60)]:
    lcm,num=bregman(h,L); lb=math.log2(num)/lcm
    j=json.load(open(f'D{h}x{L}_rigor.json'))
    M=2**64
    for q in j['primos_crt']: M*=q
    for e in j['primos_extras']: M*=e['q']
    print(f"{h}x{L} | {lb:.4f} | {lb-1:.4f} | {math.log2(M):.1f} | {(2*M)**lcm>num} | {j['log2_bregman']:.4f}")
