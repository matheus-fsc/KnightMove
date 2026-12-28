# Lema da faixa: cota inferior por uma desigualdade de Collatz–Wielandt

Notação. h ≥ 3 linhas, colunas numeradas 1, 2, 3, ... Para m ≥ 0, uma **configuração parcial até a
coluna m** é um conjunto F de arestas do grafo do cavalo no retângulo h×m tal que

1. todo vértice tem grau ≤ 2 em F;
2. todo vértice das colunas 1..m−2 tem grau exatamente 2;
3. F não contém ciclo.

Como as componentes são caminhos (ou vértices isolados) e os vértices de grau < 2 estão nas colunas
m−1 e m, F é descrita, no que importa para o futuro, pelo seu **estado de fronteira** σ(F): o grau
(0, 1 ou 2) de cada uma das 2h casas das colunas m−1, m e o emparelhamento das casas de grau 1 que são
pontas do mesmo caminho. Para m = 0 há uma só configuração (vazia), com o estado inicial e₀ (as duas
colunas fictícias −1, 0 tratadas como cheias). Seja v_m(s) o número de configurações parciais até a
coluna m com estado s.

**Matriz de transferência.** As arestas de h×(m+1) que tocam a coluna m+1 vão só para as colunas m e
m−1. Logo F' é configuração parcial até m+1 se e só se F = F' ∩ (arestas de h×m) é configuração parcial
até m e as arestas novas E = F' \ F satisfazem: graus ≤ 2, coluna m−1 fica com grau 2, nenhum ciclo é
fechado. Se isso vale, depende só de σ(F) e de E, e σ(F') também. Definindo T(s,t) = número de
conjuntos E admissíveis a partir de s que levam a t, temos T inteira ≥ 0 e v_{m+1} = v_m T. (O ciclo
nunca é fechado dentro de T: o fechamento só acontece no completamento, item (c).)

**Lema.** Seja x ≥ 0, x ≠ 0, com suporte finito S, inteiros a, b ≥ 0 e μ > 0 tais que

- (a) todo s ∈ S é alcançável a partir de e₀ em exatamente a colunas, isto é, v_a(s) ≥ 1;
- (b) (x T²)(s) ≥ μ x(s) para todo s ∈ S (fora de S vale trivialmente, pois x = 0 lá e xT² ≥ 0);
- (c) existe s₀ ∈ S com x(s₀) > 0 e um conjunto fixo C de arestas nas colunas a+2k−1 .. a+2k+b
  (o "completamento", b colunas novas) que transforma qualquer configuração parcial de estado s₀ num
  passeio fechado de h×(a+2k+b).

Então, para todo k ≥ 0,

  N(h×(a+2k+b)) ≥ (x(s₀)/max x) · μ^k,

e portanto, se h ≥ 6 e valer o Teorema B do experimento 22, c ≥ μ^{1/(2h)}.

*Prova.* Por (a), v_a ≥ x / max x componente a componente (em S, v_a(s) ≥ 1 ≥ x(s)/max x; fora de S,
x = 0). Como T tem entradas ≥ 0, multiplicar por T preserva ≥ entre vetores. Por (b) e indução,
x T^{2k} ≥ μ^k x. Logo

  v_{a+2k} = v_a T^{2k} ≥ (1/max x) · x T^{2k} ≥ (μ^k / max x) · x,

e em particular v_{a+2k}(s₀) ≥ μ^k x(s₀)/max x.

Seja F uma configuração parcial até a coluna a+2k com estado s₀. As componentes de F são caminhos cujas
pontas estão nas duas últimas colunas, e o seu emparelhamento, assim como os graus dessas casas, é dado
por s₀. As arestas de C tocam apenas as duas últimas colunas e as b colunas novas, então são disjuntas
de F, e se F ∪ C é um ciclo hamiltoniano isso só depende de s₀ (contraindo cada caminho de F a uma
aresta entre as suas pontas, o grafo resultante é o mesmo para todo F com estado s₀). Por (c), F ∪ C
é passeio fechado de h×(a+2k+b) para todo F de estado s₀, e F ↦ F ∪ C é injetiva. Assim
N(h×(a+2k+b)) ≥ v_{a+2k}(s₀). ∎

*Do lema para c.* Com L = a+2k+b, o Teorema B (exp. 22: c = sup_{h,L≥6} N(h×L)^{1/(hL)}, provado
para h ≥ 6, dependendo do Lema 6 da moldura, ainda sem revisão externa) dá
c ≥ N(h×L)^{1/(hL)} ≥ (x(s₀)/max x)^{1/(hL)} · μ^{k/(hL)} para todo k. Quando k → ∞, o primeiro fator
tende a 1 e o expoente k/(h(a+2k+b)) tende a 1/(2h). Logo c ≥ μ^{1/(2h)}. ∎

**Observações.**

1. *Subconjuntos.* Nada exige que S seja o conjunto de todos os estados: qualquer S serve, desde que
   (a), (b), (c) sejam conferidos para ele. Descartar estados de S, ou descartar transições no meio da
   coluna, troca T por uma matriz T' ≤ T entrada a entrada; se x T'² ≥ μ x então x T² ≥ x T'² ≥ μ x.
   Cortar piora a cota, nunca a invalida. O checador usa isto na forma: a coluna intermediária é
   restrita a um conjunto S1 e a final a S.
2. *Por que T².* Com h ímpar, N(h×L) = 0 para L ímpar e os estados das colunas pares e ímpares formam
   classes diferentes; o passo duplo evita o problema de periodicidade.
3. *Inteiros.* Se x é inteiro e μ = P/Q é racional, (b) é Q·(xT²)(s) ≥ P·x(s), uma conferência em
   inteiros exatos, sem ponto flutuante. O decimal da cota sai de outra conferência inteira:
   d ≤ (P/Q)^{1/(2h)} se e só se d^{2h}·Q ≤ P (com d racional decimal).
4. *(a) na prática.* Se S vem da própria iteração a partir de e₀ (os estados mantidos na coluna
   "quente" do lb.c), (a) vale por construção com a = quente. Aqui (a) também é conferido de forma
   independente pelo checador: a partir de um estado-semente s* alcançado na coluna a* (exibido por um
   passeio explícito), as camadas A_{j+1} = ((A_j T) ∩ S1) T ∩ S são todas alcançáveis em a*+2(j+1)
   colunas; quando uma delas contém S, (a) vale com a = a*+2j.
5. Isto é a cota de Collatz–Wielandt para o raio espectral de uma matriz não negativa
   (min_s (xT²)(s)/x(s) ≤ ρ(T²)), aplicada com o cuidado de transformar a desigualdade em contagem de
   passeios. Não há novidade no método; o que se acrescenta é a combinação com o Teorema B e a
   certificação inteira.
