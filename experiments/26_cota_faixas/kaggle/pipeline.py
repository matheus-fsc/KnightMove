"""Pipeline de uma rodada (local ou Kaggle): mede com lbx.c, arredonda, certifica com checador.c.

uso: python pipeline.py SRC WORK OUT R quente pares K M [rotulo]
  SRC: pasta com lbx.c, checador.c, arredonda.py, confere_passeio.py
  K >= numero total de estados e M = 0 significa faixa completa (sem corte); entao S1 = "nenhum".

Passos: (0) compila e registra sha256; (1) lbx mede x e o mu (double); (2) arredonda para u64;
(3) checador verifica Q*(xT^2) >= P*x com P/Q logo abaixo do mu medido; se algum estado falhar, ele sai
de S e tudo e conferido de novo (ate 4 vezes); (4) passeio explicito com prefixo em S (condicao c) e
conferencia em Python; (5) alcancabilidade de S inteiro a partir da semente do passeio (condicao a).
"""
import hashlib
import os
import re
import shutil
import subprocess
import sys
import time

SRC, WORK, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
R, QUENTE, PARES, K, M = (int(x) for x in sys.argv[4:9])
ROT = sys.argv[9] if len(sys.argv) > 9 else f"h{R}_K{K}"
CHECA_CONTA = int(os.environ.get("CHECA_CONTA", "0"))   # L maximo para o modo conta (0 = pula)
T0 = time.time()
os.makedirs(WORK, exist_ok=True)
os.makedirs(OUT, exist_ok=True)
LOG = open(os.path.join(OUT, f"{ROT}_pipeline.txt"), "a")


def log(*a):
    s = f"[{time.time() - T0:8.0f}s] " + " ".join(str(x) for x in a)
    print(s, flush=True)
    LOG.write(s + "\n")
    LOG.flush()


def roda(cmd, saida):
    t = time.time()
    with open(saida, "w") as f:
        r = subprocess.run(cmd, stdout=f, stderr=subprocess.STDOUT)
    log(f"rc={r.returncode} {time.time() - t:.0f}s:", " ".join(cmd), "->", os.path.basename(saida))
    return r.returncode


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


mem = [l.strip() for l in open("/proc/meminfo") if l.startswith(("MemTotal", "MemAvailable"))]
log("maquina:", os.cpu_count(), "nucleos |", " | ".join(mem))
for f in ("lbx.c", "checador.c", "arredonda.py", "confere_passeio.py"):
    log("sha256", f, sha(os.path.join(SRC, f)))
lbx, chk = os.path.join(WORK, "lbx"), os.path.join(WORK, "checador")
assert subprocess.run(["gcc", "-O3", "-march=native", "-o", lbx, os.path.join(SRC, "lbx.c"), "-lm"]).returncode == 0
assert subprocess.run(["gcc", "-O3", "-march=native", "-o", chk, os.path.join(SRC, "checador.c")]).returncode == 0
PY = sys.executable

if CHECA_CONTA:
    roda([chk, "conta", str(R), str(CHECA_CONTA)], os.path.join(OUT, f"{ROT}_conta.txt"))

# (1) medida
pre = os.path.join(WORK, ROT)
flog = os.path.join(OUT, f"{ROT}_lbx.txt")
if not os.path.exists(pre + "_x.bin"):
    roda([lbx, str(R), str(QUENTE), str(PARES), str(K), str(M), pre], flog)
ult = [l for l in open(flog) if "mu_min" in l][-1]
mu_min = float(re.search(r"mu_min=([0-9.e+]+)", ult).group(1))
log("ultima linha lbx:", ult.strip())
meta = dict(l.split() for l in open(pre + "_meta.txt"))
completa = (M == 0 and int(meta["estados_x"]) < K)
s1 = "nenhum" if completa else pre + "_s1.bin"
log("faixa completa" if completa else "faixa cortada", "| S1 =", s1)

# (2)+(3) certificado inteiro
Q = 10**6
P = int(mu_min * (1 - 5e-6) * Q)
cert = pre + "_cert.bin"
excl = pre + "_excl.txt"
open(excl, "w").close()
ok = False
for rodada in range(5):
    roda([PY, "-I", os.path.join(SRC, "arredonda.py"), pre + "_x.bin", cert, "40", excl], os.path.join(OUT, f"{ROT}_arredonda{rodada}.txt"))
    fal = pre + f"_falhas{rodada}.txt"
    rc = roda([chk, "verifica", str(R), cert, s1, str(P), str(Q), fal], os.path.join(OUT, f"{ROT}_verifica{rodada}.txt"))
    if rc == 0:
        ok = True
        break
    with open(excl, "a") as f:
        f.write(open(fal).read())
log("certificado:", "PASSOU" if ok else "FALHOU", f"P/Q = {P}/{Q}", "sha256 cert", sha(cert) if ok else "-")

# (4) passeio explicito (condicao c) e (5) alcancabilidade (condicao a)
if ok:
    fp = os.path.join(OUT, f"{ROT}_passeio.txt")
    roda([chk, "passeio", str(R), cert, str(QUENTE), "16", "1", "500"], fp)
    roda([PY, "-I", os.path.join(SRC, "confere_passeio.py"), fp, cert], os.path.join(OUT, f"{ROT}_confere_passeio.txt"))
    cab = [l.split() for l in open(fp) if l.startswith("R ")]
    if cab:
        hi, lo = cab[0][9], cab[0][10]
        roda([chk, "alcanca_semente", str(R), cert, s1, hi, lo, "40"], os.path.join(OUT, f"{ROT}_alcanca.txt"))
    # guarda o certificado comprimido (so inteiros)
    if os.environ.get("GUARDA_CERT", "1") == "1":
        subprocess.run(["gzip", "-kf", cert])
        shutil.move(cert + ".gz", os.path.join(OUT, f"{ROT}_cert.bin.gz"))
log("fim")
