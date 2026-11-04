#!/usr/bin/env bash
# Benchmark oficial do loop de otimização. SOMENTE LEITURA.
# Uso: harness/bench.sh <variante> [--ref <variante>] [--rodadas R]
# Detalhes do contrato e dos critérios em harness/bench.py.
set -u
AQUI="$(cd "$(dirname "$0")" && pwd)"
EXP="$(dirname "$AQUI")"
RAIZ="$(cd "$EXP/../.." && pwd)"
[ $# -ge 1 ] || { echo "uso: $0 <variante> [--ref <variante>] [--rodadas R]"; exit 2; }

export PYTHONDONTWRITEBYTECODE=1 PYTHONHASHSEED=0
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMBA_NUM_THREADS=1

PY="${BENCH_PY:-$RAIZ/venv/bin/python}"
[ -x "$PY" ] || PY="$HOME/Dev/KnightMove/venv/bin/python"
CPU="${BENCH_CPU:-2}"
SAIDA="$EXP/resultados/$(date +%Y%m%d_%H%M%S)_$1.json"

exec taskset -c "$CPU" "$PY" -I -B "$AQUI/bench.py" "$@" --saida "$SAIDA"
