"""bench_python.py -- roda o solver Python de solvers/incremental_subtour/ (versão
`scaling_minimal_v2.MinimalV2`: backtracking + propagação R2 + detector de sub-ciclos
por union-find, para qualquer n) numa janela de tempo e imprime uma linha chave=valor.

O `backtracking_v2.py` completo depende dos dados do 10x10 (amostras, pares, XOR) e
só roda nesse tabuleiro; por isso o benchmark usa a versão mínima, que é a mesma busca
sem R3/R6 (o README do solver mostra que R3/R6 ficam redundantes com o detector).
Não escreve arquivo nenhum. A busca é determinística: não há semente.

Uso: python bench_python.py n segundos
"""
import sys
import time
from pathlib import Path

_raiz = Path(__file__).resolve()
while not (_raiz / "solvers").is_dir():
    _raiz = _raiz.parent
sys.path.insert(0, str(_raiz / "solvers" / "incremental_subtour"))

from scaling_minimal_v2 import MinimalV2  # noqa: E402


class ComPrazo(MinimalV2):
    """O original só olha o relógio a cada 65.536 nós, o que no 6x6 deixa a janela de
    3 s virar 20 s. Aqui o prazo é conferido em todo nó; a busca é a mesma."""

    def branch(self):
        if not self.parar and time.perf_counter() - self.t0 > self.timeout:
            self.parar = True
        return super().branch()


def main():
    n, seg = int(sys.argv[1]), float(sys.argv[2])
    sys.setrecursionlimit(1_000_000)
    t0 = time.perf_counter()
    s = ComPrazo(n=n, alvo=10**12, timeout=seg)
    t_mont = time.perf_counter() - t0
    r = s.executar()
    dt = r.get("tempo_s", 0.0)
    tours = r.get("n_tours", 0)
    print(f"metodo=python_incremental_subtour n={n} m={n} seg={dt:.3f} t_lut={t_mont:.4f} "
          f"distintos={tours} taxa={tours / dt if dt else 0:.3f} nos={r.get('n_nos', 0)} "
          f"timeout={int(r.get('parou_por_timeout', False))}", flush=True)


if __name__ == "__main__":
    main()
