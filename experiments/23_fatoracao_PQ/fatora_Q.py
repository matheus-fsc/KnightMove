"""A1, A4, A5, A6: fatora Q mod p (saida Q_<p>.txt do bm_mod.c) para cada modelo e cada primo.

Uso: python fatora_Q.py saida.json modelo1=dir1 [modelo2=dir2 ...]
  Cada dir tem Q_<p>.txt (coeficientes c_0..c_d do polinomio de conexao em x, c_0 = 1) e bm.log.
Para cada (modelo, p):
  - se todos os coeficientes impares sao nulos, passa para y = x^2 (como no exp. 21);
  - tira os zeros finais (grau efetivo);
  - confere mdc(Q, Q') = 1 mod p (Q livre de quadrados mod p);
  - fatora (python-flint, nmod_poly.factor) e guarda os graus com multiplicidade;
  - numero de raizes distintas em F_p = numero de fatores lineares distintos.
A5: conjunto das somas de subconjuntos dos graus (bitset); intersecao sobre os primos.
A6: fator de grau primo l com d/2 < l < d - 2 (Jordan), em primo com Q mod p livre de quadrados.
"""
import glob, json, os, re, sys, time
import flint


def eh_primo(x):
    return x >= 2 and all(x % d for d in range(2, int(x ** .5) + 1))


saida = sys.argv[1]
res = {}
for arg in sys.argv[2:]:
    modelo, d = arg.split("=")
    R = {"primos": {}}
    for arq in sorted(glob.glob(os.path.join(d, "Q_*.txt"))):
        p = int(re.findall(r"Q_(\d+)\.txt", arq)[0])
        c = [int(x) for x in open(arq).read().split()]
        ordem = len(c) - 1
        while len(c) > 1 and c[-1] == 0:
            c.pop()
        em_y = all(c[i] == 0 for i in range(1, len(c), 2))
        if em_y:
            c = c[0::2]
        Q = flint.nmod_poly(c, p)
        g = Q.degree()
        mdc = Q.gcd(Q.derivative()).degree()
        t0 = time.time()
        _, fat = Q.factor()
        tf = time.time() - t0
        graus = sorted(f.degree() for f, e in fat for _ in range(e))
        mult = max(e for f, e in fat)
        raizes = sum(1 for f, e in fat if f.degree() == 1)
        ss = 1
        for x in graus:
            ss |= ss << x
        jordan = [x for x in set(graus) if eh_primo(x) and g / 2 < x < g - 2 and graus.count(x) == 1] if mdc == 0 else []
        R["primos"][str(p)] = dict(ordem_BM=ordem, variavel="y=x^2" if em_y else "x", grau=g, mdc_Q_Qlinha=mdc,
                                  n_fatores=len(graus), maior_grau=max(graus), graus=graus,
                                  graus_ate_10=[x for x in graus if x <= 10], multiplicidade_max=mult,
                                  raizes_em_Fp=raizes, jordan_primos=sorted(jordan), tempo_fatoracao_s=round(tf, 2),
                                  _ss=ss)
    pr = R["primos"]
    if pr:
        inter = None
        for v in pr.values():
            inter = v["_ss"] if inter is None else inter & v["_ss"]
        g = next(iter(pr.values()))["grau"]
        somas = [i for i in range(g + 1) if inter >> i & 1]
        R["graus_iguais_em_todos_os_primos"] = len({v["grau"] for v in pr.values()}) == 1
        R["intersecao_somas_de_subconjuntos"] = somas if len(somas) <= 50 else f"{len(somas)} valores"
        R["irredutivel_pelo_criterio_A5"] = somas == [0, g]
        R["media_raizes_em_Fp"] = sum(v["raizes_em_Fp"] for v in pr.values()) / len(pr)
        R["primos_com_fator_de_Jordan"] = {p: v["jordan_primos"] for p, v in pr.items() if v["jordan_primos"]}
        for v in pr.values():
            del v["_ss"]
    res[modelo] = R
    print(modelo, {p: (v["grau"], v["n_fatores"], v["maior_grau"], v["graus_ate_10"]) for p, v in pr.items()},
          R.get("irredutivel_pelo_criterio_A5"), file=sys.stderr)
json.dump(res, open(saida, "w"), indent=1)
