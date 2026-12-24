# Entradas propostas para `docs/prior-art.md` (rascunho para revisão)

Texto para o Matheus revisar antes de entrar em `docs/prior-art.md`. A coluna
"conferido" diz o que eu de fato li na fonte e o que veio só de resumo ou
memória.

---

## 7. Cadeias de flips, reconfiguração e contagem por amostragem

### 7.1 Flips entre tours: já existem, inclusive no grafo do cavalo

- **Knuth, TAOCP vol. 4, pré-fascículo 8A (4 dez. 2025), §7.2.2.4,
  "Path flipping" (Algoritmo F).** É o método de Euler e Bertrand (1759):
  inverter um subcaminho quando uma ponta é vizinha de um vértice interno
  (a rotação de Pósa). Knuth afirma: *"there are 9862 closed knight's tours on
  a 6 × 6 board, and 2963928 open tours. All of them will be found by
  Algorithm F, when given any single instance."* Ou seja, a **conexidade de
  um grafo de flips no 6×6 já está publicada**. O movimento dele não é o
  nosso: ele opera sobre caminhos e passa por caminhos abertos, enquanto a
  nossa cadeia só visita ciclos hamiltonianos e troca os emparelhamentos de
  4-ciclos e hexágonos. Nossa afirmação ("os flips hexagonais conectam os
  9862 tours, diâmetro 10") é uma variante de um fato conhecido, não uma
  descoberta. *Conferido: li o texto da §7.2.2.4.*
- **Takaoka (2018), *Complexity of Hamiltonian Cycle Reconfiguration*,
  Algorithms 11(9):140.** O movimento *switch* troca `uv, wz` por `uw, vz`,
  que é exatamente o nosso flip de 4-ciclo (2-opt). A alcançabilidade sob
  switches é **PSPACE-completa** (grafos bipartidos cordais, bipartidos de
  grau ≤ 6, entre outros), e é polinomial em grafos de intervalo unitário e
  de permutação bipartidos. Isso responde a uma pergunta de Ito et al. O
  grafo do cavalo é bipartido com grau ≤ 8, então não está coberto pelos
  casos fáceis. *Conferido: resumo e introdução.*
- **Kazazi (tese de doutorado, York University, 2025; arXiv:2601.06731,
  jan. 2026).** Em grades retangulares, os ciclos hamiltonianos são
  conectados por *double-switch* (dois switches seguidos em caixas 4-ciclo),
  com cota de mn² movimentos. Em grades sólidas gerais isso falha. É o
  análogo mais próximo do nosso uso de hexágonos: um movimento composto
  porque o switch simples não basta. *Conferido: resumo do arXiv e da tese.*
  Ainda é preprint.
- **Ito, Demaine, Harvey, Papadimitriou, Sideri, Uehara, Uno (ISAAC 2008;
  TCS 412, 2011), *On the complexity of reconfiguration problems*.** Criam o
  arcabouço de reconfiguração: muitas versões de problemas NP-completos são
  PSPACE-completas, e várias de problemas em P são polinomiais (o
  emparelhamento está entre os exemplos). *Conferido: só o resumo. Não
  confirmei o enunciado exato sobre emparelhamentos; reler antes de citar.*

**Consequência para o nosso texto.** O teorema da codimensão 2 e a classe
(H+ mod 2, V+ mod 2) explicam **por que** o switch de 4-ciclo não basta no
grafo do cavalo: é um invariante linear que nenhum 4-ciclo muda. Pelo que
encontrei, essa obstrução explícita não aparece em Takaoka nem em Kazazi.
Mas a afirmação de novidade precisa ser restrita a isso.

### 7.2 Bases de Markov

- **Diaconis e Sturmfels (1998), *Algebraic algorithms for sampling from
  conditional distributions*, Ann. Statist. 26(1).** Formalizam a ideia de um
  conjunto de movimentos que conecta toda uma fibra (a "base de Markov") e
  ligam isso a bases de Gröbner. A lista {4-ciclos + hexágonos} é uma
  candidata a base de Markov para a fibra "ciclos hamiltonianos". Provar que
  ela é base no 8×8 ou no 10×10 seria provar a ergodicidade, que **não está
  provada**. *Não conferido no original nesta sessão (citação padrão).*

### 7.3 Contagem por amostragem

- **Jerrum, Valiant e Vazirani (1986)** mostram que contar aproximadamente
  equivale a amostrar quase uniformemente (problemas autorredutíveis).
  **Jerrum e Sinclair (1989), *Approximating the permanent*, SIAM J. Comput.
  18**, fazem a contagem de emparelhamentos por cadeia de Markov e produto
  telescópico de razões. A nossa interpolação Z(λ) é um caso desse
  esquema. *Citação padrão, não reconferida.*
- **Štefankovič, Vempala e Vigoda (2009), *Adaptive simulated annealing: a
  near-optimal connection between sampling and counting*, J. ACM 56(3);
  arXiv:cs/0612058.** Escadas de temperatura adaptativas de comprimento
  ~√(ln A), com A = Z(0)/Z(∞) (aqui, Z(1)/Z(0)). A nossa escada geométrica
  fixa (razão 0,8) é a versão não adaptativa e ingênua. Eles provam que
  escadas não adaptativas curtas não existem em geral. Nossa escada é
  longa, e por isso funciona. *Conferido: resumo.*
- **Cancela e Mordecki (2006), *Counting knight's tours through the
  randomized Warnsdorff rule*, arXiv:math/0609009;** e **(2015), *On the
  number of open knight's tours*, arXiv:1507.03642.** Fazem *importance
  sampling* com uma regra de Warnsdorff aleatorizada para estimar o número
  de tours (abertos) do 8×8. A cifra de "~0,2%" vem do handoff e **eu não a
  conferi** no artigo. *Conferido: só os resumos.*
- **Estimador de Knuth (1975)** para o tamanho de árvores de busca: já é o
  que `experiments/08_heuristicas/tour_count_estimator.py` faz.

### 7.4 Modos de movimento

- **Jelliss, *Knight's Tour Notes* (mayhematics.com).** Classifica os
  movimentos do cavalo por direção (8 tipos orientados, ±1 ±2) e por
  "straights/slants". A contagem de movimentos por direção num tour é
  ferramenta clássica (por exemplo, "um tour simétrico precisaria de 8
  movimentos de cada tipo"). Os modos H± e V± (4 classes não orientadas) são
  essa classificação dobrada pela orientação. *Conferido: só trechos das
  páginas. Não achei a definição exata de "H/V" do Jelliss; conferir antes
  de atribuir a notação a ele.*

### O que sobrevive (a confirmar depois da revisão)

1. A obstrução explícita (H+ mod 2, V+ mod 2) ao switch de 4-ciclo e a
   prova da codimensão 2 para n, m ≥ 6.
2. As medições: a cadeia {4-ciclos + hexágonos} no 6×6 com TV igual à do
   i.i.d. ideal, e as contagens por interpolação no 8×8 e no 10×10 com
   barra de erro. A **conexidade da cadeia no 8×8 e no 10×10 é só
   empírica**.

### Fontes

- Knuth, pré-fascículo 8A: https://cs.stanford.edu/content/contacting-donald-knuth/fasc8a.pdf
- Takaoka 2018: https://www.mdpi.com/1999-4893/11/9/140
- Kazazi: https://arxiv.org/abs/2601.06731 ; https://yorkspace.library.yorku.ca/items/bfbed32c-31d4-4f77-a293-36f17d323c9a
- Ito et al.: https://erikdemaine.org/papers/NPReconfiguration_TCS/
- Štefankovič–Vempala–Vigoda: https://arxiv.org/abs/cs/0612058
- Cancela–Mordecki: https://arxiv.org/abs/math/0609009 ; https://arxiv.org/abs/1507.03642
- Jelliss: https://mayhematics.com/t/t.htm
- OEIS A001230 (só 6×6 e 8×8 têm valor exato; o 10×10 não tem): https://oeis.org/A001230

---

## Adendo (técnicas usadas na contagem)

- **Ferrenberg e Swendsen (1989), multi-histograma; Shirts e Chodera (2008),
  MBAR.** O estimador WHAM de `interp2.py` é exatamente esse, aplicado a K
  discreto. Nada de novo no método.
- **Swendsen e Wang (1986); Geyer (1991), troca de réplicas (parallel
  tempering).** Foi testada aqui e não ajudou (resultado negativo).
- **Knuth (1975), *Estimating the efficiency of backtrack programs*.** É o
  estimador de `tour_count_estimator.py`. O comportamento de cauda pesada que
  medimos no 10×10 é conhecido na literatura sobre esse estimador.
  *Citações padrão, não reconferidas nesta sessão.*
- **Fixação parcial de um tour de referência** como "estado de referência"
  da interpolação: é uma escolha de ponto de partida comum em annealing para
  contagem. Não reivindicar como ideia nova.
