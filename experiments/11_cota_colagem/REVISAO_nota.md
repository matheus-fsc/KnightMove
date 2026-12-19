# Revisão geral da nota "A lower bound of 1.9426^(n²) for the number of knight's tours"

## Veredito

A nota está boa: a estrutura é clara, as provas no texto estão completas e o enquadramento em relação a
Kyek–Parberry–Wegener é honesto. Conferi:

- as coordenadas das fusões horizontal e vertical (todas são movimentos de cavalo, e os losangos fecham);
- os Lemas 4, 5, 7 e 8, o Teorema 9 e a passagem para o Teorema 10;
- a conta do Teorema 1 e o critério de truncamento da Tabela 1;
- as afirmações sobre o artigo de 1997, contra o PDF original;
- o dado do 10×10 no OEIS: o A001230 traz "a(5) from Lawrence Li, Dec 03 2026";
- D(6×40), D(6×60) e D(6×100) mod 2⁶⁴ e ln D, recalculados numa segunda máquina (nuvem): batem.

Há dois pontos que precisam ser fechados antes de submeter (A e B). O resto é ajuste.

## Obrigatórios

### A. Tornar rigorosa a hipótese D < M do teorema chinês

Hoje D < M depende de um argumento de erro de ponto flutuante não verificado. Troque por uma **cota
superior provada**:

- Brégman–Minc: perm(A) ≤ ∏_v (d_v!)^(1/d_v) para uma matriz 0-1 A com somas de linha d_v. Cada ciclo
  hamiltoniano não direcionado dá 2 permutações σ com σ(v) adjacente a v, logo 2·D(6×L) ≤ perm(A).
- Como os primos são ímpares, o resíduo **mod 2⁶⁴** (que já é calculado) entra no teorema chinês junto com
  eles. M = 2⁶⁴·∏p_j.
- Basta então verificar, **com inteiros**, que M excede a cota de Brégman.

Resultado: o argumento de ponto flutuante passa a ser só uma conferência extra, não uma hipótese.

Situação atual: log₂ da cota de Brégman ≈ 358 (L = 40), 543 (L = 60), 729 (L = 80) e 914 (L = 100).
- **L = 40 já é rigoroso com os dados existentes** (5 primos + 2⁶⁴ cobrem 358 bits).
- L = 60, 80 e 100 precisam de 8, 11 e 14 primos (hoje: 7, 9 e 11).

O script `crt_rig.py` (anexo) faz isso: escolhe o número de primos pela cota de Brégman, calculada com
inteiros, gera primos com Miller–Rabin determinístico e reconstrói sobre M = 2⁶⁴·∏p_j. Testado aqui:
reproduz D(6×10) e D(6×14).

Texto para a Seção 5 (substitui o parágrafo "The hypothesis D < M deserves a word"):
> *Range of the reconstruction.* By the Brégman–Minc inequality, the number of permutations σ of V with
> σ(v) adjacent to v is at most ∏_v (d_v!)^{1/d_v}; each undirected Hamiltonian cycle yields two of them,
> so 2D(6×L) ≤ ∏_v (d_v!)^{1/d_v}. We reconstruct D modulo M = 2^{64}∏_j p_j (the residue modulo 2^{64}
> comes from the plain run, and the p_j are odd) and choose the number of primes so that M exceeds this
> bound; the comparison is done in exact integer arithmetic. Hence D < M and the reconstruction is exact.
> The floating-point value of ln D serves only as an additional check.

### B. Validar as portas por força bruta com κ = L/2 (o valor que a prova usa)

Hoje a única validação independente das portas usa κ = 2 no 6×6. É honesto, mas fraco, justamente no
ponto em que a prova depende do programa. O 6×8 resolve: são 55.488.142 tours, enumeráveis.

- `enumR.c` (anexo): busca em profundidade simples, independente do tmE, que conta os ciclos do R×C
  contendo as arestas dadas. Confere com 6×6 → 9862 / 1228.
- Rode: `./enumR 6 8 1 0 3 1 2 6 4 7 0 3 1 5 4 4 5 6` (pode levar mais de 30 minutos; deixe rodando).
- Esperado: `ciclos=55488142` e **`com as 4 arestas forçadas=5385538`**. Este último é o que o tmE dá
  para o 6×8 com as portas em κ = 4.
- Acrescente na Seção 5 como a validação principal das portas, mantendo a de κ = 2 como secundária.

## Recomendados

C. **Validação "independente" do 7×6.** O texto diz que 1.067.638 "agrees with an independent strip program
   used for height 7". Esse programa (tmR) é o mesmo código-base do tmE, então não é independente. Troque
   por: "agrees with the known value (OEIS A175881 / A392000)". Cite também 6×8 = 55.488.142 (A175881), que
   o tmE reproduz sem portas.

D. **Segunda máquina.** Substitua o placeholder por algo como: "The plain runs (D mod 2^{64} and ln D) for
   L = 40, 60 and 100 were reproduced on a second, independent machine, with identical results; the
   modular runs were not repeated." Se quiser a reprodução completa, rode o `crt_rig.py` numa segunda
   máquina.

E. **Discussão: o limite quando L → ∞.** "D(6×L)^{1/(6L)} tends to λ₆^{1/6} … the doors only change the
   count by a factor e^{O(1)}" está escrito como fato, mas não está provado (exigiria primitividade da
   matriz de transferência restrita). Escreva "we expect … and the numbers in Table 1 are consistent with
   this". A afirmação de que a construção não passa de ~2,0004 por casa pode ficar, porque
   D(6×L) ≤ N(6, L).

F. **Referência [1].** Confirme no DBLP se existe mesmo uma versão em periódico de Besa et al. (TCS). Se
   não confirmar, cite só a versão do FUN (LIPIcs 157, 4:1–4:20). O artigo foi conferido nessa versão.

G. **Placeholder do OEIS:** pode preencher "Lawrence Li, December 3, 2026", que está na seção EXTENSIONS do
   A001230.

## Pequenos

- Lema 5: diga em uma frase que, como C₁ \ {a₁a₂} continua conexo em S (Lema 4), todo S fica conexo.
- Tabela 1: na linha L = 40, o texto da Fase 2 usava 1,858991. Use sempre o valor truncado, 1,858990, e
  diga no texto que todos os c são truncados.
- Teorema 1: além do lim sup, vale escrever que a desigualdade é exata para cada n múltiplo de 300 (já
  está; só deixe isso evidente no abstract também).
- Se o passo 5 (h = 7, L = 60) passar de 2, não reescreva a nota inteira. Acrescente um Teorema 1′ com
  "Lean cobre h = 6; para h = 7 a prova é a mesma no papel", ou generalize o Lean para h ≥ 6 antes.
