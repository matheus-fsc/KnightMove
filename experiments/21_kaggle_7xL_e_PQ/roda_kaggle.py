#!/usr/bin/env python3
"""
roda_kaggle.py -- mede alc / poda / red (QOBDD) / zdd por camada do DAG de fronteira dos tours
fechados do cavalo em R x L, com o dag.c do exp. 18 (copia identica, sha256 conferido).

Fluxo (todo em disco, com retomada):
  1. passada para frente UMA vez ate LMAX (as fronteiras B_j nao dependem de L);
  2. para cada L em LS: passada para tras em pedacos de PASSO colunas (dag ... tras), JOBS
     tabuleiros em paralelo; cada L tem sua pasta com links para os B_j e seus C_j;
     linhas CAM/N vao para OUT/saida_RxL.txt so quando o pedaco termina sem erro;
  3. resume em OUT/resultados_R.json e confere N contra valores conhecidos (mod 2^64 de g7.txt).
Retomada: se B_j ja existe, a frente pula; se OUT/saida_RxL.txt ja tem o N, pula o L;
um pedaco que falha (ex.: falta de memoria) e refeito sozinho depois.

Variaveis de ambiente: R, LS (ex. "16,12,10,8"), JOBS, PASSO, DAGSRC (caminho do dag.c),
WORK (pontos de verificacao), OUT (saidas pequenas), PRAZO_H (para de comecar L novo depois disso).
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor

R = int(os.environ.get("R", "7"))
LS = [int(x) for x in os.environ.get("LS", "16,12,10,8").split(",")]
JOBS = int(os.environ.get("JOBS", "2"))
PASSO = int(os.environ.get("PASSO", "2"))
DAGSRC = os.environ["DAGSRC"]
WORK = os.environ["WORK"]
OUT = os.environ["OUT"]
PRAZO_H = float(os.environ.get("PRAZO_H", "11"))
SHA_DAG = "0a16e5aae6bc2f23a4f7cd0a94be143d8faccd39bace9ac0d69bbe654d0a534e"
T0 = time.time()

# N conhecidos. 6xL e 5xL, 3xL: os do exp. 18 (resume.py). 7xL: N mod 2^64 de
# ~/Dev/knight_tour/experiments/faixas_R7/g7.txt (tmR.c, mesma familia de codigo do tmE: nao e
# conferencia independente); 7x8 e 7x10 exatos (cabem em 64 bits).
CONHECIDOS = {
    (6, 6): 9862, (6, 7): 1067638, (6, 8): 55488142, (6, 10): 239187240144,
    (6, 12): 964730606632516, (6, 16): 16378998506224697063588,
    (3, 10): 16, (3, 12): 176, (5, 6): 8, (5, 8): 44202, (5, 10): 13311268,
    (7, 6): 1067638, (7, 8): 34524432316, (7, 10): 1250063279938854,
}
MOD64_7 = {12: 1456939057775566852, 14: 2987064776549805854, 16: 12231228204503870080,
           18: 16762353615622728044, 20: 12371679133643691298}

os.makedirs(WORK, exist_ok=True)
os.makedirs(OUT, exist_ok=True)
LOGF = open(os.path.join(OUT, f"log_{R}.txt"), "a")
_lk = threading.Lock()


def log(*a):
    s = f"[{time.time() - T0:8.0f}s] " + " ".join(str(x) for x in a)
    with _lk:
        print(s, flush=True)
        LOGF.write(s + "\n")
        LOGF.flush()


def maquina():
    try:
        mem = [l for l in open("/proc/meminfo") if l.startswith(("MemTotal", "MemAvailable"))]
    except OSError:
        mem = []
    du = shutil.disk_usage(WORK)
    log("nucleos", os.cpu_count(), "|", " ".join(m.strip() for m in mem), "| disco livre GB", du.free // 2**30)


def compila():
    h = hashlib.sha256(open(DAGSRC, "rb").read()).hexdigest()
    assert h == SHA_DAG, f"dag.c diferente do exp. 18: {h}"
    binp = os.path.join(WORK, "dag")
    r = subprocess.run(["gcc", "-O3", "-march=native", "-o", binp, DAGSRC], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    log("compilado", binp, "sha256 dag.c ok")
    return binp


def frente(binp, lmax):
    D = os.path.join(WORK, "B")
    os.makedirs(D, exist_ok=True)
    j0 = 0
    while j0 < lmax and os.path.exists(os.path.join(D, f"B_{j0 + 1}.bin")):
        j0 += 1
    if j0 >= lmax:
        log("frente: B_0..B_%d ja existem" % lmax)
        return D
    if j0 > 0 and not os.path.exists(os.path.join(D, f"B_{j0}.bin")):
        j0 = 0
    for j in range(j0, lmax):
        t = time.time()
        r = subprocess.run([binp, str(R), str(lmax), "frente", D, str(j), str(j + 1)], capture_output=True, text=True)
        LOGF.write(r.stderr)
        assert r.returncode == 0, f"frente falhou na coluna {j}: {r.stderr[-500:]}"
        log(f"frente col {j + 1}: {r.stderr.strip().splitlines()[-1]}  ({time.time() - t:.0f}s)")
    return D


def saida(L):
    return os.path.join(OUT, f"saida_{R}x{L}.txt")


def completo(L):
    return os.path.exists(saida(L)) and any(l.startswith("N ") for l in open(saida(L)))


def pedacos_feitos(L):
    """menor j ja coberto pela saida (linhas CAM com coluna j); L se nada."""
    if not os.path.exists(saida(L)):
        return L
    js = [int(l.split()[3]) for l in open(saida(L)) if l.startswith("CAM")]
    return min(js) if js else L


def tras(binp, DB, L, sozinho=None):
    """passada para tras de um L, em pedacos; devolve True se terminou."""
    if completo(L):
        log(f"{R}x{L}: ja completo")
        return True
    D = os.path.join(WORK, f"d{R}x{L}")
    os.makedirs(D, exist_ok=True)
    for j in range(L + 1):
        p = os.path.join(D, f"B_{j}.bin")
        if not os.path.exists(p):
            os.symlink(os.path.join(DB, f"B_{j}.bin"), p)
    j = pedacos_feitos(L)
    if j < L and not os.path.exists(os.path.join(D, f"C_{j}.bin")):   # saida sem ponto de verificacao: recomeca
        os.remove(saida(L))
        j = L
    while j > 0:
        if (time.time() - T0) / 3600 > PRAZO_H:
            log(f"{R}x{L}: prazo esgotado em j={j}")
            return False
        k = max(0, j - PASSO)
        t = time.time()
        ctx = sozinho if sozinho is not None else _nulo()
        with ctx:
            r = subprocess.run([binp, str(R), str(L), "tras", D, str(j), str(k)], capture_output=True, text=True)
        with open(os.path.join(OUT, f"log_{R}x{L}.txt"), "a") as f:
            f.write(r.stderr)
        if r.returncode != 0:
            log(f"{R}x{L}: pedaco {j}->{k} FALHOU (cod {r.returncode}): {r.stderr.strip()[-300:]}")
            return False
        with open(saida(L), "a") as f:
            f.write(r.stdout)
        ult = [l for l in r.stderr.strip().splitlines() if l.startswith("tras")]
        log(f"{R}x{L}: pedaco {j}->{k} ok ({time.time() - t:.0f}s) {ult[-1] if ult else ''}")
        for jj in range(k + 1, j + 1):   # C_{k+1..j} nao sao mais necessarios
            p = os.path.join(D, f"C_{jj}.bin")
            if os.path.exists(p) and jj != L:
                os.remove(p)
        j = k
    shutil.rmtree(D, ignore_errors=True)
    return True


class _nulo:
    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def resume(L):
    cam, N = {}, None
    for linha in open(saida(L)):
        p = linha.split()
        if p[0] == "CAM":
            cam[(int(p[3]), int(p[4]))] = tuple(int(x) for x in p[5:10])
        elif p[0] == "N":
            N = int(p[1])
    med = ["alc", "poda", "red", "zdd"]
    fr = {j: list(cam[(j, 0)][1:]) for j in range(L + 1) if (j, 0) in cam}
    mx = {m: max(v[1 + i] for v in cam.values()) for i, m in enumerate(med)}
    tot = {m: sum(v[1 + i] for v in cam.values() if v[0] == 1) for i, m in enumerate(med)}
    por_col = {j: {m: sum(cam[(j, t)][1 + i] for t in range(64) if (j, t) in cam and cam[(j, t)][0] == 1)
                   for i, m in enumerate(med)} for j in range(L)}
    max_col = {j: {m: max(cam[(j, t)][1 + i] for t in range(64) if (j, t) in cam) for i, m in enumerate(med)}
               for j in range(L)}
    conf = None
    if (R, L) in CONHECIDOS:
        conf = N == CONHECIDOS[(R, L)]
    elif R == 7 and L in MOD64_7:
        conf = (N % 2**64) == MOD64_7[L]
    elif R == 7 and L % 2 == 1:
        conf = N == 0
    return {"R": R, "L": L, "N": str(N), "N_confere": conf, "fronteiras": fr, "max_camada": mx,
            "total": tot, "por_coluna": por_col, "max_por_coluna": max_col}


def main():
    maquina()
    binp = compila()
    lmax = max(LS)
    DB = frente(binp, lmax)
    sozinho = threading.Lock()
    falhou = []

    def um(L):
        if not tras(binp, DB, L):
            falhou.append(L)

    with ThreadPoolExecutor(JOBS) as ex:
        list(ex.map(um, LS))
    for L in list(falhou):   # refaz sozinho (sem concorrencia de memoria)
        log(f"{R}x{L}: refazendo sozinho")
        falhou.remove(L)
        if not tras(binp, DB, L):
            falhou.append(L)
    res = {}
    for L in LS:
        if completo(L):
            res[f"{R}x{L}"] = resume(L)
            log(f"{R}x{L}: N = {res[f'{R}x{L}']['N']} confere = {res[f'{R}x{L}']['N_confere']}")
    res["_falhou"] = falhou
    res["_tempo_s"] = round(time.time() - T0)
    json.dump(res, open(os.path.join(OUT, f"resultados_{R}.json"), "w"), indent=1)
    if not falhou and os.environ.get("LIMPA", "1") == "1":
        shutil.rmtree(DB, ignore_errors=True)
    log("fim; falhou =", falhou)


if __name__ == "__main__":
    main()
