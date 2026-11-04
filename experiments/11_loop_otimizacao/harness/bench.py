"""bench.py — benchmark oficial do loop de otimização. SOMENTE LEITURA para o loop.

Uso (via bench.sh):
    bench.sh <candidata> [--ref <variante>] [--rodadas R] [--saida arq.json]

Contrato de uma variante <nome>:
    experiments/11_loop_otimizacao/variantes/<nome>.py define
        resolver(n, K, seed) -> (tours, nos)
    tours: lista de sequências de n² vértices (v = linha*n + coluna), tour fechado.
    nos:   inteiro, nós de busca. Definição de referência: uma tentativa de
           fixar um valor numa aresta de ramificação (chamada de fix_and_propagate).
    O nome `baseline` é reservado: aponta para harness/referencia.py (core/ intocado).

A referência padrão é a variante registrada em BASELINE.json ("variante").
Tudo é medido nesta mesma execução, candidata e referência intercaladas,
cada medição num processo novo (sem cache em memória entre execuções).

Verificação feita AQUI, sem confiar na variante nem em core/:
  - 6×6 exaustivo (K = 10^6) nas SEMENTES_6: cada tour é ciclo hamiltoniano
    fechado do cavalo, sem repetição como ciclo não direcionado, e o total
    de ciclos distintos é 9862.
  - 8×8 amostra (K = K_8 por semente) nas SEMENTES_8: K tours válidos e distintos.

Critérios (PROMPT_LOOP.md):
  ganho  : (nós 6×6 <= 95% da ref E mediana de tempo <= 102% da ref), OU
           (mediana de tempo <= 95% da ref E máx da candidata < mín da ref)
  escala : nós/tour 8×8 <= 102% da ref

Saída: resumo legível, JSON em --saida e duas linhas finais:
    CORRECAO: OK | FALHA
    CRITERIOS: ATENDIDOS | NAO_ATENDIDOS (<motivo>)
Código de saída: 0 = candidata correta; 1 = candidata incorreta;
                 2 = referência incorreta ou erro de execução.
"""

import argparse
import importlib.util
import json
import os
import pathlib
import platform
import statistics
import subprocess
import sys
import time

AQUI = pathlib.Path(__file__).resolve().parent          # .../11_loop_otimizacao/harness
EXP = AQUI.parent                                       # .../11_loop_otimizacao
RAIZ = EXP.parents[1]                                   # raiz do repositório
VARIANTES = EXP / 'variantes'

def _sementes(var, padrao):
    v = os.environ.get(var, '').strip()
    return [int(x) for x in v.replace(',', ' ').split()] if v else padrao


TOTAL_6 = 9862
# Sementes de desenvolvimento. Na verificação final o loop.sh passa sementes
# sorteadas na hora (BENCH_SEMENTES_6 / BENCH_SEMENTES_8), que nenhum agente vê.
SEMENTES_6 = _sementes('BENCH_SEMENTES_6', [0, 1, 2, 42])
K_INF = 10**6
SEMENTES_8 = _sementes('BENCH_SEMENTES_8', [0, 1, 2, 3, 4])
K_8 = 4000
GANHO = 0.95
ESCALA = 1.02
TEMPO_MAX = 1.02   # ganho só em nós exige mediana de tempo <= 102% da referência
TIMEOUT_TAREFA = 1800

MOVES = {(-2, -1), (-2, 1), (-1, -2), (-1, 2), (1, -2), (1, 2), (2, -1), (2, 1)}


# ---------------------------------------------------------------------------
# Carga da variante e verificação independente
# ---------------------------------------------------------------------------

def _carregar(nome):
    for p in (RAIZ / 'core', RAIZ / 'solvers', VARIANTES):
        if str(p) not in sys.path:
            sys.path.insert(0, str(p))
    if nome == 'baseline':
        arq = AQUI / 'referencia.py'
    else:
        if not nome.replace('_', '').isalnum():
            raise SystemExit(f'nome de variante inválido: {nome!r}')
        arq = VARIANTES / f'{nome}.py'
        if not arq.is_file():
            raise SystemExit(f'variante não encontrada: {arq}')
    spec = importlib.util.spec_from_file_location(f'variante_{nome}', arq)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    if not callable(getattr(mod, 'resolver', None)):
        raise SystemExit(f'{arq} não define resolver(n, K, seed)')
    return mod.resolver


def _ciclo(tour, n):
    """Chave canônica do ciclo não direcionado, ou None se o tour é inválido."""
    V = n * n
    t = [int(x) for x in tour]
    if len(t) != V or len(set(t)) != V or min(t) < 0 or max(t) >= V:
        return None
    arestas = []
    for i in range(V):
        u, w = t[i], t[(i + 1) % V]
        (ru, cu), (rw, cw) = divmod(u, n), divmod(w, n)
        if (rw - ru, cw - cu) not in MOVES:
            return None
        arestas.append((u, w) if u < w else (w, u))
    return tuple(sorted(arestas))


def _verificar(tours, n):
    chaves = [_ciclo(t, n) for t in tours]
    invalidos = sum(c is None for c in chaves)
    distintos = len({c for c in chaves if c is not None})
    return len(tours), invalidos, distintos


# ---------------------------------------------------------------------------
# Trabalhador: roda uma tarefa num processo novo e imprime JSON
# ---------------------------------------------------------------------------

def trabalhador(nome, tarefa):
    resolver = _carregar(nome)
    resolver(6, 20, 999)                      # aquecimento (JIT, imports)
    if tarefa == 'tempo6':
        t0 = time.perf_counter()
        totais = [len(resolver(6, K_INF, s)[0]) for s in SEMENTES_6]
        dt = time.perf_counter() - t0
        out = {'tempo_s': dt, 'tours': totais}
    elif tarefa == 'correcao6':
        out = {'sementes': []}
        for s in SEMENTES_6:
            tours, nos = resolver(6, K_INF, s)
            total, inv, dist = _verificar(tours, 6)
            out['sementes'].append({'semente': s, 'tours': total, 'invalidos': inv,
                                    'distintos': dist, 'nos': int(nos)})
    elif tarefa == 'amostra8':
        out = {'sementes': []}
        for s in SEMENTES_8:
            tours, nos = resolver(8, K_8, s)
            total, inv, dist = _verificar(tours, 8)
            out['sementes'].append({'semente': s, 'tours': total, 'invalidos': inv,
                                    'distintos': dist, 'nos': int(nos)})
    else:
        raise SystemExit(f'tarefa desconhecida: {tarefa}')
    print('@@RESULTADO@@' + json.dumps(out))


def _rodar(nome, tarefa):
    cmd = [sys.executable, '-I', '-B', str(AQUI / 'bench.py'), '--trabalhador', nome, tarefa]
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=TIMEOUT_TAREFA)
    except subprocess.TimeoutExpired:
        return None, f'{nome}/{tarefa}: timeout de {TIMEOUT_TAREFA}s'
    for linha in p.stdout.splitlines():
        if linha.startswith('@@RESULTADO@@'):
            return json.loads(linha[len('@@RESULTADO@@'):]), None
    return None, f'{nome}/{tarefa}: falhou (rc={p.returncode})\n{p.stderr[-2000:]}'


# ---------------------------------------------------------------------------
# Orquestração
# ---------------------------------------------------------------------------

def _medir_correcao(nome):
    r6, err = _rodar(nome, 'correcao6')
    if err:
        return None, err
    r8, err = _rodar(nome, 'amostra8')
    if err:
        return None, err
    falhas = []
    for x in r6['sementes']:
        if not (x['tours'] == TOTAL_6 and x['invalidos'] == 0 and x['distintos'] == TOTAL_6):
            falhas.append(f"6×6 semente {x['semente']}: {x['tours']} tours, "
                          f"{x['distintos']} distintos, {x['invalidos']} inválidos")
    for x in r8['sementes']:
        if not (x['tours'] == K_8 and x['invalidos'] == 0 and x['distintos'] == K_8):
            falhas.append(f"8×8 semente {x['semente']}: {x['tours']} tours, "
                          f"{x['distintos']} distintos, {x['invalidos']} inválidos")
    tours8 = sum(x['tours'] for x in r8['sementes'])
    return {
        'correcao6': r6['sementes'],
        'amostra8': r8['sementes'],
        'nos6_total': sum(x['nos'] for x in r6['sementes']),
        'nos_por_tour8': (sum(x['nos'] for x in r8['sementes']) / tours8) if tours8 else None,
        'falhas': falhas,
    }, None


def _resumo_tempo(ts):
    return {'mediana_s': statistics.median(ts), 'min_s': min(ts), 'max_s': max(ts), 'todos_s': ts}


def _commit():
    try:
        return subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=RAIZ, text=True).strip()
    except Exception:
        return None


def _ref_padrao():
    arq = EXP / 'BASELINE.json'
    try:
        return json.loads(arq.read_text())['variante']
    except Exception:
        return 'baseline'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('candidata')
    ap.add_argument('--ref', default=None)
    ap.add_argument('--rodadas', type=int, default=5)
    ap.add_argument('--saida', default=None)
    a = ap.parse_args()
    ref = a.ref or _ref_padrao()
    cand = a.candidata

    print(f'== bench: candidata={cand}  referência={ref}  rodadas={a.rodadas}')
    print(f'   afinidade de CPU: {sorted(os.sched_getaffinity(0))}  commit: {_commit()}')

    res = {'candidata': cand, 'referencia': ref, 'data': time.strftime('%Y-%m-%d %H:%M:%S'),
           'commit': _commit(), 'python': platform.python_version(),
           'afinidade': sorted(os.sched_getaffinity(0)), 'rodadas': a.rodadas,
           'sementes_6': SEMENTES_6, 'sementes_8': SEMENTES_8, 'K_8': K_8}

    medidas = {}
    for nome in dict.fromkeys([ref, cand]):
        print(f'-- correção e nós: {nome}', flush=True)
        m, err = _medir_correcao(nome)
        if err:
            print(err)
            print('CORRECAO: FALHA' if nome == cand else 'CORRECAO: REFERENCIA_FALHOU')
            print(f'CRITERIOS: NAO_ATENDIDOS (erro de execução em {nome})')
            return 1 if nome == cand else 2
        medidas[nome] = m

    tempos = {ref: [], cand: []}
    ordem = [ref, cand] if ref != cand else [ref]
    for r in range(a.rodadas):
        for nome in (ordem if r % 2 == 0 else ordem[::-1]):
            t, err = _rodar(nome, 'tempo6')
            if err or any(x != TOTAL_6 for x in t['tours']):
                print(err or f'{nome}: contagem diferente de {TOTAL_6} na medição de tempo: {t["tours"]}')
                medidas[nome]['falhas'].append('falha na medição de tempo')
                break
            tempos[nome].append(t['tempo_s'])
            print(f'   rodada {r + 1} {nome}: {t["tempo_s"]:.3f}s', flush=True)
    for nome in medidas:
        if not medidas[nome]['falhas']:
            medidas[nome]['tempo6'] = _resumo_tempo(tempos[nome])

    res['medidas'] = medidas
    mc, mr = medidas[cand], medidas[ref]

    def linha(rotulo, x, y, fmt):
        print(f'   {rotulo:<28} {fmt(x):>14}  →  {fmt(y):>14}')

    print(f'\n== resultado ({ref} → {cand})')
    for nome in dict.fromkeys([ref, cand]):
        for x in medidas[nome]['correcao6']:
            print(f"   6×6 {nome} semente {x['semente']}: {x['distintos']} ciclos distintos, "
                  f"{x['invalidos']} inválidos, {x['nos']} nós")
    linha('nós 6×6 (soma das sementes)', mr['nos6_total'], mc['nos6_total'], str)
    linha('nós/tour 8×8', mr['nos_por_tour8'], mc['nos_por_tour8'], lambda v: f'{v:.4f}')
    if 'tempo6' in mr and 'tempo6' in mc:
        f = lambda t: f"{t['mediana_s']:.3f} [{t['min_s']:.3f}, {t['max_s']:.3f}]"
        linha('tempo 6×6 mediana [mín,máx]', mr['tempo6'], mc['tempo6'], f)

    if mr['falhas']:
        for x in mr['falhas']:
            print('   referência:', x)
        print('CORRECAO: REFERENCIA_FALHOU')
        print('CRITERIOS: NAO_ATENDIDOS (referência incorreta)')
        _gravar(a.saida, res)
        return 2

    motivos = []
    correta = not mc['falhas']
    for x in mc['falhas']:
        print('   FALHA:', x)
    if correta:
        d_nos = mc['nos6_total'] / mr['nos6_total'] - 1
        tc, tr = mc['tempo6'], mr['tempo6']
        d_t = tc['mediana_s'] / tr['mediana_s'] - 1
        ganho_nos = (mc['nos6_total'] <= GANHO * mr['nos6_total']
                     and tc['mediana_s'] <= TEMPO_MAX * tr['mediana_s'])
        ganho_t = tc['mediana_s'] <= GANHO * tr['mediana_s'] and tc['max_s'] < tr['min_s']
        escala = mc['nos_por_tour8'] <= ESCALA * mr['nos_por_tour8']
        d_esc = mc['nos_por_tour8'] / mr['nos_por_tour8'] - 1
        print(f'   Δ nós 6×6: {d_nos:+.2%}   Δ mediana de tempo: {d_t:+.2%}   '
              f'Δ nós/tour 8×8: {d_esc:+.2%}')
        if not (ganho_nos or ganho_t):
            if mc['nos6_total'] <= GANHO * mr['nos6_total']:
                motivos.append(f'ganho em nós, mas o tempo piorou {d_t:+.2%} (limite +2%)')
            else:
                motivos.append('sem ganho de 5% em nós nem em tempo sem sobreposição')
        if not escala:
            motivos.append(f'escala 8×8 piorou {d_esc:+.2%}')
        res['criterios'] = {'delta_nos6': d_nos, 'delta_tempo6': d_t, 'delta_nos_tour8': d_esc,
                            'ganho_nos': ganho_nos, 'ganho_tempo': ganho_t, 'escala': escala}
    else:
        motivos.append('candidata incorreta')

    res['correcao'] = 'OK' if correta else 'FALHA'
    res['criterios_atendidos'] = correta and not motivos
    _gravar(a.saida, res)
    print(f"CORRECAO: {res['correcao']}")
    print('CRITERIOS: ATENDIDOS' if res['criterios_atendidos']
          else f"CRITERIOS: NAO_ATENDIDOS ({'; '.join(motivos)})")
    return 0 if correta else 1


def _gravar(saida, res):
    if saida:
        p = pathlib.Path(saida)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(res, indent=2, ensure_ascii=False))
        print(f'   JSON: {p}')


if __name__ == '__main__':
    if len(sys.argv) >= 2 and sys.argv[1] == '--trabalhador':
        trabalhador(sys.argv[2], sys.argv[3])
    else:
        sys.exit(main())
