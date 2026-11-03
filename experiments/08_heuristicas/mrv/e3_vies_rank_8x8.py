"""e3_vies_rank_8x8.py — item 6: viés dos primeiros K tours (Seção 4.1.1).

Rank GF(2) dos vetores de arestas dos primeiros K = 20 000 tours que o
backtracking devolve no 8×8, atual vs. MRV, várias sementes. O valor
esperado para um ensemble sem viés é dim Ham(8) = beta_1(8) - Q = 105 - 3 = 102.
Também registra a curva rank(k) em k = 100, 1000, 5000, 20000.

Saída: data/e3_vies_rank_8x8.json
"""

# --- bootstrap: torna core/ importavel a partir de qualquer subpasta ---
import sys as _sys, pathlib as _pathlib
for _anc in _pathlib.Path(__file__).resolve().parents:
    if (_anc / "core").is_dir() and (_anc / "pyproject.toml").exists():
        _sys.path.insert(0, str(_anc / "core"))
        break
# --- fim do bootstrap ---
_sys.path.insert(0, str(_pathlib.Path(__file__).resolve().parent))

import json
import time

import knight_tours as kt
import variantes as va
from ambiente import ambiente

N = 8
K = 20_000
SEMENTES = [0, 1, 2, 3, 4]
MARCOS = (100, 1000, 5000, 20_000)
ESPERADO = 102
SAIDA = _pathlib.Path(__file__).resolve().parent / 'data' / 'e3_vies_rank_8x8.json'


def rank_incremental(vetores, marcos):
    """Rank GF(2) de bitmasks (int), registrado nos marcos."""
    base = {}            # bit líder -> vetor
    curva = {}
    for i, x in enumerate(vetores, 1):
        while x:
            b = x.bit_length() - 1
            if b in base:
                x ^= base[b]
            else:
                base[b] = x
                break
        if i in marcos:
            curva[i] = len(base)
    return len(base), curva


def main():
    ctx = kt.build_graph(N)
    idx = {(int(u), int(w)): e for e, (u, w) in enumerate(ctx['edge_endpoints'])}
    beta1 = ctx['E'] - ctx['V'] + 1

    def mascara(t):
        m = 0
        for i in range(len(t)):
            u, w = int(t[i]), int(t[(i + 1) % len(t)])
            m |= 1 << idx[(min(u, w), max(u, w))]
        return m

    res = {'ambiente': ambiente(), 'N': N, 'K': K, 'beta1': beta1,
           'esperado': ESPERADO, 'linhas': []}
    for var in (va.ATUAL, va.MRV):
        for s in SEMENTES:
            t0 = time.perf_counter()
            with va.trocar(kt, var):
                tours = kt.knight_tours(N, K, seed=s)
            dt = time.perf_counter() - t0
            assert len(tours) == K
            r, curva = rank_incremental([mascara(t) for t in tours], set(MARCOS))
            res['linhas'].append({'variante': var, 'semente': s, 'rank': r,
                                  'curva': curva, 't_s': dt})
            print(f"{var:5s} s={s} rank={r} curva={curva} t={dt:.1f}s",
                  flush=True)
    SAIDA.parent.mkdir(exist_ok=True)
    SAIDA.write_text(json.dumps(res, indent=1, ensure_ascii=False))
    print(f'-> {SAIDA}')


if __name__ == '__main__':
    main()
