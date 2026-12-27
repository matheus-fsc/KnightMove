# Runner do kernel knight-grau-6xl (exp. 28). As fontes chegam embutidas pelo notebook (FONTES: nome -> (b64, sha256)).
# Ambiente: WRK (/kaggle/working), INP (/kaggle/input), PRAZO_H (11.3), HMAX "R,M" para ensaio local (padrão 6,400000)
# Retomada: se INP tiver termos.txt e ck.bin de uma sessão anterior, continua dali.
import os, sys, time, glob, shutil, hashlib, subprocess, base64
WRK = os.environ.get('WRK', '/kaggle/working'); INP = os.environ.get('INP', '/kaggle/input')
PRAZO = float(os.environ.get('PRAZO_H', '11.3')) * 3600; R, M = map(int, os.environ.get('HMAX', '6,400000').split(','))
T0 = time.time(); os.makedirs(WRK, exist_ok=True); os.chdir(WRK); LOG = open('log.txt', 'a')
def log(*a):
    s = time.strftime('%Y-%m-%d %H:%M:%S') + f' [{(time.time()-T0)/3600:.2f} h] ' + ' '.join(map(str, a))
    print(s, flush=True); LOG.write(s + '\n'); LOG.flush()
def sh(cmd, env=None):
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True, env={**os.environ, **(env or {})})
    log('$', cmd); [log('  ' + l) for l in (r.stdout + r.stderr).strip().splitlines()[-9:]]
    assert r.returncode == 0, f'{cmd}: saiu com {r.returncode}'
    return r.stdout
for c in ['nproc', 'free -g', "lscpu | grep -E 'Model name|Thread|L3'", 'gcc --version | head -1']: sh(c)
for nome, (b64, sha) in FONTES.items():
    d = base64.b64decode(b64); assert hashlib.sha256(d).hexdigest() == sha, nome; open(nome, 'wb').write(d); log(nome, sha)
os.environ['PRIMOS'] = ','.join(open('primos.txt').read().split()[:4]); os.environ['OMP_NUM_THREADS'] = str(os.cpu_count())
sh('gcc -O3 -march=native -fopenmp -w -o onda onda.c -lm'); sh('gcc -O3 -march=native -fopenmp -w -o bm62 bm62.c')

# --- controles com o mesmo binário ---
for r, m, k, grau in [(3, 6000, 45, 42), (5, 20000, 8213, 8212)]:
    sh(f'./onda {r} {m} ctl{r}.txt'); s = sh(f'./bm62 ctl{r}.txt ctlQ{r} 0')
    f = [l for l in s.splitlines() if l.startswith('FINAL')]
    assert len(f) == 4 and all(f' k={k} grau_C={grau} coef_impares_nao_nulos=0 ' in l for l in f), f'controle {r}xL falhou'
    log(f'controle {r}xL ok: grau {grau} em x = {grau//2} em x^2')
for f in glob.glob('ctl*'): os.remove(f)

# --- tempo por coluna antes de rodar tudo ---
s = sh(f'./onda {R} 300 tempo.txt'); tc = float([l for l in s.splitlines() if l.startswith('# L=300')][0].split()[2]); os.remove('tempo.txt')
prev = (2 * 60000 + 2000) * tc / 3600
log(f'tempo por coluna {tc:.5f} s; previsão para 2k+2000 colunas com k = 60 mil: {prev:.2f} h')
if prev > 2 * 11.3: log('PARADO: passa de 2 sessões'); sys.exit(0)

# --- varredura + BM ao mesmo tempo ---
for a in ('termos.txt', 'ck.bin'):
    v = glob.glob(os.path.join(INP, '**', a), recursive=True)
    if v and not os.path.exists(a): shutil.copyfile(v[0], a); log('retomada:', v[0])
for a in ('termos.txt.PARE', 'FIM_TERMOS'):
    if os.path.exists(a): os.remove(a)
env = {**os.environ, 'PRAZO_S': str(PRAZO - (time.time() - T0))}
open('onda.log', 'a').close(); pos0 = len(open('onda.log').read())
o = subprocess.Popen(['./onda', str(R), str(M), 'termos.txt', 'ck.bin'], stdout=open('onda.log', 'a'), stderr=subprocess.STDOUT, env=env)
while o.poll() is None and '# L=' not in open('onda.log').read()[pos0:]: time.sleep(1)   # na retomada, onda ajusta o termos.txt antes
b = subprocess.Popen(['./bm62', 'termos.txt', 'Q', '1'], stdout=open('bm.log', 'w'), stderr=subprocess.STDOUT)
ult = time.time()
while o.poll() is None:
    time.sleep(5)
    if b.poll() not in (None, 0): log('bm62 caiu com', b.returncode); break
    if time.time() - ult > 600: ult = time.time(); log(open('onda.log').read().splitlines()[-1], '|', (open('bm.log').read().splitlines() or ['-'])[-1])
rc = o.wait(); open('FIM_TERMOS', 'w').close(); rb = b.wait(); log('onda saiu com', rc, 'bm62 com', rb)
sh('tail -n 8 bm.log'); sh('tail -n 2 onda.log'); sh('sha256sum termos.txt Q.*.txt; wc -l termos.txt; ls -la')
for a in ('onda', 'bm62', 'FIM_TERMOS'): os.remove(a)
if os.environ.get('TUDO'): log('EXTENSAO', 'completa' if sum(1 for _ in open('termos.txt')) >= M else 'INCOMPLETA'); sys.exit(0)
log('ESTAVEL' if os.path.exists('termos.txt.PARE') else 'INCOMPLETO: anexar a saída como entrada e rodar de novo')
