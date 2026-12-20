# Contagem EXATA de D(h x L): ciclos hamiltonianos do cavalo no bloco h x L que contêm as 4 portas.
# Roda ./tmE uma vez em ponto flutuante (para estimar o tamanho) e depois módulo primos de 62 bits;
# reconstrói pelo teorema chinês dos restos e confere com a contagem mod 2^64 e com o log flutuante.
# uso: python3 crt.py h L [jobs]
import subprocess, sys, math, json, time
from concurrent.futures import ThreadPoolExecutor

h, L = int(sys.argv[1]), int(sys.argv[2])
jobs = int(sys.argv[3]) if len(sys.argv) > 3 else 1
k = L // 2
# portas (linha, coluna) no bloco: esquerda, direita, cima, baixo
portas = [1, 0, 3, 1,
          2, L - 2, 4, L - 1,
          0, k - 1, 1, k + 1,
          h - 2, k, h - 1, k + 2]
args = ['./tmE', str(h), str(L)] + list(map(str, portas))
primos = [int(x) for x in open('primos.txt')]

def roda(p):
    env = {'PMOD': str(p)} if p else {}
    t = time.time()
    out = subprocess.run(args, capture_output=True, text=True, env=env, check=True).stdout
    lin = [l.split() for l in out.splitlines() if l.split()[1] == str(L)][0]
    return p, int(lin[3]), float(lin[2]), time.time() - t

# 1) rodada sem módulo: log flutuante e contagem mod 2^64
_, mod64, logD, t0 = roda(0)
bits = logD / math.log(2)
nprim = math.ceil((bits + 64) / 61)          # folga de 64 bits
if nprim > len(primos):
    sys.exit(f"precisa de {nprim} primos, só há {len(primos)} em primos.txt")
print(f"{h}x{L}: ln D ≈ {logD:.6f} (≈ {bits:.0f} bits) -> {nprim} primos; 1 rodada levou {t0:.0f}s", flush=True)

# 2) rodadas modulares
with ThreadPoolExecutor(jobs) as ex:
    res = list(ex.map(roda, primos[:nprim]))
X, M = 0, 1
for p, r, _, _ in res:
    t = ((r - X) * pow(M, -1, p)) % p
    X += M * t
    M *= p

ok64 = X % 2**64 == mod64
dlog = abs(math.log(X) - logD) if X > 0 else float('inf')
c = math.exp(math.log(X) / (h * L))
print(f"D = {X}")
print(f"dígitos {len(str(X))}, bits {X.bit_length()}, folga do produto dos primos {M.bit_length() - X.bit_length()} bits")
print(f"confere mod 2^64: {ok64} | |ln D − log flutuante| = {dlog:.2e}")
print(f"cota por casa c ≥ D^(1/(hL)) = {c:.6f}")
json.dump(dict(h=h, L=L, D=str(X), bits=X.bit_length(), confere_mod64=ok64, erro_log=dlog,
               cota_por_casa=c, primos=nprim), open(f'D{h}x{L}_exato.json', 'w'), indent=1)
if not ok64 or dlog > 1e-6:
    sys.exit("FALHA NA CONFERÊNCIA: não use este número")
