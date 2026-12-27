"""Conferencias e fatores pequenos de Q mod p (exp. 28). Uso: python analisa_Q.py termos.txt Q.i.txt i DMAX [segundos]
1. Q*A (A = serie com a_0 = 0) so tem coeficientes nulos de k em diante, em TODOS os termos (inclui os que o BM nao leu);
2. mdc(P, Q), mdc(Q, Q'), mdc(Q(x), Q(-x)) (pares de autovalores +-r);
3. numero de fatores irredutiveis distintos de grau d = 1..DMAX, por x^(p^d) mod Q (polinomio aleatorio: media ~ 1/d).
Usa python-flint."""
import sys, time, json, flint
t0 = time.time(); i = int(sys.argv[3]); D = int(sys.argv[4]); lim = float(sys.argv[5]) if len(sys.argv) > 5 else 1e9
ls = open(sys.argv[2]).read().split(); p, k, g, n = map(int, ls[:4]); c = list(map(int, ls[4:]))
a = [0] + [int(l.split()[i + 1]) for l in open(sys.argv[1])]
NP = flint.nmod_poly; Q = NP(c, p); A = NP(a, p); x = NP([0, 1], p)
pr = Q * A; z = [j for j in range(k, len(a)) if int(pr[j]) != 0]
P = NP([int(pr[j]) for j in range(k)], p)
cen = lambda v: int(v) - p if int(v) > p // 2 else int(v)
r = dict(p=p, k=k, grau_Q=Q.degree(), grau_P=P.degree(), termos=len(a), nao_nulos_apos_k=len(z), ini_Q=[cen(v) for v in c[:9]],
         mdc_PQ=P.gcd(Q).degree(), mdc_Q_Qlinha=Q.gcd(Q.derivative()).degree(),
         mdc_Qx_Qmenosx=Q.gcd(NP([v if j % 2 == 0 else (p - v) % p for j, v in enumerate(c)], p)).degree())
print(json.dumps(r), round(time.time() - t0, 1), 's', flush=True)
q = Q; h = x; f = {}
for d in range(1, D + 1):
    if time.time() - t0 > lim: break
    h = pow(h, p, q) if not hasattr(h, 'pow_mod') else h.pow_mod(p, q)
    w = (h - x).gcd(q); f[d] = w.degree() // d
    if w.degree() > 0: q = q // w; h = h % q
    print(i, 'grau', d, ':', f[d], round(time.time() - t0, 1), 's', flush=True)
r['fatores_por_grau'] = f; print('JSON', json.dumps(r))
