# (a) Confere os hashes do dataset e registra a máquina. PARA se algum hash não bater.
import os, glob, hashlib, subprocess, sys, json, time
H, L = int(os.environ.get('H', '7')), int(os.environ.get('L', '60'))
LOTE = os.environ.get('LOTE', '1')          # '1' = modo simples + primos 1-5; '2' = primos 6-10; 'tudo'
JOBS = int(os.environ.get('JOBS', '3')); PRAZO_H = float(os.environ.get('PRAZO_H', '11.3'))
INP = os.environ.get('KAGGLE_INPUT', '/kaggle/input'); WRK = os.environ.get('KAGGLE_WORK', '/kaggle/working')
ESPERADO = """96ae0bcc557f6e5905fce7d61cc985bdef68c182472f0bd89d72e14ee16dc7e8  crt.py
f0024cefc495e09b55deca63258c6c74d8067cd676fd68d29bedafd61de2bc8e  crt_rig.py
aeaf02c344b461fa43fc73bfa19e575925f136dc8f97923ec971a879a91f66a1  D6x10_exato.json
53da542a077fc6917276a71152ade2043bc7c88a674a947c3826b45e176c9df9  D6x10_rigor.json
b9c2e68d026e060b7a014d091272d3c72626ababa6386883f8cf14891edc8b33  D7x60_exato.json
ef4a6ec6d9275f670ed4b0deb9d0fe1c6a6be5e4fd64d333bcbd709391dc0c7a  D7x60_rigor.json
60447d7a4d137200be011fac39cda5bcade4ebc17d79235774762cda0719fdf1  primos_10.txt
6198cb5611f9dfc7188b4d40610ff3dd048a3c074aff04aa748b7ec821e5d578  primos.txt
50c1585d7d77c7dfa9c8beec3655c393a1649d46f502b2710ebbfa7d5e5453e1  tmE.c"""
esp = {l.split()[1]: l.split()[0] for l in ESPERADO.strip().splitlines()}
achados = glob.glob(os.path.join(INP, '**', 'tmE.c'), recursive=True)
assert len(achados) == 1, f'tmE.c no dataset: {achados}'
DS = os.path.dirname(achados[0])
LOG = open(os.path.join(WRK, 'log_7x60.txt'), 'a')
def log(*a):
    s = ' '.join(map(str, a)); print(s, flush=True); LOG.write(s + '\n'); LOG.flush()
log('=== sessão', time.strftime('%Y-%m-%d %H:%M:%S'), 'H,L =', H, L, 'LOTE =', LOTE, 'JOBS =', JOBS)
ruins = []
for nome, h in esp.items():
    got = hashlib.sha256(open(os.path.join(DS, nome), 'rb').read()).hexdigest()
    log(f'{nome:20s} {got} {"ok" if got == h else "DIFERENTE"}'); ruins += [nome] if got != h else []
if ruins: raise SystemExit(f'PARE: hash diferente em {ruins}')
for cmd in ('gcc --version | head -1', 'nproc', 'free -g', "lscpu | grep -E 'Model name|^CPU\\(s\\)|MHz'", 'python3 --version'):
    log('$', cmd); log(subprocess.run(cmd, shell=True, capture_output=True, text=True).stdout.rstrip())
