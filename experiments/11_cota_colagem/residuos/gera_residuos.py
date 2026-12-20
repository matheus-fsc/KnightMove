# Gera residuos/residuos_<h>x<L>.txt: para cada primo usado (CRT e extras), o resíduo D mod q.
# ATENÇÃO: para os primos do CRT o resíduo é DERIVADO do D reconstruído (crt.py não grava os resíduos
# brutos de tmE). Como D < M = Π q (cota de Brégman, campo rigoroso), D é o ÚNICO inteiro em [0,M)
# com esses resíduos, logo a informação é equivalente. Para os primos extras, o resíduo bruto de tmE
# está nos *_rigor.json (campo residuo_tmE) e é conferido aqui contra D mod q.
import json, glob, os, sys
aqui=os.path.dirname(os.path.abspath(__file__)); base=os.path.dirname(aqui)
for f in sorted(glob.glob(os.path.join(base,'D*_rigor.json'))):
    d=json.load(open(f)); D=int(d['D']); h,L=d['h'],d['L']
    linhas=[f"# {h}x{L}  D tem {len(str(D))} dígitos; rigoroso={d['rigoroso']}  (fonte: {os.path.basename(f)})",
            "# tipo  primo  residuo  origem"]
    M=1
    for q in d['primos_crt']:
        M*=q; linhas.append(f"crt {q} {D%q} derivado_de_D")
    for e in d['primos_extras']:
        q=e['q']; r=e['residuo_tmE']; ok=(D%q==r)
        linhas.append(f"extra {q} {r} tmE_bruto confere={ok}")
        if not ok: sys.exit(f"ERRO {f} q={q}")
    linhas.append(f"# D < M=prod(crt): {D<M}")
    open(os.path.join(aqui,f'residuos_{h}x{L}.txt'),'w').write("\n".join(linhas)+"\n")
    print(f"{h}x{L}: {len(d['primos_crt'])} crt + {len(d['primos_extras'])} extras, D<M={D<M}")
