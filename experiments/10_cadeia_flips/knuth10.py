"""knuth10.py — Rodadas independentes do estimador de Knuth do repositório
(experiments/08_heuristicas/tour_count_estimator.py) no 10×10, para comparar a
consistência entre rodadas com a da interpolação.

Uso: python knuth10.py <semente> [M]
"""
# --- bootstrap: torna core/ importavel a partir de qualquer subpasta ---
import sys as _sys, pathlib as _pathlib
for _anc in _pathlib.Path(__file__).resolve().parents:
    if (_anc / "core").is_dir() and (_anc / "pyproject.toml").exists():
        _sys.path.insert(0, str(_anc / "core"))
        _sys.path.insert(0, str(_anc / "experiments" / "08_heuristicas"))
        break
# --- fim do bootstrap ---
import json
from tour_count_estimator import estimate_tour_count

AQUI = _pathlib.Path(__file__).resolve().parent
s = int(_sys.argv[1]); M = int(_sys.argv[2]) if len(_sys.argv) > 2 else 30000
r = estimate_tour_count(10, M=M, seed=s, verbose=False)
out = {k: (float(v) if isinstance(v, (int, float)) else v) for k, v in r.items() if k in
       ("log10_estimate", "cv", "ci_log10", "ci_boot_log10", "M")}
out["semente"] = s
print(json.dumps(out), flush=True)
json.dump(out, open(AQUI / "resultados" / f"knuth10_s{s}.json", "w"), indent=1)
