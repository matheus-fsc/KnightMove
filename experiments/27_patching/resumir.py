"""resumir.py -- resume data/bench.jsonl numa tabela n x método.

Para cada (método, n): mediana e percentis 10 e 90 (interpolação linear, como o
numpy) da taxa de passeios distintos por segundo sobre as sementes; quantas
sementes acharam ao menos um passeio; taxa de sucesso por 2-fator e fusões por
passeio (patching); fração do tempo em cada fase (patching, somado nas sementes);
falhas do checador (somadas).

Uso: python resumir.py data/bench.jsonl > data/resumo.md
"""
import json
import sys
from collections import defaultdict

import numpy as np

ORDEM = ["patching_reinicio", "patching_neutro", "patching_cadeia", "bt_c", "dnc_c",
         "warnsdorff", "python_incremental_subtour", "bt_c_30s", "dnc_c_30s"]


def fmt(x):
    if x == 0:
        return "0"
    if x >= 100:
        return f"{x:,.0f}".replace(",", ".")
    if x >= 1:
        return f"{x:.1f}".replace(".", ",")
    return f"{x:.2f}".replace(".", ",")


def main():
    g = defaultdict(list)
    for ln in open(sys.argv[1]):
        d = json.loads(ln)
        g[(d["rotulo"], d["n"])].append(d)
    ns = sorted({n for _, n in g})
    print("| n | método | distintos/s mediana [p10, p90] | sementes com passeio | sucesso por 2-fator | fusões los/hex por passeio | P1 / P2 / P3 (% do tempo) | falhas |")
    print("|---|---|---|---|---|---|---|---|")
    resumo = []
    for n in ns:
        for m in ORDEM:
            rs = g.get((m, n))
            if not rs:
                continue
            erros = [r for r in rs if "erro" in r]
            ok = [r for r in rs if "erro" not in r]
            tx = np.array([r["taxa"] for r in ok]) if ok else np.array([0.0])
            med, p10, p90 = (float(np.percentile(tx, q)) for q in (50, 10, 90))
            com = sum(1 for r in ok if r.get("distintos", 0) > 0)
            fal = int(sum(r.get("falhas_checador", 0) for r in ok))
            suc = fus = fases = "-"
            if m.startswith("patching"):
                P = sum(r["passeios"] for r in ok)
                F = sum(r["fatores"] for r in ok)
                suc = f"{P / F:.4f}".replace(".", ",") if F else "-"
                los = sum(r["fusoes_los_por_passeio"] * r["passeios"] for r in ok) / max(P, 1)
                hx = sum(r["fusoes_hex_por_passeio"] * r["passeios"] for r in ok) / max(P, 1)
                fus = f"{los:.2f} / {hx:.3f}".replace(".", ",")
                t1, t2, t3 = (sum(r[k] for r in ok) for k in ("t_P1", "t_P2", "t_P3"))
                tt = t1 + t2 + t3
                fases = f"{100 * t1 / tt:.0f} / {100 * t2 / tt:.0f} / {100 * t3 / tt:.0f}" if tt else "-"
            elif m == "warnsdorff":
                A = sum(r["passeios"] for r in ok)
                T = sum(r["tentativas"] for r in ok)
                suc = f"{A / T:.4f} (por tentativa)".replace(".", ",") if T else "-"
            jan = "1 x 30 s" if len(rs) == 1 else f"{len(rs)} x 3 s"
            nota = f" ({len(erros)} erros)" if erros else ""
            print(f"| {n} | {m} | {fmt(med)} [{fmt(p10)}, {fmt(p90)}] | {com}/{len(rs)} ({jan}){nota} | {suc} | {fus} | {fases} | {fal} |")
            resumo.append(dict(n=n, metodo=m, mediana=med, p10=p10, p90=p90, sementes_com_passeio=com,
                               execucoes=len(rs), falhas_checador=fal, erros=len(erros)))
    json.dump(resumo, open(sys.argv[1].replace(".jsonl", "_resumo.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
