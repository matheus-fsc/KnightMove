"""tabela.py — junta as saídas JSONL de camadas.c (pasta resultados/) numa tabela markdown."""
import json, glob, os, re

aqui = os.path.dirname(os.path.abspath(__file__))
linhas = []
for p in sorted(glob.glob(os.path.join(aqui, "resultados", "c_*.jsonl")),
                key=lambda s: tuple(int(x) for x in re.findall(r"(\d+)x(\d+)", s)[0])):
    recs = [json.loads(l) for l in open(p) if l.strip()]
    if not recs: continue
    g = recs[0]
    for conj in ("2fatores", "tours"):
        cl = [r for r in recs if r.get("conj") == conj and "classes" in r]
        if not cl: continue
        cl = cl[0]
        mv = {r["movs"]: r for r in recs if r.get("conj") == conj and "movs" in r}
        if "4" not in mv: continue  # conjunto vazio (sem tours)
        if "4+6" not in mv:  # execução interrompida (5×10, 2-fatores)
            mv["4+6"] = {"componentes": "não medido", "trocas_validas_media": float("nan")}
        pc = [r for r in recs if r.get("conj") == conj and "comp_losango_por_classe" in r]
        if pc and isinstance(pc[0]["comp_losango_por_classe"], str):
            pc = "hist. comp./classe " + json.dumps(pc[0]["hist_componentes_por_classe"])
        else:
            pc = sorted(x[1] for x in pc[0]["comp_losango_por_classe"]) if pc else []
        extra = [k for k in mv if k not in ("4", "4+6")]
        ultimo = max(extra, key=len) if extra else "4+6"
        conecta = next((k for k in ["4+6"] + sorted(extra, key=len) if mv[k]["componentes"] == 1), None)
        if mv["4+6"]["componentes"] == "não medido": conecta = "não medido"
        linhas.append("| {} | {} | {} | {} | {}/{} | {} | {} ({}) | {} | {:.2f} | {} | {:.2f} | {} |".format(
            g["tab"], conj, mv["4"]["estados"], g["codim_losangos"], cl["n_classes"], 2 ** g["codim_losangos"],
            cl["HpVp_constante_na_classe"], mv["4"]["componentes"], mv["4"]["isolados"], mv["4"]["maior"],
            mv["4"]["trocas_validas_media"], mv["4+6"]["componentes"], mv["4+6"]["trocas_validas_media"],
            conecta if conecta else f"não conecta até {ultimo} ({mv[ultimo]['componentes']} comp.)"))
        linhas[-1] += f" {pc} |" if isinstance(pc, str) else f" comp./classe {pc} |"
        if len(mv.get(ultimo, {}).get("tamanhos", [])) and ultimo != "4": pass
cab = ("| tab. | conjunto | estados | codim span(los.) | classes ocupadas / possíveis | (H+,V+) constante na classe | "
       "comp. por losangos (isolados) | maior | trocas/estado (los.) | comp. los.+hex. | trocas/estado (los.+hex.) | "
       "menor conjunto que conecta | detalhe |\n|" + "---|" * 13)
print(cab)
print("\n".join(linhas))
