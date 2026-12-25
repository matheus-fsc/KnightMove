"""bench.py -- Fase 3: passeios DISTINTOS por segundo, todos os métodos, mesmo núcleo.

Protocolo: para cada tabuleiro e método em C, 10 execuções de 3 s com sementes 1..10
(30 s por método e tabuleiro no total), cada uma presa a um núcleo com `taskset`. A taxa
de uma execução é (passeios distintos na execução) / (duração da janela). Mediana e
percentis 10 e 90 são sobre as 10 execuções. Tempo de montagem de tabelas (LUT do
patching) fica fora da janela e é registrado à parte. O solver Python é determinístico
(não tem semente): roda uma vez por 30 s.

Extras: uma execução única de 30 s do `bt` e do `dnc` em 50x50 e 100x100, para dizer
se terminam (acham algum passeio) em 30 s.

Uso: python bench.py dir_binarios saida.jsonl [nucleo]
Os binários: patching, warnsdorff27, gerador (ver compilar.sh).
"""
import json
import subprocess
import sys
from pathlib import Path

TABS = [6, 8, 10, 12, 16, 20, 30, 50, 100]
SEMENTES = range(1, 11)
SEG = 3.0


def kv(linha):
    out = {}
    for tok in linha.split():
        if "=" in tok:
            k, v = tok.split("=", 1)
            try:
                out[k] = float(v) if any(c in v for c in ".e") or v.lstrip("-").isdigit() else v
            except ValueError:
                out[k] = v
    return out


def roda(cmd, prazo):
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=prazo)
        linhas = [ln for ln in p.stdout.splitlines() if "=" in ln]
        return kv(linhas[-1]) if linhas else {"erro": p.stderr[-300:]}
    except subprocess.TimeoutExpired:
        return {"erro": "estourou prazo duro"}


def main():
    b = Path(sys.argv[1])
    saida = Path(sys.argv[2])
    nucleo = sys.argv[3] if len(sys.argv) > 3 else "2"
    ts = ["taskset", "-c", nucleo]
    py = str(Path(__file__).resolve().parents[2] / "venv" / "bin" / "python")
    feitos = set()
    if saida.exists():
        for ln in saida.read_text().splitlines():
            d = json.loads(ln)
            feitos.add((d["rotulo"], d["n"], d["semente"]))
    f = saida.open("a")

    def grava(rotulo, n, sem, cmd, prazo, conv=None):
        if (rotulo, n, sem) in feitos:
            return
        d = roda(ts + cmd, prazo)
        if conv:
            conv(d)
        d.update(rotulo=rotulo, n=n, semente=sem)
        f.write(json.dumps(d) + "\n")
        f.flush()
        print(rotulo, n, sem, d.get("taxa"), d.get("erro", ""), flush=True)

    def conv_gerador(d):
        if "tours" in d and "t" in d:
            d["distintos"] = d["tours"]
            d["seg"] = d["t"]
            d["taxa"] = d["tours"] / d["t"] if d["t"] > 0 else 0.0
            d["falhas_checador"] = 0   # o gerador confere completo() antes de contar

    for n in TABS:
        for sem in SEMENTES:
            s = str(sem)
            for var in ("reinicio", "neutro", "cadeia"):
                grava(f"patching_{var}", n, sem, [str(b / "patching"), str(n), str(n), str(SEG), s, var, "1" if var == "cadeia" else "0", "1000"], SEG + 60)
            grava("warnsdorff", n, sem, [str(b / "warnsdorff27"), str(n), str(n), str(SEG), s], SEG + 60)
            grava("bt_c", n, sem, [str(b / "gerador"), str(n), "8000000", s, str(SEG), "bt"], SEG + 60, conv_gerador)
            grava("dnc_c", n, sem, [str(b / "gerador"), str(n), "8000000", s, str(SEG), "dnc"], SEG + 60, conv_gerador)
        grava("python_incremental_subtour", n, 0, [py, str(Path(__file__).resolve().parent / "bench_python.py"), str(n), "30"], 200)
    for n in (50, 100):
        grava("bt_c_30s", n, 0, [str(b / "gerador"), str(n), "8000000", "0", "30", "bt"], 120, conv_gerador)
        grava("dnc_c_30s", n, 0, [str(b / "gerador"), str(n), "8000000", "0", "30", "dnc"], 120, conv_gerador)
    f.close()


if __name__ == "__main__":
    main()
