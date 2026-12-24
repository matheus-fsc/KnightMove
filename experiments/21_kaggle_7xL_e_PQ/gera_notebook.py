#!/usr/bin/env python3
"""
gera_notebook.py -- monta o notebook do Kaggle (kaggle_7xL/knight-dag-7xl.ipynb) embutindo dag.c e
roda_kaggle.py em base64 (sem dataset, sem internet). O MESMO notebook roda localmente: basta definir
KAGGLE_WORK / KAGGLE_OUT / R / LS / JOBS no ambiente antes de executar as celulas (ver testa_local.py).

Uso: python gera_notebook.py [R] [LS] [JOBS]
"""
import base64
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
R = sys.argv[1] if len(sys.argv) > 1 else "7"
LS = sys.argv[2] if len(sys.argv) > 2 else "16,12,10,8"
JOBS = sys.argv[3] if len(sys.argv) > 3 else "2"

b_dag = base64.b64encode(open(os.path.join(AQUI, "dag.c"), "rb").read()).decode()
b_rod = base64.b64encode(open(os.path.join(AQUI, "roda_kaggle.py"), "rb").read()).decode()


def cel(src, tipo="code"):
    c = {"cell_type": tipo, "metadata": {}, "source": src}
    if tipo == "code":
        c.update({"execution_count": None, "outputs": []})
    return c


cells = [
    cel("# DAG mínimo (QOBDD/ZDD) do 7×L — exp. 21 do KnightMove\n\n"
        "Roda o `dag.c` do exp. 18 (cópia idêntica, sha256 conferido) para 7×L: passada para frente uma vez "
        "até max(L), depois passada para trás por L. Saídas pequenas em `/kaggle/working/saidas`; os pontos de "
        "verificação grandes (`/kaggle/working/ck`) são apagados no fim se tudo terminar.", "markdown"),
    cel("# Parâmetros (o ambiente tem precedência: o teste local define os seus)\n"
        "import os\n"
        f"os.environ.setdefault('R', '{R}')\n"
        f"os.environ.setdefault('LS', '{LS}')\n"
        f"os.environ.setdefault('JOBS', '{JOBS}')\n"
        "os.environ.setdefault('PASSO', '2')\n"
        "os.environ.setdefault('PRAZO_H', '10.5')\n"
        "os.environ.setdefault('KAGGLE_WORK', '/kaggle/working/ck')\n"
        "os.environ.setdefault('KAGGLE_OUT', '/kaggle/working/saidas')\n"),
    cel("# Grava dag.c e roda_kaggle.py (embutidos)\n"
        "import base64, os\n"
        "SRC = os.path.join(os.environ['KAGGLE_WORK'], 'src'); os.makedirs(SRC, exist_ok=True)\n"
        f"open(os.path.join(SRC, 'dag.c'), 'wb').write(base64.b64decode('{b_dag}'))\n"
        f"open(os.path.join(SRC, 'roda_kaggle.py'), 'wb').write(base64.b64decode('{b_rod}'))\n"
        "print(os.listdir(SRC))\n"),
    cel("# Roda (com retomada) e mostra o resumo\n"
        "import subprocess, sys, json, os\n"
        "env = dict(os.environ, DAGSRC=os.path.join(SRC, 'dag.c'), WORK=os.environ['KAGGLE_WORK'], OUT=os.environ['KAGGLE_OUT'])\n"
        "p = subprocess.run([sys.executable, '-u', os.path.join(SRC, 'roda_kaggle.py')], env=env)\n"
        "print('codigo de saida', p.returncode)\n"
        "res = json.load(open(os.path.join(os.environ['KAGGLE_OUT'], f\"resultados_{os.environ['R']}.json\")))\n"
        "for k, v in res.items():\n"
        "    if isinstance(v, dict): print(k, v['N'], v['N_confere'], v['max_camada'], v['total'])\n"),
]
nb = {"cells": cells, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                                   "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}
D = os.path.join(AQUI, "kaggle_7xL")
os.makedirs(D, exist_ok=True)
json.dump(nb, open(os.path.join(D, "knight-dag-7xl.ipynb"), "w"), indent=1)
meta = {"id": "matheusfsc/knight-dag-7xl", "title": "knight-dag-7xl", "code_file": "knight-dag-7xl.ipynb",
        "language": "python", "kernel_type": "notebook", "is_private": True, "enable_gpu": False,
        "enable_tpu": False, "enable_internet": False, "keywords": [], "dataset_sources": [],
        "kernel_sources": [], "competition_sources": [], "model_sources": []}
json.dump(meta, open(os.path.join(D, "kernel-metadata.json"), "w"), indent=2)
print("ok", D)
