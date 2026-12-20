# Passeios fechados do cavalo: cotas para a constante de crescimento

Código, dados e formalização da nota *The number of closed knight's tours: bounds 2.0018 and 3.1544 for the
growth constant* (Matheus Felipe Silva Coelho, UNIFEI, 2026).

Este pacote contém só o que a nota usa. O projeto completo (experimentos anteriores, outras linhas de pesquisa)
está no branch `main` do repositório https://github.com/matheus-fsc/KnightMove.

## Conteúdo

| pasta | o que é |
|---|---|
| `experiments/11_cota_colagem` | cota inferior por colagem: contagem exata de D(6×L) e D(7×60) (`tmE.c`, `crt.py`), exatidão pela cota de Brégman (`extende_rigor.py`), resíduos modulares, logs |
| `experiments/12_cota_superior` | cota superior por matriz de transferência certificada (`cotasup.c`, `cotasup_omp.c`), validações V1 a V5, checador em aritmética inteira (`verifica_inteiro.c`), logs |
| `formalization/lean` | teorema da colagem em Lean 4 (v4.16.0) com Mathlib, sem `sorry`; relatórios de axiomas e log do build em `audit_logs/` |

Cada pasta de experimento tem um README (em português) com o comando que reproduz cada número da nota.
`SHA256SUMS` lista o hash de todos os arquivos.

## Resultados

* N(n) ≥ 2.001846^(n²) para todo n múltiplo de 420, e N(n) ≥ 1.942605^(n²) para todo n múltiplo de 300.
* limsup N(n)^(1/n²) ≤ 3.154400, com certificado checado em ponto flutuante com arredondamento dirigido e de novo
  em aritmética inteira exata.

## Compilar

```
gcc -O3 -march=native -o tmE experiments/11_cota_colagem/tmE.c -lm
gcc -O3 -march=native -frounding-math -o cotasup experiments/12_cota_superior/cotasup.c -lm
cd formalization/lean && lake build
```

Nunca compile os programas da cota superior com `-ffast-math`.

## Licença

Ver `LICENSE`.
