# Tarefa: taxa de crescimento dos tours fechados do cavalo em faixas de altura 7 (e sondar a altura 8)

## Contexto

Estou medindo como o número de tours fechados do cavalo cresce em faixas R×n (altura R fixa, n crescendo).
Para cada altura existe uma taxa λ_R por coluna: N(R×n) ≈ c·λ_Rⁿ. A taxa por casa, λ_R^(1/R), deve subir
com R em direção à constante do tabuleiro quadrado grande.

Já medido (programa `tmR.c` deste pacote, validado):

| R | λ_R por coluna | λ_R^(1/R) por casa | fonte |
|---|---|---|---|
| 3 | 3,11949 | 1,4611 | este programa (bate com Knuth–Elkies, OEIS A070030) |
| 5 | 18,12031 | 1,7850 | este programa |
| 6 | 64,08198 | 2,0004 | este programa |
| 8 | ≈ 526,46 | ≈ 2,19 | ajuste empírico do Knuth (TAOCP fascículo 8a), 16 ≤ n ≤ 32 |

**Falta a altura 7.** A nuvem onde rodei tem pouca RAM e o processo foi morto. Esta máquina tem 16 GB.

## O programa

`tmR.c` é uma matriz de transferência aresta por aresta: estados de 128 bits numa tabela hash com
endereçamento aberto, e poda de casas já finalizadas. Para cada n, imprime uma linha:

```
R  n  log(N(R×n))  N(R×n) mod 2^64  estados_entre_colunas
```

- A 3ª coluna é o log natural da contagem, calculado com pesos double normalizados. É ela que dá λ_R.
- A 4ª coluna é a contagem exata mod 2^64. Só vale como contagem de verdade enquanto não estoura 64 bits;
  serve para validar.
- No fim, o stderr mostra o pico de estados dentro de uma coluna.

Compile com: `gcc -O3 -march=native -o tmR tmR.c -lm`

## Passos

1. **Ambiente.** Registre CPU, RAM livre, versão do gcc e o kernel. **Não** use a GPU: o cálculo é uma tabela
   hash limitada por memória, e a GPU não ajuda.
2. **Validação (obrigatória antes de tudo).** Rode e confira exatamente:
   - `./tmR 3 16` → 3×10 = 16, 3×12 = 176, 3×14 = 1536, 3×16 = 15424
   - `./tmR 5 10` → 5×6 = 8, 5×8 = 44202, 5×10 = 13311268
   - `./tmR 6 8` → 6×5 = 8, 6×6 = 9862, 6×7 = 1067638, 6×8 = 55488142
   - `./tmR 4 20` → todas as contagens 0 (teorema de Pósa: não existe tour fechado no 4×n)

   Se qualquer valor divergir, **pare e me reporte**. Não corrija o programa por conta própria.
3. **Altura 7, com limite de memória**, para não travar a máquina:
   ```
   ( ulimit -v 13000000; ./tmR 7 60 > g7.txt 2> g7.err ) &
   ```
   Acompanhe com `tail -f g7.txt`. Cada linha é uma coluna. Anote o tempo por coluna e o pico de RAM
   (`/usr/bin/time -v` ou `ps`). Pode parar quando λ₇ estabilizar em 5 dígitos (veja o passo 4) ou quando o
   tempo por coluna passar de ~10 min.
   - Conferência: 7×6 tem que dar **1067638** (é o 6×7 girado).
   - Para R ímpar só existem tours com n par. As linhas de n ímpar dão 0 e log −inf, o que é normal.
4. **Estimativa de λ₇.** Para cada n par: λ₇(n) = exp((log N(7×n) − log N(7×(n−2))) / 2). Mostre a tabela de
   λ₇(n) e pare quando duas estimativas consecutivas concordarem em 5 dígitos. Reporte também λ₇^(1/7).
5. **Altura 8 (opcional, só se sobrar tempo).** Rode `( ulimit -v 13000000; ./tmR 8 12 > g8.txt 2> g8.err )`.
   O objetivo é ver até qual n cabe em 13 GB. Se chegar a n = 8, a contagem exata tem que ser
   **13267364410532** (McKay 1997), um teste forte do programa. Se chegar a n ≥ 10, estime λ₈ e compare com
   os ≈ 526,46 do Knuth. Se a memória estourar, só registre até onde chegou.

## Entregáveis

- `g7.txt` (e `g8.txt`, se rodou) brutos, com o stderr.
- Uma tabela: n, log N(7×n), λ₇(n), estados, tempo por coluna, RAM.
- O valor final de λ₇ e de λ₇^(1/7), e a série completa da taxa por casa:
  R = 3, 5, 6, 7 (e 8, se rodou).
- Diga explicitamente se a série por casa continua subindo de R = 6 para R = 7.

## Regras

- Não modifique o algoritmo. Se precisar mudar algo (por exemplo, o tamanho inicial da tabela), descreva a
  mudança e repita a validação do passo 2.
- Não rode duas instâncias pesadas ao mesmo tempo: dividir os 16 GB derruba as duas.
- Não reporte nenhum número sem o comando que o gerou.
