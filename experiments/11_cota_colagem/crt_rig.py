# Contagem EXATA e RIGOROSA de D(h x L) (ciclos hamiltonianos do bloco h x L com as 4 portas).
# Diferença para o crt.py: a escolha do número de primos NÃO depende do log em ponto flutuante.
#  - Cota superior provada (Brégman–Minc): 2·D <= perm(A) <= prod_v (d_v!)^(1/d_v),
#    porque cada ciclo hamiltoniano não direcionado dá 2 permutações σ com σ(v) ~ v.
#  - Reconstrução pelo teorema chinês dos restos sobre M = 2^64 · prod(p_j), usando o resíduo mod 2^64
#    da rodada simples (os p_j são ímpares, então os módulos são coprimos).
#  - Exige, com inteiros, M > B, em que B é um inteiro >= a cota de Brégman. Daí 0 <= D < M e o
#    representante em [0, M) é o próprio D.
# uso: python3 crt_rig.py h L [jobs]
import subprocess, sys, math, json, time
from fractions import Fraction
from concurrent.futures import ThreadPoolExecutor

h, L = int(sys.argv[1]), int(sys.argv[2])
jobs = int(sys.argv[3]) if len(sys.argv) > 3 else 1
k = L // 2
portas = [1, 0, 3, 1,  2, L - 2, 4, L - 1,  0, k - 1, 1, k + 1,  h - 2, k, h - 1, k + 2]
args = ['./tmE', str(h), str(L)] + list(map(str, portas))

# --- cota de Brégman, como inteiro B >= prod (d!)^(1/d) / 2, calculada sem ponto flutuante ----------
D8 = [(1, 2), (2, 1), (2, -1), (1, -2), (-1, -2), (-2, -1), (-2, 1), (-1, 2)]
cont = {}
for r in range(h):
    for c in range(L):
        d = sum(1 for dr, dc in D8 if 0 <= r + dr < h and 0 <= c + dc < L)
        cont[d] = cont.get(d, 0) + 1
# prod_v (d_v!)^(1/d_v) = prod_d (d!)^(n_d/d). Usamos B tal que B^lcm >= prod_d (d!)^(n_d*lcm/d) e
# depois dividimos por 2. Para evitar raízes, comparamos potências: M^lcm > prod_d (d!)^(n_d*lcm/d) / 2^lcm.
lcm = 1
for d in cont:
    lcm = lcm * d // math.gcd(lcm, d)
num = 1
for d, n_d in cont.items():
    num *= math.factorial(d) ** (n_d * lcm // d)
# condição a verificar: (2*M)^lcm > num   <=>   M > num^(1/lcm) / 2  >= D
bits_breg = (math.log2(num) / lcm) - 1

def eh_primo(n):  # Miller–Rabin determinístico para n < 3,3·10^24 (bases = 12 primeiros primos)
    if n < 2: return False
    pequenos = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37]
    for p in pequenos:
        if n % p == 0: return n == p
    d, s = n - 1, 0
    while d % 2 == 0: d //= 2; s += 1
    for a in pequenos:
        x = pow(a, d, n)
        if x in (1, n - 1): continue
        for _ in range(s - 1):
            x = pow(x, 2, n)
            if x == n - 1: break
        else:
            return False
    return True

primos, p = [], 2**62
def proximo():
    global p
    p -= 1
    while not eh_primo(p): p -= 1
    return p

M = 2**64
while (2 * M) ** lcm <= num:      # adiciona primos até cobrir a cota de Brégman, com inteiros
    q = proximo(); primos.append(q); M *= q
print(f"{h}x{L}: cota de Brégman log2 D < {bits_breg:.1f}; usando 2^64 e {len(primos)} primos "
      f"(log2 M = {math.log2(M):.1f})", flush=True)

def roda(pp):
    env = {'PMOD': str(pp)} if pp else {}
    t = time.time()
    out = subprocess.run(args, capture_output=True, text=True, env=env, check=True).stdout
    lin = [l.split() for l in out.splitlines() if l.split()[1] == str(L)][0]
    return pp, int(lin[3]), float(lin[2]), time.time() - t

_, r64, logD, _ = roda(0)
with ThreadPoolExecutor(jobs) as ex:
    res = list(ex.map(roda, primos))
X, Mx = r64 % 2**64, 2**64
for q, r, _, _ in res:
    t = ((r - X) * pow(Mx, -1, q)) % q
    X += Mx * t; Mx *= q
assert Mx == M and 0 <= X < M
erro_log = abs(math.log(X) - logD) if X > 0 else float('inf')
c = math.exp(math.log(X) / (h * L))
print(f"D = {X}")
print(f"dígitos {len(str(X))}, bits {X.bit_length()} | (2M)^lcm > num (Brégman coberto): {(2*M)**lcm > num}")
print(f"conferência extra (não usada na prova): |ln D − log flutuante| = {erro_log:.2e} | c ≈ {c:.6f}")
json.dump(dict(h=h, L=L, D=str(X), bits=X.bit_length(), primos=primos, cota_bregman_bits=bits_breg,
               log2M=math.log2(M), bregman_coberto=(2*M)**lcm > num, erro_log=erro_log),
          open(f'D{h}x{L}_rigoroso.json', 'w'), indent=1)
if erro_log > 1e-6:
    sys.exit("ATENÇÃO: discrepância com o log flutuante — investigar antes de usar")
