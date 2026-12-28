"""Gera um kernel Kaggle (script Python, CPU, privado) que embute as fontes e roda pipeline.py.

uso: python gera_kernel.py PASTA_SAIDA slug "R quente pares K M rotulo" ["..."]
As rodadas sao feitas uma depois da outra. Saidas pequenas em /kaggle/working/saida.
"""
import base64
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
pasta, slug, rodadas = sys.argv[1], sys.argv[2], sys.argv[3:]
assert slug.startswith("knight-cota-faixa")
os.makedirs(pasta, exist_ok=True)
fontes = {}
for nome in ("lbx.c", "checador.c", "arredonda.py", "confere_passeio.py"):
    fontes[nome] = base64.b64encode(open(os.path.join(RAIZ, nome), "rb").read()).decode()
fontes["pipeline.py"] = base64.b64encode(open(os.path.join(AQUI, "pipeline.py"), "rb").read()).decode()

script = f'''# gerado por experiments/26_cota_faixas/kaggle/gera_kernel.py
import base64, os, subprocess, sys
FONTES = {json.dumps(fontes)}
SRC = "/kaggle/working/src"; WORK = "/kaggle/tmp_work"; OUT = "/kaggle/working/saida"
os.makedirs(SRC, exist_ok=True); os.makedirs(WORK, exist_ok=True); os.makedirs(OUT, exist_ok=True)
for n, b in FONTES.items():
    open(os.path.join(SRC, n), "wb").write(base64.b64decode(b))
RODADAS = {json.dumps(rodadas)}
for i, r in enumerate(RODADAS):
    p = r.split()
    env = dict(os.environ)
    # validacao do modo conta so na primeira rodada: 7x8 (cabe em 16M estados); para R=8, 8x5 = 5x8 = 44202
    env["CHECA_CONTA"] = ("8" if p[0] == "7" else "5") if i == 0 else "0"
    subprocess.run([sys.executable, os.path.join(SRC, "pipeline.py"), SRC, WORK, OUT] + p, env=env)
    for f in os.listdir(WORK):
        if f.endswith(("_x.bin", "_s1.bin", "_cert.bin")):
            os.remove(os.path.join(WORK, f))
print("tudo feito")
'''
open(os.path.join(pasta, slug + ".py"), "w").write(script)
meta = {
    "id": f"matheusfsc/{slug}", "title": slug, "code_file": slug + ".py", "language": "python",
    "kernel_type": "script", "is_private": True, "enable_gpu": False, "enable_tpu": False,
    "enable_internet": False, "keywords": [], "dataset_sources": [], "kernel_sources": [],
    "competition_sources": [], "model_sources": [],
}
json.dump(meta, open(os.path.join(pasta, "kernel-metadata.json"), "w"), indent=2)
print("kernel em", pasta)
