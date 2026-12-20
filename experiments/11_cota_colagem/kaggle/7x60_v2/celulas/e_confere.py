# (e) CRT com crt.py e crt_rig.py SEM alterações (um "tmE" substituto devolve as saídas gravadas acima),
#     comparação com D<H>x<L>_exato.json, mod 2^64 e ln D do modo simples, Brégman em inteiros (M > B/2).
faltam = [p for p in TAREFAS if not os.path.exists(os.path.join(WRK, nome(p)))]
if faltam:
    log(f'INCOMPLETO: faltam {faltam}. Rode a próxima sessão (LOTE=2) com esta saída como dataset de entrada.')
else:
    CR = os.path.join(WRK, 'crt'); os.makedirs(CR, exist_ok=True)
    for f in ('crt.py', 'crt_rig.py', 'primos.txt'): open(os.path.join(CR, f), 'w').write(open(os.path.join(DS, f)).read())
    shim = f'''#!{sys.executable}
import os, sys
esperado = {[str(H), str(L)] + list(map(str, PORTAS))!r}
assert sys.argv[1:] == esperado, ('argumentos diferentes', sys.argv[1:])
p = os.environ.get('PMOD')
sys.stdout.write(open(os.path.join({WRK!r}, 'simples.txt' if not p else 'residuos/p_' + p + '.txt')).read())
'''
    open(os.path.join(CR, 'tmE'), 'w').write(shim); os.chmod(os.path.join(CR, 'tmE'), 0o755)
    for s in ('crt.py', 'crt_rig.py'):
        r = subprocess.run([sys.executable, '-I', s, str(H), str(L)], cwd=CR, capture_output=True, text=True)
        log(f'$ python3 {s} {H} {L}  (saída {r.returncode})'); log(r.stdout + r.stderr)
    Dk = int(json.load(open(os.path.join(CR, f'D{H}x{L}_exato.json')))['D'])
    Dr = int(json.load(open(os.path.join(CR, f'D{H}x{L}_rigoroso.json')))['D'])
    Dref = int(ref['D']); Drig_ref = int(json.load(open(os.path.join(DS, f'D{H}x{L}_rigor.json')))['D'])
    sha = lambda x: hashlib.sha256(str(x).encode()).hexdigest()
    simp = [l.split() for l in open(os.path.join(WRK, 'simples.txt')).read().splitlines() if l.split()[1] == str(L)][0]
    D8 = [(1, 2), (2, 1), (2, -1), (1, -2), (-1, -2), (-2, -1), (-2, 1), (-1, 2)]; cont = {}
    for r_ in range(H):
        for c_ in range(L):
            d = sum(1 for a, b in D8 if 0 <= r_ + a < H and 0 <= c_ + b < L); cont[d] = cont.get(d, 0) + 1
    lcm = 1
    for d in cont: lcm = lcm * d // math.gcd(lcm, d)
    num = 1
    for d, n_d in cont.items(): num *= math.factorial(d) ** (n_d * lcm // d)
    M = 2 ** 64
    for q in g['primos']: M *= q
    chk = {
        'crt.py == D_exato da nota': Dk == Dref,
        'crt_rig.py == D_exato da nota': Dr == Dref,
        'crt_rig.py == D_rigor da nota': Dr == Drig_ref,
        'SHA-256 do decimal igual': sha(Dk) == sha(Dref) == sha(Dr),
        'D mod 2^64 == modo simples': Dk % 2 ** 64 == int(simp[3]),
        '|ln D - ln do modo simples| < 1e-6': abs(math.log(Dk) - float(simp[2])) < 1e-6,
        'Brégman em inteiros: (2M)^lcm > prod (d!)^(n_d lcm/d), i.e. M > B/2': (2 * M) ** lcm > num,
        'D < M': Dk < M,
    }
    for k_, v in chk.items(): log(f'{"ok " if v else "NÃO"} {k_}')
    log(f'SHA-256(D) = {sha(Dk)}   log2 M = {math.log2(M):.1f}   log2 B = {math.log2(num)/lcm - 1:.1f}')
    json.dump(dict(H=H, L=L, D=str(Dk), sha256=sha(Dk), checagens=chk), open(os.path.join(WRK, f'D{H}x{L}_kaggle.json'), 'w'), indent=1)
    log('REPRODUÇÃO OK' if all(chk.values()) else 'DIVERGÊNCIA: ' + str([k_ for k_, v in chk.items() if not v]))
