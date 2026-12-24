"""compacta.py — encurta as linhas de classes das saídas de camadas.c quando há
muitas classes lineares (3×n: até 2^35 possíveis). Troca a lista por classe por
um resumo (nº de classes, histograma de tamanhos / de componentes por classe)."""
import json, glob, os, collections, sys
for p in glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), "resultados", "c_*.jsonl")):
    out = []
    for l in open(p):
        r = json.loads(l)
        if "classes" in r and len(r["classes"]) > 64:
            r["classes"] = f"{len(r['classes'])} classes (lista omitida)"
            r["tamanho_classe_hist"] = None
        if "comp_losango_por_classe" in r and len(r["comp_losango_por_classe"]) > 64:
            L = r["comp_losango_por_classe"]
            r["comp_losango_por_classe"] = f"{len(L)} classes (lista omitida)"
            r["hist_componentes_por_classe"] = dict(sorted(collections.Counter(c for _, c in L).items()))
            r["classes_com_1_componente"] = sum(1 for _, c in L if c == 1)
        r.pop("tamanho_classe_hist", None)
        out.append(json.dumps(r, ensure_ascii=False))
    open(p, "w").write("\n".join(out) + "\n")
