# Torna rigorosa a reconstrução de D(6xL) sem depender do log em ponto flutuante (revisão, item A).
# Fatos usados:
#  (1) crt.py reconstruiu X em [0, M0), M0 = prod dos k primeiros primos de primos.txt, com X ≡ D (mod M0),
#      e conferiu X ≡ D (mod 2^64) contra a rodada simples (confere_mod64 no JSON / passo4_h6.log).
#  (2) Aqui rodamos o tmE módulo primos EXTRAS q (distintos dos já usados) e conferimos X ≡ D (mod q).
#  Logo X ≡ D (mod M), M = 2^64 · M0 · prod(q). Se M > B >= D (B = cota de Brégman–Minc, comparada
#  com inteiros) e X < M, então X = D.
# Brégman–Minc: 2·D <= 2·N(6xL) <= perm(A) <= prod_v (d_v!)^(1/d_v).
# uso: python3 -I extende_rigor.py L [L ...]      (altura 6; para outra altura: H=7 python3 -I extende_rigor.py 60)
import subprocess, sys, math, json, os, time

def eh_primo(n):
    peq = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37]
    for p in peq:
        if n % p == 0: return n == p
    d, s = n - 1, 0
    while d % 2 == 0: d //= 2; s += 1
    for a in peq:
        x = pow(a, d, n)
        if x in (1, n - 1): continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1: break
        else: return False
    return True

base = [int(x) for x in open('primos.txt')]
assert all(eh_primo(p) for p in base) and len(set(base)) == len(base)
def primo_idx(i):                     # i-ésimo primo da lista: primos.txt e, depois, os seguintes abaixo
    lst = list(base); p = lst[-1]
    while len(lst) <= i:
        p -= 1
        while not eh_primo(p): p -= 1
        lst.append(p)
    return lst[i]

D8 = [(1, 2), (2, 1), (2, -1), (1, -2), (-1, -2), (-2, -1), (-2, 1), (-1, 2)]
def bregman(h, L):                    # devolve (lcm, num) com prod_v (d_v!)^(1/d_v) = num^(1/lcm)
    cont = {}
    for r in range(h):
        for c in range(L):
            d = sum(1 for a, b in D8 if 0 <= r + a < h and 0 <= c + b < L)
            cont[d] = cont.get(d, 0) + 1
    lcm = 1
    for d in cont: lcm = lcm * d // math.gcd(lcm, d)
    num = 1
    for d, n_d in cont.items(): num *= math.factorial(d) ** (n_d * lcm // d)
    return lcm, num

h = int(os.environ.get('H', '6'))
for L in map(int, sys.argv[1:]):
    j = json.load(open(f'D{h}x{L}_exato.json')); X = int(j['D']); k = j['primos']
    assert j['confere_mod64'] is True
    M0 = math.prod(base[:k]); assert 0 <= X < M0
    lcm, num = bregman(h, L)
    M, extras, i = 2**64 * M0, [], k
    while (2 * M) ** lcm <= num:       # D <= num^(1/lcm)/2 < M  <=>  (2M)^lcm > num
        q = primo_idx(i); i += 1; extras.append(q); M *= q
    kap = L // 2
    portas = [1, 0, 3, 1, 2, L - 2, 4, L - 1, 0, kap - 1, 1, kap + 1, h - 2, kap, h - 1, kap + 2]
    def roda(q):
        t = time.time()
        out = subprocess.run(['./tmE', str(h), str(L)] + list(map(str, portas)), capture_output=True,
                             text=True, env={'PMOD': str(q)}, check=True).stdout
        r = int([l.split() for l in out.splitlines() if l.split()[1] == str(L)][0][3])
        x = dict(q=q, residuo_tmE=r, X_mod_q=X % q, confere=(r == X % q), seg=round(time.time() - t))
        print(f"L={L} q={q}: tmE={r} X mod q={X % q} confere={r == X % q} ({x['seg']}s)", flush=True)
        return x
    from concurrent.futures import ThreadPoolExecutor   # JOBS=2: primos extras em paralelo (padrão 1)
    with ThreadPoolExecutor(int(os.environ.get('JOBS', '1'))) as ex:
        res = list(ex.map(roda, extras))
    ok = all(x['confere'] for x in res) and (2 * M) ** lcm > num and X < M
    print(f"L={L}: log2 Brégman = {math.log2(num) / lcm - 1:.1f}, log2 M = {math.log2(M):.1f} "
          f"(2^64 · {k} primos do crt.py · {len(extras)} extras) -> X = D RIGOROSO: {ok}", flush=True)
    json.dump(dict(h=h, L=L, D=str(X), primos_crt=base[:k], primos_extras=res, log2_bregman=math.log2(num) / lcm - 1,
                   log2_M=math.log2(M), bregman_coberto=(2 * M) ** lcm > num, rigoroso=ok),
              open(f'D{h}x{L}_rigor.json', 'w'), indent=1)
    if not ok: sys.exit(f"FALHA em L={L}")
