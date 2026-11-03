"""e5_lut_vs_finf.py — item 7: a LUT da híbrida muda a escolha de aresta?

A escolha de aresta dentro do vértice v* depende só da ORDEM das prioridades
|f(L) - 0,5| entre os níveis presentes e do valor inicial (f > 0,5). Se a
ordem e os valores iniciais coincidem entre a tabela f∞ (core) e a LUT
(híbrida) nos níveis do tabuleiro, as duas engines fazem exatamente as
mesmas fixações.

Compara, para n = 6..24, a ordem nos níveis L = 0..n/2-1. Empates contam:
com `pri > best_pri` estrito, vence a primeira aresta na ordem de adj_edges,
então duas tabelas com a mesma ordem estrita e os mesmos empates são
equivalentes.

Saída: data/e5_lut_vs_finf.json
"""

# --- bootstrap: torna core/ importavel a partir de qualquer subpasta ---
import sys as _sys, pathlib as _pathlib
for _anc in _pathlib.Path(__file__).resolve().parents:
    if (_anc / "core").is_dir() and (_anc / "pyproject.toml").exists():
        _sys.path.insert(0, str(_anc / "core"))
        break
# --- fim do bootstrap ---

import json

import knight_tours as kt
import knight_tours_hybrid as kth

SAIDA = _pathlib.Path(__file__).resolve().parent / 'data' / 'e5_lut_vs_finf.json'


def chave(pri_fun, niveis):
    """Ordem (com empates) dos níveis por prioridade decrescente + valor inicial."""
    pr = {L: pri_fun(L) for L in niveis}
    ordem = sorted(niveis, key=lambda L: -pr[L][0])
    # relação de ordem entre pares: '>', '=', '<'
    rel = {(a, b): ('>' if pr[a][0] > pr[b][0] else
                    '=' if pr[a][0] == pr[b][0] else '<')
           for a in niveis for b in niveis if a < b}
    return ordem, rel, {L: pr[L][1] for L in niveis}, {L: pr[L][0] for L in niveis}


def main():
    linhas = []
    for n in range(6, 25, 2):
        niveis = list(range(n // 2))
        o1, r1, v1, p1 = chave(kt.edge_priority, niveis)
        o2, r2, v2, p2 = chave(kth.edge_priority, niveis)
        igual = (r1 == r2) and (v1 == v2)
        difs = [f'L{a} vs L{b}: finf {r1[(a, b)]} / LUT {r2[(a, b)]}'
                for (a, b) in r1 if r1[(a, b)] != r2[(a, b)]]
        linhas.append({'n': n, 'ordem_finf': o1, 'ordem_lut': o2,
                       'mesma_escolha': igual, 'diferencas': difs,
                       'pri_finf': p1, 'pri_lut': p2})
        print(f"n={n:2d} igual={igual} finf={o1} lut={o2} "
              f"{'; '.join(difs[:4])}")
    SAIDA.parent.mkdir(exist_ok=True)
    SAIDA.write_text(json.dumps(linhas, indent=1, ensure_ascii=False))
    print(f'-> {SAIDA}')


if __name__ == '__main__':
    main()
