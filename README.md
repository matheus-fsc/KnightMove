# Passeios fechados do cavalo: cotas para a constante de crescimento

Código, dados e formalização da nota *The number of closed knight's tours: bounds 2.0018 and 3.1334 for the
growth constant* (Matheus Felipe Silva Coelho, UNIFEI, 2026).

Este pacote contém só o que a nota usa. O projeto completo (experimentos anteriores, outras linhas de pesquisa)
está no branch `main` do repositório https://github.com/matheus-fsc/KnightMove.

## Conteúdo

| pasta | o que é |
|---|---|
| `experiments/11_cota_colagem` | cota inferior por colagem: contagem exata de D(6×L) e D(7×60) (`tmE.c`, `crt.py`), exatidão pela cota de Brégman (`extende_rigor.py`), resíduos modulares, logs; reprodução do 7×60 inteiro no Kaggle (`kaggle/7x60_v2`, `reproducao_kaggle_7x60.md`) |
| `experiments/12_cota_superior` | cota superior por matriz de transferência certificada (`cotasup.c`, `cotasup_omp.c`), validações V1 a V7, checadores em aritmética inteira (`verifica_inteiro.c` para m ≤ 8, `v7_m9/cert_intNB.c` para m = 9) e em double com arredondamento para cima (`v7_m9/cert_dbl.c`), notebooks do Kaggle, logs |
| `formalization/lean` | teorema da colagem em Lean 4 (v4.16.0) com Mathlib, sem `sorry`; relatórios de axiomas e log do build em `audit_logs/` |

Cada pasta de experimento tem um README (em português) com o comando que reproduz cada número da nota.
`SHA256SUMS` lista o hash de todos os arquivos.

## Resultados

* N(n) ≥ 2.001846^(n²) para todo n múltiplo de 420, e N(n) ≥ 1.942605^(n²) para todo n múltiplo de 300.
* limsup N(n)^(1/n²) ≤ 3.133317 < π (faixas de altura m = 9), com certificado checado em ponto flutuante com
  arredondamento dirigido e de novo em aritmética inteira exata (V7); para m = 8, 3.154400 (V5).

O vetor teste do m = 9 (`w9.f32`, 4,65 GB, SHA-256 em `experiments/12_cota_superior/v7_m9/kaggle_v2/w9.sha256`) não
está no pacote; o notebook `experiments/12_cota_superior/kaggle/cotasup_m9_cert.ipynb` o regenera em ~4 h.

## Novidades da v1.2-nota

* Correções da revisão externa: limites sobre n par, rótulos de log₂ B, definição explícita do operador G e lema de
  dominação; logs que faltavam na v1.1.
* m = 9: `cotasup_omp.c` (OpenMP) no Kaggle, λ_cert = 29109.708079, checado por `cert_dbl.c` e, em inteiros exatos,
  por `cert_intNB.c` (V7). A cota superior passa de 3.154400 para 3.133317.
* D(7×60) reproduzido por inteiro (modo simples + 10 primos + CRT) numa segunda máquina (Kaggle): mesmo D.

## Compilar

```
gcc -O3 -march=native -o tmE experiments/11_cota_colagem/tmE.c -lm
gcc -O3 -march=native -frounding-math -o cotasup experiments/12_cota_superior/cotasup.c -lm
cd formalization/lean && lake build
```

Nunca compile os programas da cota superior com `-ffast-math`.

## Licença

Ver `LICENSE`.
