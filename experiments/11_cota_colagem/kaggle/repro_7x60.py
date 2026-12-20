# repro_7x60.py — reprodução independente de D(7x60) num notebook do Kaggle (31 GB, 4 núcleos, sem swap, 12 h).
# Roda tmE no modo simples e módulo os 10 primos (8 do crt.py + 2 extras), JOBS de cada vez, grava cada
# resíduo em OUT/<primo>.json assim que termina e RETOMA se a sessão cair (lê OUT e /kaggle/input/**).
# Para antes do limite de 12 h (PRAZO_H) e sai normalmente, para o Kaggle salvar a saída.
# No fim: CRT com os 8 primos, confere os 2 extras, mod 2^64, Brégman (2M)^24 > B^24 e o SHA-256 de D.
import subprocess, os, sys, json, glob, time, math, hashlib
from concurrent.futures import ThreadPoolExecutor
H, L = 7, 60
JOBS = int(os.environ.get('JOBS', '3')); PRAZO_H = float(os.environ.get('PRAZO_H', '11.3'))
OUT = os.environ.get('OUT', '/kaggle/working/res_7x60'); os.makedirs(OUT, exist_ok=True)
PRIMOS_CRT = [4611686018427387847, 4611686018427387817, 4611686018427387787, 4611686018427387761,
              4611686018427387751, 4611686018427387737, 4611686018427387733, 4611686018427387709]
PRIMOS_EXTRA = [4611686018427387701, 4611686018427387631]
SHA_D = '0c6104d22f161a47188db5f6b9071e428d130b39766605a0219c9c8d71ee5a70'
k = L // 2
PORTAS = [1, 0, 3, 1, 2, L - 2, 4, L - 1, 0, k - 1, 1, k + 1, H - 2, k, H - 1, k + 2]
ARGS = ['./tmE', str(H), str(L)] + list(map(str, PORTAS))
t_ini = time.time(); procs = {}

def feitos():
    d = {}
    for f in glob.glob(os.path.join(OUT, '*.json')) + glob.glob('/kaggle/input/**/res_7x60/*.json', recursive=True):
        j = json.load(open(f)); d[j['p']] = j
    return d

def roda(p):
    if time.time() - t_ini > PRAZO_H * 3600 - 600: return None   # não começa perto do prazo
    env = dict(os.environ); env.pop('PMOD', None)
    if p: env['PMOD'] = str(p)
    t = time.time()
    pr = subprocess.Popen(ARGS, stdout=subprocess.PIPE, text=True, env=env); procs[p] = pr
    out, _ = pr.communicate(); procs.pop(p, None)
    if pr.returncode != 0: print(f'p={p}: tmE saiu com {pr.returncode}', flush=True); return None
    lin = [l.split() for l in out.splitlines() if len(l.split()) > 3 and l.split()[1] == str(L)][0]
    j = dict(p=p, residuo=int(lin[3]), logD=float(lin[2]), seg=round(time.time() - t))
    json.dump(j, open(os.path.join(OUT, f'{p}.json'), 'w'))
    print(f'p={p}: residuo={j["residuo"]} ({j["seg"]} s, total {(time.time()-t_ini)/3600:.2f} h)', flush=True)
    return j

def vigia():   # mata o que estiver rodando no prazo, para a sessão terminar a tempo de salvar
    while True:
        time.sleep(60)
        if time.time() - t_ini > PRAZO_H * 3600:
            for pr in list(procs.values()): pr.kill()
            return

import threading; threading.Thread(target=vigia, daemon=True).start()
ja = feitos(); todos = [0] + PRIMOS_CRT + PRIMOS_EXTRA
falta = [p for p in todos if p not in ja]
print(f'já feitos: {len(ja)}; faltam {len(falta)}: {falta}', flush=True)
with ThreadPoolExecutor(JOBS) as ex: list(ex.map(roda, falta))
ja = feitos()
if any(p not in ja for p in todos):
    print('INCOMPLETO: rode de novo com a saída desta versão como entrada (Add Input > esta notebook).'); sys.exit(0)
for p in todos:   # cópia local de tudo o que veio de /kaggle/input
    json.dump(ja[p], open(os.path.join(OUT, f'{p}.json'), 'w'))
X, M0 = 0, 1
for p in PRIMOS_CRT:
    r = ja[p]['residuo']; X += M0 * (((r - X) * pow(M0, -1, p)) % p); M0 *= p
D8 = [(1, 2), (2, 1), (2, -1), (1, -2), (-1, -2), (-2, -1), (-2, 1), (-1, 2)]
cont = {}
for r in range(H):
    for c in range(L):
        d = sum(1 for a, b in D8 if 0 <= r + a < H and 0 <= c + b < L); cont[d] = cont.get(d, 0) + 1
lcm = 1
for d in cont: lcm = lcm * d // math.gcd(lcm, d)
num = 1
for d, n in cont.items(): num *= math.factorial(d) ** (n * lcm // d)
M = 2**64 * M0
for q in PRIMOS_EXTRA: M *= q
ok_extra = all(X % q == ja[q]['residuo'] for q in PRIMOS_EXTRA)
ok_64 = X % 2**64 == ja[0]['residuo']
ok_breg = (2 * M) ** lcm > num and X < M0
sha = hashlib.sha256(str(X).encode()).hexdigest()
res = dict(D=str(X), digitos=len(str(X)), extras_conferem=ok_extra, confere_mod64=ok_64, bregman_coberto=ok_breg,
           log2_M=math.log2(M), log2_B=math.log2(num) / lcm, sha256=sha, sha_igual_nota=(sha == SHA_D),
           erro_log=abs(math.log(X) - ja[0]['logD']))
json.dump(res, open('/kaggle/working/D7x60_kaggle.json', 'w'), indent=1)
print(json.dumps(res, indent=1))
print('REPRODUZIDO' if all([ok_extra, ok_64, ok_breg, sha == SHA_D]) else 'NAO CONFERE')
