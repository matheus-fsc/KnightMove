# Cota inferior por faixas infinitas (substitui D(7×60) e N(7×60))

## Por que
O Teorema B do experimento 22 dá c = sup_{h,L≥6} N(h×L)^{1/(hL)}. Fixando h e fazendo L → ∞, c ≥ λ_h^{1/h} para
TODO h ≥ 6, onde λ_h é o crescimento por coluna da faixa h×L. Isso não precisa de contagem exata, CRT nem Brégman.

## Lema (escreva a prova completa)
T = matriz de transferência de uma coluna, sobre estados de fronteira ainda não fechados, com entradas inteiras ≥ 0.
Seja x ≥ 0, x ≠ 0, de suporte finito S, com:
 (a) todo estado de S é alcançável a partir do estado inicial, após um mesmo número a de colunas;
 (b) x T² ≥ μ x, componente a componente (basta conferir em S);
 (c) pelo menos um estado de S pode ser completado até um passeio fechado.
Então N(h×(a + b + 2k)) ≥ C μ^k para todo k, e c ≥ μ^{1/(2h)}.
Consequências úteis: S pode ser um SUBCONJUNTO dos estados, e descartar transições no meio da coluna só diminui x T².
Nos dois casos a desigualdade continua válida. Cortar estados piora a cota, nunca a invalida.
Usa-se T² porque, com h ímpar, N(h×L) = 0 para L ímpar.

## Medido na nuvem (double, NÃO certificado)
| h | estados em S | cota (mínimo de xT²/x) |
|---|---|---|
| 5 | 38.819 (todos) | 1,78498 (bate com 1,7850; h=5 só valida o código, o Teorema B pede h ≥ 6) |
| 6 | 99.431 (cortado) | 1,87251 |
| 6 | 788.219 (todos) | 2,00042 |
| 7 | 1.983.553 (cortado, meio da coluna ≤ 9 M) | **2,02366** |
| 7 | todos | esperado ≈ 2,0987 |
| 8 | todos | esperado ≈ 2,189 (extrapolação de Knuth, 526,46 por coluna) |

lb.c: `./lb h colunas_de_aquecimento pares K M` (K = estados mantidos por fronteira, M = no meio da coluna, 0 = sem corte).

## Tarefas
1. Revise lb.c contra tmR.c/tmE.c e reproduza h=5 e h=6.
2. **Certificado inteiro.** Arredonde x para inteiros não negativos (u64; o que virar 0 sai de S) e aplique T² em
   aritmética inteira exata (u128 se precisar; teste de estouro obrigatório). Confira Q·(xT²)(s) ≥ P·x(s) para todo
   s ∈ S, com μ = P/Q racional. Nenhum ponto flutuante na conferência. Escreva um checador SEPARADO, sem copiar lb.c,
   e compare os dois em h=5 e h=6.
3. (a) sai da construção se S vier da iteração a partir do estado inicial, com o mesmo número de colunas. Registre
   isso. (c): exiba uma continuação explícita de um estado de S até um passeio fechado.
4. h=7 com todos os estados. Meça a memória antes (estimativa grosseira: 9 a 18 GB com esta tabela hash; talvez
   Kaggle). Itere até min/máx de xT²/x diferirem < 10⁻⁵.
5. h=8 cortado, com o maior K que couber, e a curva "K × cota" em h=7 e h=8. Se K = 10⁷ em h=8 não passar da cota
   completa de h=7, PARE e relate: aí h=8 pede máquina grande.
6. Só depois: enunciado para a nota, com a hipótese explícita de que depende do Lema 6 da moldura.

## Regras
Pasta nova experiments/26_cota_faixas/. MemoryMax em toda rodada pesada, uma por vez. Commit local; push com o ok do
Matheus. O critério de "certificado" é o checador inteiro separado ter passado; antes disso, chame de "medido".
