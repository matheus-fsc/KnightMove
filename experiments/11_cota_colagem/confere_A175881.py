# Confere a rodada sem portas `./tmE 6 100` (lambda6_tmE_6_100.txt) contra OEIS A175881 (6×n), n = 1..19.
# Para N >= 2^64, compara N mod 2^64 (4ª coluna do tmE) e ln N (3ª coluna).
# uso: python3 -I confere_A175881.py   (termos copiados de https://oeis.org/A175881 em 2026-12-18)
import math
oeis = [0,0,0,0,8,9862,1067638,55488142,3374967940,239187240144,15360134570696,964730606632516,
 61989683445413228,4005716717182224826,255967892553030600920,16378998506224697063588,
 1050504687249683771795632,67351449674771471216148786,4314151246752166099728445868]
rows = {int(r.split()[1]): r.split() for r in open('lambda6_tmE_6_100.txt')}
ok = True
for n, N in enumerate(oeis, 1):
    r = rows[n]; m64 = int(r[3]) == N % 2**64
    lg = (N == 0 and r[2] == '-inf') or (N > 0 and abs(float(r[2]) - math.log(N)) < 1e-9)
    ok &= m64 and lg
    print(f"6x{n}: OEIS={N}  mod2^64 confere={m64}  ln confere={lg}")
print("TODOS CONFEREM:", ok)
