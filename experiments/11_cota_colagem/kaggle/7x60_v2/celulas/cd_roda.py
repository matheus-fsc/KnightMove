# (c) modo simples (ln D e D mod 2^64) -> simples.txt   (d) os primos, JOBS de cada vez -> residuos/p_<primo>.txt
# Retoma: pula o que já tem saída em WRK ou em qualquer dataset de entrada (saída de uma sessão anterior).
import math, threading
from concurrent.futures import ThreadPoolExecutor
k = L // 2
PORTAS = [1, 0, 3, 1, 2, L - 2, 4, L - 1, 0, k - 1, 1, k + 1, H - 2, k, H - 1, k + 2]   # = crt.py / crt_rig.py
ARGS = [os.path.join(BIN, 'tmE'), str(H), str(L)] + list(map(str, PORTAS))
RES = os.path.join(WRK, 'residuos'); os.makedirs(RES, exist_ok=True)
ref = json.load(open(os.path.join(DS, f'D{H}x{L}_exato.json')))
pr_txt = [int(x) for x in open(os.path.join(DS, 'primos.txt'))]
src = open(os.path.join(DS, 'crt_rig.py')).read()          # lista de primos do crt_rig.py, com o código dele
g = {'__name__': 'x'}; sys_argv = sys.argv; sys.argv = ['crt_rig.py', str(H), str(L)]
exec(src[:src.index('print(f"{h}x{L}: cota')], g); sys.argv = sys_argv
PRIMOS = sorted(set(pr_txt[:int(ref['primos'])]) | set(g['primos']), key=pr_txt.index)
if (H, L) == (7, 60):
    assert PRIMOS == [int(x) for x in open(os.path.join(DS, 'primos_10.txt'))], 'lista de primos inesperada'
TAREFAS = [0] + PRIMOS                                     # 0 = modo simples
LOTES = {'1': TAREFAS[:6], '2': TAREFAS, 'tudo': TAREFAS}   # o lote 2 pega também o que sobrou do 1
nome = lambda p: 'simples.txt' if p == 0 else f'residuos/p_{p}.txt'
def anterior(p):
    for f in [os.path.join(WRK, nome(p))] + glob.glob(os.path.join(INP, '**', nome(p)), recursive=True):
        if os.path.exists(f): return f
t_ini = time.time(); procs = {}; duracoes = []
EST_PRIMO_H = float(os.environ.get('EST_PRIMO_H', '3.6'))   # estimativa inicial por primo no Kaggle (LEIAME)
def roda(p):
    est = (max(duracoes) if duracoes else EST_PRIMO_H * 3600) * (1.7 if p == 0 else 1.0)   # simples ≈ 1,6× um primo
    if time.time() - t_ini + est > PRAZO_H * 3600:
        log(f'p={p}: não começa (não termina antes do prazo; estimativa {est/3600:.1f} h)'); return
    env = dict(os.environ); env.pop('PMOD', None)
    if p: env['PMOD'] = str(p)
    t = time.time(); pr = subprocess.Popen(ARGS, stdout=subprocess.PIPE, text=True, env=env); procs[p] = pr
    out, _ = pr.communicate(); procs.pop(p, None)
    if pr.returncode != 0: log(f'p={p}: tmE saiu com {pr.returncode} após {time.time()-t:.0f} s'); return
    lin = [l.split() for l in out.splitlines() if l.split()[1] == str(L)][0]
    open(os.path.join(WRK, nome(p)), 'w').write(out)        # saída COMPLETA do tmE (o shim da etapa e a reusa)
    if p: duracoes.append(time.time() - t)
    log(f'p={p}: resíduo={lin[3]} ln D={lin[2]}  tempo {time.time()-t:.0f} s  (sessão {(time.time()-t_ini)/3600:.2f} h)')
def vigia():
    while True:
        time.sleep(60)
        if time.time() - t_ini > PRAZO_H * 3600:
            for pr in list(procs.values()): pr.kill()
            return
threading.Thread(target=vigia, daemon=True).start()
for p in TAREFAS:                                           # traz para WRK o que veio de sessões anteriores
    f = anterior(p)
    if f and f != os.path.join(WRK, nome(p)): open(os.path.join(WRK, nome(p)), 'w').write(open(f).read())
falta = [p for p in LOTES[LOTE] if not anterior(p)]
log(f'lote {LOTE}: {len(LOTES[LOTE])} tarefas, faltam {len(falta)}: {falta}')
with ThreadPoolExecutor(JOBS) as ex: list(ex.map(roda, falta))
log('ainda faltam (todas as tarefas):', [p for p in TAREFAS if not anterior(p)])
