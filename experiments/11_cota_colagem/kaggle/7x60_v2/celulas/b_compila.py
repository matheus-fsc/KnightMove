# (b) Compila com as MESMAS flags da nota (README_reproducao.md, seção 0).
BIN = os.path.join(WRK, 'bin'); os.makedirs(BIN, exist_ok=True)
cmd = f'gcc -O3 -march=native -o {BIN}/tmE {DS}/tmE.c -lm'
log('$', cmd); r = subprocess.run(cmd, shell=True, capture_output=True, text=True); log(r.stdout + r.stderr)
assert r.returncode == 0, 'compilação falhou'
