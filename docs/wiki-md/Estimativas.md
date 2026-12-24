# Estimativas de contagem

Contar tours exatamente é viável até `n = 8`. Acima disso, estima-se.

## Estimador de Knuth

O estimador de Knuth para o tamanho de uma árvore de backtracking: percorre um
caminho aleatório da raiz até uma folha, multiplicando o número de opções em
cada nó, e usa a média dessas estimativas.

| `n` | valor | fonte |
|---|---|---|
| 6 | 9862 | exato (enumeração; regressão do repositório) |
| 8 | 13.267.364.410.532 | exato (McKay, OEIS A001230) |
| 10 | **107.102.835.356.258.748.693.851.520 ≈ 1,071 × 10^26** | exato, OEIS A001230 (a(5), Lawrence Li, 03/12/2026) |
| 12 | não há valor exato publicado | ver abaixo |

**Correção de 24/12/2026.** As estimativas de Knuth para `n = 10` e `n = 12`
estavam erradas e saíram da tabela. A cadeia de flips com interpolação
termodinâmica (`10_cadeia_flips/`, branch `experimento/cadeia-flips-numba`)
estimou `N(10) = (1,068 ± 0,004) × 10^26`, 0,28% abaixo do exato, e mostrou
que o estimador de Knuth, com `10^4` a `10^5` amostras, fica 3 a 5 décadas
abaixo e nem é consistente entre rodadas (cauda pesada). O mesmo vale para o
`n = 12`: a estimativa antiga `≈ 1,3 × 10^33` não é confiável. A auditoria
externa de 24/12/2026 informou uma estimativa por integração termodinâmica de
**~3,7 × 10^42** para o 12×12; o cálculo não está versionado neste repositório
e não foi conferido aqui. É estimativa, não valor exato.

> Versão anterior (incorreta), mantida como registro:
>
> | `n` | estimativa | conferência |
> |---|---|---|
> | 6 | 9862 | exato, bate |
> | 8 | bate a literatura | dentro do intervalo de confiança |
> | 10 | ≈ 2,4 × 10^22 | `log10` em `[20,75 ; 22,83]` |
> | 12 | ≈ 1,3 × 10^33 | n/d |
>
> "O coeficiente de variação é ~150 em `n = 10`, o que explica a largura do
> intervalo: a árvore é muito desbalanceada." O intervalo era largo, mas não
> continha o valor certo: o problema é a cauda pesada, que faz a média amostral
> ficar quase sempre muito abaixo de N.

## Contagem exata por matriz de transferência

DP de perfil quebrado: `n = 6` validado em 0,5s, com `lambda_1 = 70,48` e `rho
= 0,555`. O autovetor dominante diverge ~30% de `f∞`, efeito de borda, `n = 6`
é estreito demais para o regime assintótico.

`n = 8` explode: >187 milhões de estados no vértice 35, memória insuficiente
em Python puro. A cota de estados é ~1,63M mas a contagem real chega a ~2,5M;
o gargalo é velocidade de Python, não memória. Viável numa máquina só com
implementação em C ou numba.

## Contagem por divide-and-conquer

`dnc_count_exact.py` faz contagem exata de `N(12×12)` compondo blocos 6×6. Ver
[[Algoritmo]].

## Razão tours / 2-fatores

Relacionado, e importante para entender o limite do método:

Remedida em 24/12/2026 (`experiments/08_heuristicas/razao_2fatores/`): exata
em faixas `h×L` (contador do sorteador exato e DP de 2-fatores) e por cadeia
de flips sobre 2-fatores nos quadrados, validada contra 4 valores exatos.

| `n` | `r(n)` |
|---|---|
| 6 | 0,27216 (exato) |
| 8 | 0,2335 ± 0,0011 |
| 10 | 0,1574 ± 0,0006 |
| 12 | 0,0925 ± 0,0007 |
| 14 | 0,0527 ± 0,0004 |
| 16 | 0,0287 ± 0,0003 |

A razão cai por **casa**: nas faixas o fator por casa converge para 0,9848
(h = 5) e 0,9843 (h = 6); nos quadrados o ajuste em `n²` é muito melhor que em
`n` (`c ≈ 0,010` a `0,016` em `e^(−c·n²)`). A conclusão qualitativa fica (3 é
constante, o gap não é), mas a lei `r ≈ 0.84 · e^(-0.17n)` é só um **ajuste em
n ≤ 14** com amostras não uniformes e erra por um fator 2 no 16×16.

> Versão anterior (rebaixada), mantida como registro: tabela com `r(6) = 0,272`
> e `r(12) = 0,10`; "Ajuste `r ≈ 0.84 · e^(-0.17n)`; `log2(1/r)` cresce de 1,88
> para 3,31. O decaimento é exponencial, o que refuta a leitura de que "o
> deficit 3 explica a conectividade", 3 é constante, o gap não é."

**Código:** `experiments/08_heuristicas/tour_count_estimator.py`,
`solvers/transfer_matrix/`
