# Confere termos.txt (onda, 6xL) contra o tmE.c original (PMOD = cada primo) e contra a OEIS A175881 (6 x n).
# uso: python3 confere.py termos.txt tmE_1.txt tmE_2.txt tmE_3.txt tmE_4.txt
#   onde tmE_i.txt = saida de `PMOD=<i-esimo primo> ./tmE 6 40`
import sys
P = [int(x) for x in open('primos.txt').read().split()[:4]]
T = {int(l.split()[0]): list(map(int, l.split()[1:])) for l, _ in zip(open(sys.argv[1]), range(100))}
E = [{int(l.split()[1]): int(l.split()[3]) for l in open(a)} for a in sys.argv[2:6]]
oeis = [0,0,0,0,8,9862,1067638,55488142,3374967940,239187240144,15360134570696,964730606632516,
 61989683445413228,4005716717182224826,255967892553030600920,16378998506224697063588,
 1050504687249683771795632,67351449674771471216148786,4314151246752166099728445868]
a = [L for L in range(1, 41) if all(T[L][i] == E[i][L] for i in range(4))]
b = [n for n, N in enumerate(oeis, 1) if all(T[n][i] == N % P[i] for i in range(4))]
print(f'tmE.c: {len(a)} de 40 colunas iguais nos 4 primos;  OEIS A175881: {len(b)} de {len(oeis)} termos iguais nos 4 primos')
print('6x40 mod p:', T[40]); sys.exit(0 if len(a) == 40 and len(b) == len(oeis) else 1)
