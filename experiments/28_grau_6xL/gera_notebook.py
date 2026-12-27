#!/usr/bin/env python3
"""Monta kaggle/knight-grau-6xl.ipynb com as fontes em base64 (sem dataset, sem internet).
Uso: python gera_notebook.py [ext]"""
import base64, hashlib, json, os, sys
EXT = 'ext' in sys.argv[1:]   # extensao: retoma da saida do kernel knight-grau-6xl e vai ate 2 x 253760 termos
NOME = 'knight-grau-6xl-ext' if EXT else 'knight-grau-6xl'; PASTA = 'kaggle_ext' if EXT else 'kaggle'
AQUI = os.path.dirname(os.path.abspath(__file__))
ARQS = ['onda.c', 'bm62.c', 'primos.txt', 'roda_kaggle.py']
F = {}
for a in ARQS:
    b = open(os.path.join(AQUI, a), 'rb').read()
    F[a] = (base64.b64encode(b).decode(), hashlib.sha256(b).hexdigest())
def cel(src, tipo='code'):
    c = {'cell_type': tipo, 'metadata': {}, 'source': src}
    if tipo == 'code': c.update({'execution_count': None, 'outputs': []})
    return c
cells = [
    cel('# Grau do denominador de Σ N(6×L) x^L, KnightMove exp. 28\n\n'
        'Uma varredura da matriz de transferência dá N(6×L) módulo 4 primos para todo L (`onda.c`); o '
        'Berlekamp-Massey incremental (`bm62.c`) roda junto e para a varredura quando a complexidade linear '
        'estabiliza. Antes, controles 3×L (grau 21 em x²) e 5×L (4106). Saídas em `/kaggle/working`.', 'markdown'),
    cel('FONTES = ' + json.dumps(F, indent=0)),
    cel(("import os\nos.environ.update(TUDO='1', HMAX='6,507520')\n" if EXT else "") + "import base64\nexec(compile(base64.b64decode(FONTES['roda_kaggle.py'][0]).decode(), 'roda_kaggle.py', 'exec'))"),
]
nb = {'cells': cells, 'metadata': {'kernelspec': {'display_name': 'Python 3', 'language': 'python', 'name': 'python3'},
      'language_info': {'name': 'python'}}, 'nbformat': 4, 'nbformat_minor': 4}
os.makedirs(os.path.join(AQUI, PASTA), exist_ok=True)
json.dump(nb, open(os.path.join(AQUI, PASTA, NOME + '.ipynb'), 'w'), indent=1, ensure_ascii=False)
json.dump({'id': 'matheusfsc/' + NOME, 'title': NOME, 'code_file': NOME + '.ipynb',
           'language': 'python', 'kernel_type': 'notebook', 'is_private': True, 'enable_gpu': False, 'enable_tpu': False,
           'enable_internet': False, 'keywords': [], 'dataset_sources': [], 'kernel_sources': ['matheusfsc/knight-grau-6xl'] if EXT else [],
           'competition_sources': [], 'model_sources': []},
          open(os.path.join(AQUI, PASTA, 'kernel-metadata.json'), 'w'), indent=2)
for a in ARQS: print(f'{a:20s} {F[a][1]}')
