# Passeios fechados do cavalo: cotas para a constante de crescimento

Texto, código, dados e formalização do artigo *The Growth Constant of Closed Knight's Tours: Existence and
Certified Bounds of 2.0986 and 3.1334* (Matheus Felipe Silva Coelho, UNIFEI, 28/12/2026). O PDF é `nota/nota.pdf`; o que mudou desde a v1.2-nota está em `nota/MUDANCAS_v2.md`.

Este pacote contém só o que o artigo usa. O projeto completo está no branch `main` de
https://github.com/matheus-fsc/KnightMove.

## Resultados

N(n) é o número de passeios fechados não orientados do tabuleiro n×n.

| resultado | situação |
|---|---|
| **Teorema 1.** c = lim N(n)^(1/n²), n par, existe e é sup N(h×L)^(1/(hL)) | provado em Lean, sem hipóteses (`teoremaB`) |
| **Teorema 2.** c ≥ 2,098698 | assistido por computador; em Lean, dado o certificado numérico (`teoremaA`) |
| **Teorema 3.** limsup N(n)^(1/n²) ≤ 3,133317 | assistido por computador; fora do Lean |
| N(n) ≤ 3,133317^(n²), n par ≥ 6 | usa o Teorema 3; N(n) ≤ c^(n²) está em Lean (`cota_superior_sup`) |
| N(n) ≥ 2,001846^((n−42)(n−166)), n par ≥ 180 | usa D(7×60); em Lean, dado esse valor (`cota_explicita_7_60`) |

Os nomes `TeoremaA` e `TeoremaB` no código vêm da ordem antiga: o Teorema 1 do artigo é o `teoremaB` e o Teorema 2 é o `teoremaA`.

## Conteúdo

| pasta | o que é |
|---|---|
| `nota` | fonte e PDF do artigo; conferências de Otsuka e Pulikkoonattu |
| `formalization/lean` | Lean 4 (v4.16.0) com Mathlib, sem `sorry`: colagem (`Gluing`), `TeoremaB`, `TeoremaA`; leitura do enunciado em `ENUNCIADO_TEOREMA_B.md`; axiomas e log do build em `audit_logs/` |
| `experiments/11_cota_colagem` | contagem exata de D(6×L) e D(7×60), logs, reprodução no Kaggle |
| `experiments/12_cota_superior` | Teorema 3: matriz de transferência certificada e checadores em inteiros |
| `experiments/22_limite_moldura` | Teorema 1: prova escrita, construção de referência e varreduras |
| `experiments/26_cota_faixas` | Teorema 2: certificado da faixa de altura 7, checador, passeios explícitos |

Cada pasta de experimento tem um README em português. Alguns citam prompts e arquivos de trabalho que ficaram fora do
pacote. `SHA256SUMS` lista o hash de todos os arquivos. Dois arquivos grandes ficam num registro
próprio do Zenodo, https://doi.org/10.5281/zenodo.25726399: o certificado da altura 7 (~188 MB) e o vetor `w9.f32` do
m = 9 (4,65 GB). Os programas que os regeneram estão aqui.

## Compilar

```
gcc -O3 -march=native -o tmE experiments/11_cota_colagem/tmE.c -lm
gcc -O3 -march=native -frounding-math -o cotasup experiments/12_cota_superior/cotasup.c -lm
cd formalization/lean && lake exe cache get && lake build
lake env lean audit_logs/Tabela_secao8.lean   # axiomas de tudo o que a Seção 8 cita
```

Nunca compile os programas da cota superior com `-ffast-math`.

## Licença

Ver `LICENSE`.
