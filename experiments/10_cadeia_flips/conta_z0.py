"""conta_z0.py — Contagem EXATA de tours fechados que evitam um conjunto de arestas A.

Usa as engines de core/knight_tours.py (propagação de grau 2 + union-find de
sub-ciclos), sem limite de tempo. Para paralelizar, desce a árvore de busca até
ter >= `alvo_sub` subproblemas e distribui as subárvores num Pool de processos;
a soma das contagens das subárvores é a contagem total (as subárvores são
disjuntas: cada uma fixa um prefixo diferente de decisões).

Também escolhe A por ordem gulosa (como no handoff): embaralha as arestas fora
dos cantos e só aceita uma aresta se proibi-la não gera contradição na propagação.

Uso:
  python conta_z0.py verifica8             # reconta Z(0) do 8×8 com o A do handoff
  python conta_z0.py escolhe <n> <semente> <k_ini> <k_passo> <limite_s>
"""
# --- bootstrap: torna core/ importavel a partir de qualquer subpasta ---
import sys as _sys, pathlib as _pathlib
for _anc in _pathlib.Path(__file__).resolve().parents:
    if (_anc / "core").is_dir() and (_anc / "pyproject.toml").exists():
        _sys.path.insert(0, str(_anc / "core"))
        break
# --- fim do bootstrap ---

import json
import multiprocessing as mp
import random
import time

import numpy as np

import knight_tours as kt

AQUI = _pathlib.Path(__file__).resolve().parent


def _estado_com_A(n, A_lista, B_lista=()):
    """Estado inicial com as arestas de A proibidas. Retorna (ctx, st) ou (ctx, None) se contraditório."""
    ctx = kt.build_graph(n)
    st = kt.State(ctx["V"], ctx["E"])
    s = kt._propagate_initial(st, ctx)
    if s in (kt.CONTRADICTION, kt.SUBTOUR):
        return ctx, None
    for e in A_lista:
        if st.fixed[e] == kt.INACTIVE:
            continue
        if st.fixed[e] == kt.ACTIVE:
            return ctx, None
        s = kt.fix_and_propagate(st, ctx, e, 0)
        if s in (kt.CONTRADICTION, kt.SUBTOUR):
            return ctx, None
    for e in B_lista:                      # arestas forçadas
        if st.fixed[e] == kt.ACTIVE:
            continue
        if st.fixed[e] == kt.INACTIVE:
            return ctx, None
        s = kt.fix_and_propagate(st, ctx, e, 1)
        if s in (kt.CONTRADICTION, kt.SUBTOUR):
            return ctx, None
    return ctx, st


class _Tempo(Exception):
    pass


def _conta_subarvore(st, ctx, rng, limite=None, t0=None):
    """Conta os tours completos abaixo de st (backtracking exaustivo, mesma regra de ramificação do core)."""
    cnt = 0
    pilha_rec = []

    def bt():
        nonlocal cnt
        if limite is not None and time.time() - t0 > limite:
            raise _Tempo
        e, fv = kt._choose_next_edge(st, ctx, rng)
        if e == -1:
            if kt._is_complete_tour(st, ctx):
                cnt += 1
            return
        for v in (fv, 1 - fv):
            sn = st.snapshot()
            x = kt.fix_and_propagate(st, ctx, e, v)
            if x == kt.OK:
                bt()
            elif x == kt.COMPLETE_TOUR and kt._is_complete_tour(st, ctx):
                cnt += 1
            st.restore(sn)

    bt()
    return cnt


def _prefixos(n, A_lista, alvo_sub, B_lista=()):
    """Expande a árvore em largura até ter >= alvo_sub nós abertos. Retorna (contagem já fechada, lista de prefixos)."""
    ctx, st = _estado_com_A(n, A_lista, B_lista)
    if st is None:
        return 0, []
    rng = np.random.default_rng(0)
    fechados = 0
    fronteira = [[]]  # cada prefixo = lista de (aresta, valor)
    while 0 < len(fronteira) < alvo_sub:
        nova = []
        for pref in fronteira:
            _, s2 = _estado_com_A(n, A_lista, B_lista)
            ok = True
            for e, v in pref:
                x = kt.fix_and_propagate(s2, ctx, e, v)
                if x != kt.OK:
                    ok = False
                    break
            assert ok
            e, fv = kt._choose_next_edge(s2, ctx, rng)
            if e == -1:
                fechados += int(kt._is_complete_tour(s2, ctx))
                continue
            for v in (fv, 1 - fv):
                sn = s2.snapshot()
                x = kt.fix_and_propagate(s2, ctx, e, v)
                if x == kt.OK:
                    nova.append(pref + [(int(e), int(v))])
                elif x == kt.COMPLETE_TOUR and kt._is_complete_tour(s2, ctx):
                    fechados += 1
                s2.restore(sn)
        fronteira = nova
    return fechados, fronteira


def _trabalho(args):
    n, A_lista, B_lista, pref, limite = args
    ctx, st = _estado_com_A(n, A_lista, B_lista)
    for e, v in pref:
        x = kt.fix_and_propagate(st, ctx, e, v)
        assert x == kt.OK
    t0 = time.time()
    try:
        return _conta_subarvore(st, ctx, np.random.default_rng(0), limite, t0)
    except _Tempo:
        return None


def conta_evitando(n, A_lista, processos=16, alvo_sub=256, limite=None, B_lista=()):
    """Z(0) exato = nº de tours fechados sem nenhuma aresta de A e com todas as de B.
    None se estourar `limite` (s, por subárvore)."""
    fechados, prefs = _prefixos(n, A_lista, alvo_sub, B_lista)
    if not prefs:
        return fechados
    with mp.Pool(processos) as pool:
        partes = pool.map(_trabalho, [(n, A_lista, B_lista, p, limite) for p in prefs], chunksize=1)
    if any(p is None for p in partes):
        return None
    return fechados + sum(partes)


BIN_C = AQUI / "c" / "conta_z0"


def conta_evitando_c(n, A_lista, processos=16, D=14, limite=None, B_lista=()):
    """Z(0) exato pelo contador em C (c/conta_z0.c), repartido em `processos` processos:
    tours sem nenhuma aresta de A e com todas as arestas de B.
    Retorna (Z0, segundos) ou (None, segundos) se estourar `limite` (s)."""
    import subprocess
    import tempfile
    if not BIN_C.exists() or BIN_C.stat().st_mtime < (BIN_C.parent / "conta_z0.c").stat().st_mtime:
        subprocess.run(["gcc", "-O3", "-march=native", "-o", str(BIN_C), str(BIN_C) + ".c"], check=True)
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as f:
        f.write(" ".join([str(e) for e in A_lista] + [f"+{e}" for e in B_lista]))
        arq = f.name
    t0 = time.time()
    ps = [subprocess.Popen([str(BIN_C), str(n), arq, str(i), str(processos), str(D)],
                           stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
          for i in range(processos)]
    total = 0
    try:
        for p in ps:
            out, _ = p.communicate(timeout=None if limite is None else max(1, limite - (time.time() - t0)))
            total += int(out.strip())
    except subprocess.TimeoutExpired:
        for p in ps:
            p.kill()
        return None, time.time() - t0
    finally:
        _pathlib.Path(arq).unlink(missing_ok=True)
    return total, time.time() - t0


def ordem_gulosa(n, semente):
    """Arestas fora dos cantos, embaralhadas; aceita só as que podem ser proibidas sem contradição na propagação."""
    ctx = kt.build_graph(n)
    rng = random.Random(semente)
    cantos = {0, n - 1, n * (n - 1), n * n - 1}
    cand = [e for e, (u, w) in enumerate(ctx["edge_endpoints"]) if int(u) not in cantos and int(w) not in cantos]
    rng.shuffle(cand)
    st = kt.State(ctx["V"], ctx["E"])
    kt._propagate_initial(st, ctx)
    ordem = []
    for e in cand:
        if st.fixed[e] != kt.FREE:
            continue
        sn = st.snapshot()
        x = kt.fix_and_propagate(st, ctx, e, 0)
        if x == kt.OK:
            ordem.append(e)
        else:
            st.restore(sn)
    return ordem


if __name__ == "__main__":
    if _sys.argv[1] == "verifica8":
        import pickle
        P = pickle.load(open(AQUI / "dados" / "interp8_prep.pkl", "rb"))
        t0 = time.time()
        z = conta_evitando(8, P["A_lista"])
        print(f"8×8, |A|={len(P['A_lista'])}: Z(0) = {z}  (handoff: {P['Z0']})  {'BATE' if z == P['Z0'] else 'DIVERGE'}  ({time.time()-t0:.0f}s)")
    elif _sys.argv[1] == "cruzada":
        # cruzada <prep.json>: conta Z(0) com o core em Python e compara com o valor do contador em C
        P = json.load(open(_sys.argv[2]))
        t0 = time.time()
        z = conta_evitando(P["n"], P["A_lista"], B_lista=P.get("B_lista", []))
        print(f"[Python core] {P['n']}×{P['n']}, |A|={len(P['A_lista'])}, |B|={len(P.get('B_lista', []))}: "
              f"Z(0) = {z}   C: {P['Z0']}   {'BATE' if z == P['Z0'] else 'DIVERGE'}  ({time.time()-t0:.0f}s)")
    elif _sys.argv[1] == "verifica8c":
        import pickle
        P = pickle.load(open(AQUI / "dados" / "interp8_prep.pkl", "rb"))
        z, dt = conta_evitando_c(8, P["A_lista"])
        print(f"[C] 8×8, |A|={len(P['A_lista'])}: Z(0) = {z}  (handoff: {P['Z0']})  {'BATE' if z == P['Z0'] else 'DIVERGE'}  ({dt:.1f}s)")
    elif _sys.argv[1] == "sondac":
        # sondac n semente k1,k2,... limite_s : como `sonda`, com o contador em C
        n, semente = int(_sys.argv[2]), int(_sys.argv[3])
        ks = [int(x) for x in _sys.argv[4].split(",")]
        limite = int(_sys.argv[5])
        ordem = ordem_gulosa(n, semente)
        print(f"{n}×{n}: {len(ordem)} arestas na ordem gulosa (semente {semente})", flush=True)
        for k in ks:
            z, dt = conta_evitando_c(n, ordem[:k], limite=limite)
            print(f"  |A|={k}: Z(0)={z}  ({dt:.0f}s)", flush=True)
            if z is not None:
                json.dump({"n": n, "semente": semente, "A_lista": [int(e) for e in ordem[:k]], "Z0": z},
                          open(AQUI / "dados" / f"prep_{n}_s{semente}_k{k}.json", "w"))
    elif _sys.argv[1] == "sonda":
        # sonda n semente k1,k2,... limite_s : conta Z(0) para cada |A| = k da lista (sem parar no primeiro)
        n, semente = int(_sys.argv[2]), int(_sys.argv[3])
        ks = [int(x) for x in _sys.argv[4].split(",")]
        limite = int(_sys.argv[5])
        ordem = ordem_gulosa(n, semente)
        print(f"{n}×{n}: {len(ordem)} arestas na ordem gulosa (semente {semente})", flush=True)
        for k in ks:
            t0 = time.time()
            z = conta_evitando(n, ordem[:k], limite=limite)
            print(f"  |A|={k}: Z(0)={z}  ({time.time()-t0:.0f}s)", flush=True)
            if z is not None:
                json.dump({"n": n, "semente": semente, "A_lista": [int(e) for e in ordem[:k]], "Z0": z},
                          open(AQUI / "dados" / f"prep_{n}_s{semente}_k{k}.json", "w"))
    elif _sys.argv[1] == "escolhe":
        n, semente, k_ini, k_passo, limite = (int(x) for x in _sys.argv[2:7])
        ordem = ordem_gulosa(n, semente)
        print(f"{n}×{n}: {len(ordem)} arestas na ordem gulosa (semente {semente})", flush=True)
        t0 = time.time()
        for k in range(k_ini, len(ordem), k_passo):
            z = conta_evitando(n, ordem[:k], limite=limite)
            print(f"  |A|={k}: Z(0)={z}  ({time.time()-t0:.0f}s)", flush=True)
            if z is not None:
                json.dump({"n": n, "semente": semente, "A_lista": [int(e) for e in ordem[:k]], "Z0": z},
                          open(AQUI / "dados" / f"prep_{n}_s{semente}_k{k}.json", "w"))
                if z <= 10_000_000:
                    break
