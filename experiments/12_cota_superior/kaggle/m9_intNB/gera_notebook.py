# gera knight-m9-intnb.ipynb e kernel-metadata.json (rodar da pasta 12_cota_superior)
import json, sys, hashlib, nbformat
from nbformat.validator import normalize
src=open('v7_m9/cert_intNB.c').read(); sha=hashlib.sha256(src.encode()).hexdigest()
md=lambda t:{"cell_type":"markdown","metadata":{},"source":t}
code=lambda t:{"cell_type":"code","metadata":{},"execution_count":None,"outputs":[],"source":t}
cel=[md("# m=9: checagem em inteiros com cert_intNB (NB=10 bytes) sobre o w9.f32 da rodada knight-m9-cert v2\n\n"
"Entrada: saída do notebook `matheusfsc/knight-m9-cert` (w9.f32, SHA-256 6cde20d0…d0db). Nada de cotasup_omp aqui.\n"
"Memória: float w 4,65 GB + 2×10 B por estado = 27,9 GB (NB=10); se faltar memória, roda NB=9 (25,6 GB).\n"
"Alvos: λ·(1+10⁻³), π⁹↓ = 29809.099333, λ·(1+10⁻⁶), λ_cert = 29109.708078411 e o valor da nota 29109.708079."),
code("%%writefile cert_intNB.c\n"+src),
code("import hashlib, glob\n"
"g = hashlib.sha256(open('cert_intNB.c','rb').read()).hexdigest(); print('cert_intNB.c', g)\n"
f"assert g == '{sha}', 'PARE: fonte diferente'\n"
"W9 = glob.glob('/kaggle/input/**/w9.f32', recursive=True); print(W9); assert len(W9) == 1, 'PARE: w9.f32 não encontrado'\n"
"h = hashlib.sha256()\n"
"with open(W9[0],'rb') as f:\n    for b in iter(lambda: f.read(1<<24), b''): h.update(b)\n"
"print('w9.f32', h.hexdigest()); assert h.hexdigest() == '6cde20d03670cd989703f2270eb3027b267d29202d31594845f174175342d0db', 'PARE: w9 diferente'\n"
"open('/kaggle/working/W9PATH','w').write(W9[0])"),
code("!gcc --version | head -1; nproc; free -g; lscpu | grep 'Model name'\n"
"!gcc -O3 -march=native -fopenmp -o cert_intNB cert_intNB.c -lm && gcc -O3 -march=native -fopenmp -DNB=9 -o cert_intNB9 cert_intNB.c -lm && echo compilou"),
code("%%bash\ncd /kaggle/working; W=$(cat W9PATH); L=29109.708078411\n"
"alvos=\"$(python3 -c \"from decimal import Decimal as D; L=D('$L'); print((L*(1+D('1e-3'))).quantize(D('1e-9')), '29809.099333', (L*(1+D('1e-6'))).quantize(D('1e-9')), L, '29109.708079')\")\"\n"
"echo \"alvos: $alvos\"; B=./cert_intNB\n"
"for a in $alvos; do echo \"=== $B alvo $a\"; T=\"\"; [ -x /usr/bin/time ] && T=\"/usr/bin/time -v\"; $T $B 9 41 44 41 $a $W 2>> stderr_intNB.txt | tee -a cert_intNB_m9.log | grep -v 'passo linha'\n"
"  if grep -q 'memória' stderr_intNB.txt && [ $B = ./cert_intNB ]; then echo 'NB=10 sem memória: repetindo com NB=9'; B=./cert_intNB9; $B 9 41 44 41 $a $W 2>> stderr_intNB.txt | tee -a cert_intNB_m9.log | grep -v 'passo linha'; fi; done\n"
"cat stderr_intNB.txt | grep -E 'ERRO|Maximum resident|Elapsed' | head -12")]
nb={"cells":cel,"metadata":{"kernelspec":{"display_name":"Python 3","language":"python","name":"python3"},"language_info":{"name":"python"}},"nbformat":4,"nbformat_minor":5}
nb=nbformat.from_dict(normalize(nbformat.from_dict(nb))[1]); nbformat.validate(nb)
nbformat.write(nb,'kaggle/m9_intNB/knight-m9-intnb.ipynb')
json.dump({"id":"matheusfsc/knight-m9-intnb","title":"knight-m9-intnb","code_file":"knight-m9-intnb.ipynb","language":"python","kernel_type":"notebook",
 "is_private":True,"enable_gpu":False,"enable_tpu":False,"enable_internet":True,"dataset_sources":[],"kernel_sources":["matheusfsc/knight-m9-cert"],
 "competition_sources":[],"model_sources":[]},open('kaggle/m9_intNB/kernel-metadata.json','w'),indent=2)
print('ok', sha)
