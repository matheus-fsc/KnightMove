# Cota inferior exponencial para descrições por varredura dos tours do cavalo

Exp. 20. Este documento separa duas coisas:

- **[A]** é argumento matemático, válido para todo h, L e n.
- **[C]** é fato finito verificado por computador, com script e arquivo indicados.

Cada [C] é uma afirmação sobre um bloco de tamanho fixo. Nenhuma afirmação sobre tamanho
arbitrário depende de experimento.

## 0. Notação e modelos cobertos

- G = K(h×L) é o grafo do cavalo, com casas (r, c), 0 ≤ r < h e 0 ≤ c < L. E é o conjunto de
  arestas.
- f : 2^E → {0,1} vale f(X) = 1 se e só se X é o conjunto de arestas de um ciclo hamiltoniano
  (um "tour").
- π é uma ordem total de E, e P_t são as t primeiras arestas de π. Para X ⊆ E escrevemos
  X_esq = X ∩ P_t e X_dir = X \ P_t.
- **Grau-esquerda** de um conjunto de arestas X: ld_X(v) = |{e ∈ X ∩ P_t : v ∈ e}|.

**Modelos.** Os modelos cobertos são OBDD e QOBDD (ordem π) e ZDD com ordem π. Também entram o
OBDD não determinístico (nós-OU, com a ordem π respeitada em todo caminho) e qualquer "matriz de
transferência" ou autômato em camadas, determinístico ou não, que lê as arestas na ordem π e tem um
estado por camada.

**Fora do escopo:** FBDD (a ordem varia por caminho), d-DNNF e SDD estruturados, e programas de
ramificação gerais.

### Lema 0 [A] (conjunto enganador ⇒ largura)

Seja (A_i, B_i), i = 1..s, uma família com A_i ⊆ P_t, B_i ⊆ E \ P_t e f(A_i ∪ B_i) = 1, tal que
para i ≠ j vale f(A_i ∪ B_j) = 0 ou f(A_j ∪ B_i) = 0. Então:

(a) todo π-OBDD, mesmo não determinístico, para f tem pelo menos s nós distintos "na fronteira do
corte t". Em particular tem pelo menos s nós.

(b) a camada t do QOBDD, isto é, o índice de Myhill–Nerode do nível t, tem largura ≥ s.

(c) o mesmo vale para o ZDD com ordem π.

(d) o mesmo vale para todo autômato em camadas que lê π, com s estados na camada t.

*Prova.* Fixe um caminho aceitador para A_i ∪ B_i e seja v_i o primeiro nó dele cujo rótulo está
fora de P_t (ou o terminal). O trecho raiz→v_i só testa variáveis de P_t, de modo consistente com
A_i. O trecho v_i→1 só testa variáveis fora de P_t, de modo consistente com B_i. Isso usa que a
ordem é respeitada.

Se v_i = v_j com i ≠ j, a concatenação raiz→v_i→1 (com o trecho final do caminho de j) é um
caminho consistente com A_i ∪ B_j, logo f(A_i ∪ B_j) = 1. Pelo mesmo argumento f(A_j ∪ B_i) = 1,
o que é absurdo. Então os v_i são distintos.

No ZDD há um detalhe: as variáveis puladas fora de P_t antes de v_i são exatamente as de posição
em (t, rótulo(v_i)), que é um conjunto determinado por v_i. Elas valem 0 em B_j, pelo caminho de j,
e então a concatenação continua consistente.

(b) e (d) saem do mesmo argumento, aplicado a estados. ∎

O Lema 0 é a técnica padrão de conjunto enganador da complexidade de comunicação. Ver a seção
"Literatura" no README.

### Lema 1 [A] (junção por arestas paralelas)

Sejam C₁ e C₂ ciclos hamiltonianos de conjuntos de vértices disjuntos V₁ e V₂, com a₁b₁ ∈ C₁ e
a₂b₂ ∈ C₂. Suponha que a₁a₂ e b₁b₂ são arestas de G. Então
(C₁ − a₁b₁) ∪ (C₂ − a₂b₂) ∪ {a₁a₂, b₁b₂} é um ciclo hamiltoniano de V₁ ∪ V₂.

*Prova.* Os dois caminhos a₁…b₁ e a₂…b₂ fecham num só ciclo pelas duas arestas novas. ∎

### Portas e montagem

Num bloco a×b, em coordenadas locais, as **portas** são quatro arestas:

| porta | aresta |
|---|---|
| esq | (1,1)–(3,0) |
| dir | (0,b−1)–(2,b−2) |
| topo | (1,b−2)–(0,b−4) |
| base | (a−1,b−1)–(a−2,b−3) |

Se X está imediatamente à esquerda de Y, com a mesma altura, então a porta dir de X e a porta esq
de Y satisfazem o Lema 1. As arestas de junção são (0,b−1)ˣ–(1,1)ʸ e (2,b−2)ˣ–(3,0)ʸ, ambas
movimentos (1,2). O mesmo vale para base de X e topo de Y, com Y logo abaixo e a mesma largura: as
junções são movimentos (2,−1). Isso é verificado na própria montagem, em `junta_blocos`.

**Montagem em pente.** O tabuleiro é dividido num ladrilhamento produto: faixas de linhas vezes
faixas de colunas, de modo que blocos vizinhos têm a mesma altura (na horizontal) ou a mesma
largura (na vertical). Cada bloco recebe um ciclo hamiltoniano que contém as suas 4 portas. Os
blocos se juntam pelo Lema 1 horizontalmente dentro de cada faixa e verticalmente na primeira
coluna de blocos.

### Lema 2 [A] (a montagem é um tour para quaisquer escolhas)

Se cada bloco recebe *qualquer* ciclo hamiltoniano que contenha as suas 4 portas, a montagem em
pente é um ciclo hamiltoniano do tabuleiro.

*Prova.* As 4 portas de um bloco são arestas distintas: isso é [C] para cada forma usada, em
`confere_catalogo.py`. Cada junção remove uma porta de cada lado, e cada porta é usada no máximo
uma vez. Por indução sobre as junções, a porta que a próxima junção remove ainda está no ciclo
parcial. Aplica-se o Lema 1 a cada passo. ∎

### Lema 3 [A] (enganação por graus)

Seja {T_x} uma família de tours com vetores de grau-esquerda ld_{T_x} dois a dois distintos.
Então (A_x, B_x) = (T_x ∩ P_t, T_x \ P_t) é um conjunto enganador, e **os dois** cruzamentos
falham.

*Prova.* deg_{A_x ∪ B_y}(v) = ld_{T_x}(v) + (2 − ld_{T_y}(v)). Se x ≠ y, existe v com
ld_{T_x}(v) ≠ ld_{T_y}(v), e então esse grau é ≠ 2. ∎

### Lema 4 [A] (produto de blocos)

Sejam B₁, …, B_k blocos distintos de uma montagem em pente. Para cada i, seja 𝒞_i uma família de
ciclos hamiltonianos de B_i que contêm as portas de B_i e têm vetores de grau-esquerda (restritos
às arestas internas de B_i) dois a dois distintos. Então as ∏|𝒞_i| montagens têm vetores de
grau-esquerda globais dois a dois distintos.

*Prova.* Num vértice v de B_i, as arestas de T_x incidentes a v são as do ciclo escolhido em B_i,
menos as portas removidas, mais as arestas de junção. As portas removidas e as junções não
dependem de x, porque todas as escolhas contêm as portas. Logo ld_{T_x}(v) − ld_{T_y}(v) é a
diferença dentro do bloco. ∎

---

## 1. Teorema 1: ordem por colunas, faixas h×L

**Ordem por colunas** significa: toda aresta cuja maior coluna é ≤ c vem antes de toda aresta
cuja maior coluna é > c. A ordem do `tmE.c` e dos exps. 15–18 (coluna a coluna, arestas que
terminam na coluna j) tem essa propriedade para todo c. Para essa ordem, o corte "maior coluna
≤ c" é a camada (j = c+1, t = 0) do exp. 18.

**Fato F1 [C]** (`hc.c`, `familia_colunas.py`, `testemunhas/`). No bloco a×10 com as 4 portas e
corte local c = 5, existem famílias 𝒞_a de ciclos hamiltonianos do bloco que contêm as portas e
têm vetores de grau-esquerda distintos, com os seguintes tamanhos:

| a | \|𝒞_a\| | como foi obtido |
|---|---|---|
| 5 | 2 098 | **enumeração completa** dos 8 883 412 ciclos com portas: é o número exato de vetores |
| 6 | 12 954 | amostragem (reinícios aleatórios); só cota inferior |
| 7 | 35 502 | amostragem |
| 8 | 59 239 | amostragem |
| 9 | 64 931 | amostragem |

Cada membro de cada família foi reconferido em Python: é ciclo hamiltoniano, contém as portas e
tem vetor distinto. Isso foi feito para todos os membros, não para uma amostra.

Note que o vetor de grau-esquerda só é não constante nas colunas c−1 e c. Os vértices das colunas
≤ c−2 têm todas as arestas à esquerda e os das colunas ≥ c+1 nenhuma. Logo |𝒞_a| ≤ 3^{2a}.

**Fato F2 [C]** (`catalogo.py`, `confere_catalogo.py`). Para cada forma a×b com
a ∈ {5,…,12,14} e b ∈ {6,8,10,12,14}, existe um ciclo hamiltoniano do bloco que contém as 4
portas.

**Teorema 1.** Sejam h ≥ 5 e L par com L = 10 ou L ≥ 16. Seja π qualquer ordem em que as arestas
de maior coluna ≤ 5 precedem as demais. Escreva h = a₁ + … + a_k com a_i ∈ {5,…,9}. Então o
corte t = |{e : maior coluna ≤ 5}| tem um conjunto enganador de tamanho ∏ |𝒞_{a_i}|. Logo todo
π-OBDD, π-ZDD, QOBDD ou autômato em camadas para f tem, nessa camada, pelo menos

  M(h) = max_{decomposições} ∏ |𝒞_{a_i}|  ≥  12954^{⌊h/6⌋}  ≥  4,846^{h−5}  nós (h ≥ 6).

Para h = 5, M = 2098.

*Prova.*

1. Use L1 = 0 e uma coluna de blocos-dispositivo de largura 10 nas colunas 0–9.
2. Divida L − 10 ∈ {0, 6, 8, 10, …} em larguras 6, 8 e 10. Isso é possível para todo par ≥ 6.
3. Divida as linhas em faixas de alturas a_i.
4. Pelos Fatos F1 e F2, os blocos-dispositivo recebem membros de 𝒞_{a_i}, e os outros blocos
   recebem o ciclo fixo do catálogo.
5. Pelo Lema 2, cada montagem é um tour. Pelo Lema 4, os vetores de grau-esquerda são distintos.
   Pelo Lema 3, a família é enganadora. Pelo Lema 0, segue a cota.

A desigualdade M(h) ≥ 12954^{⌊h/6⌋} sai de h = 6(q−1) + (6+r), com a última faixa
6 + r ∈ {6,…,11}. Para 6+r ≤ 9 isso dá |𝒞_{6+r}| ≥ 12954. Para 10 = 5+5 dá 2098² ≥ 12954, e para
11 = 5+6 dá 2098·12954 ≥ 12954. ∎

**Corolário 1.** Para o n×n com n par e n ∈ {10} ∪ {16, 18, …}, na ordem por colunas, toda
camada de corte "maior coluna ≤ 5" tem largura ≥ 12954^{⌊n/6⌋}. Logo c = 12954^{1/6} ≈ 4,846 por
linha de largura.

Valores de M(h), em `familia_colunas.json` e na tabela do README:

| h | M(h) |
|---|---|
| 5 | 2 098 |
| 6 | 12 954 |
| 10 | 4,4·10⁶ |
| 12 | 1,7·10⁸ |
| 18 | 2,2·10¹² |
| 24 | 2,8·10¹⁶ |
| 30 | 3,6·10²⁰ |

---

## 2. Teorema 2: ordem arbitrária, n×n

**Ladrilhamentos.** Seja n par, n ≥ 32, n = 8k + r e k' = k − 2.

- **T0** tem limites 0, 8, 16, …, 8(k−1), n. Os lados dos blocos estão em {8, 10, 12, 14}.
- **T1** tem limites 0, 12, 20, …, 8j_max + 4, n, com j_max = k−1 se r ≥ 4 e k−2 caso contrário.
  Os lados também estão em {8, 10, 12, 14}.

Ambos são ladrilhamentos produto. Os **blocos internos** de T0 têm índices 1..k−2 nas duas
direções. São k'² blocos, todos 8×8.

**Fato F3 [C]** (`catalogo.py`, `confere_catalogo.py`). No bloco 8×8 com as 4 portas:

- dos 148 4-ciclos do grafo do cavalo 8×8, um conjunto S com 138 é **trocável**. Para Q ∈ S
  existem ciclos hamiltonianos C_Q e C'_Q do bloco, ambos com as portas, com C_Q Δ C'_Q = E(Q).
  C_Q contém um par de arestas opostas de Q e C'_Q o outro;
- E' = ⋃_{Q∈S} E(Q) tem 158 das 168 arestas. Faltam as 8 arestas dos cantos (forçadas) e 2
  portas;
- o grafo Γ_S, em que duas arestas de E' são adjacentes se estão num mesmo Q ∈ S, é **conexo**;
- para δ ∈ {±4}², |E' ∩ (E' + δ)| = 19 > 0.

**Fato F2'** [C] é o Fato F2 para as formas {8, 10, 12, 14}².

### Lema 5 [A] (bloco misto ⇒ um bit)

Seja B um bloco 8×8 (de T0 ou de T1). B é **misto** no corte t se E'(B) tem arestas em P_t e fora
de P_t. Nesse caso existe Q ∈ S(B) com arestas dos dois lados, e os vetores de grau-esquerda de
C_Q e C'_Q diferem.

*Prova.* Γ_S é conexo e E'(B) tem as duas cores, então algum Q ∈ S tem as duas cores. Na sequência
cíclica e₁ e₂ e₃ e₄ de Q, as arestas se alternam entre C_Q e C'_Q. Duas arestas consecutivas
têm cores diferentes. No vértice comum v, uma delas está em C_Q e a outra em C'_Q, e apenas uma
está em P_t. Logo ld_{C_Q}(v) − ld_{C'_Q}(v) = ±1. ∎

### Lema 6 [A] (escolha do corte)

Para cada t, classifique os blocos internos de T0 em R (E'(X) ⊆ P_t), U (E'(X) ∩ P_t = ∅) e
M (misto).

Como os E'(X) de blocos distintos são disjuntos, R(t) é não decrescente e cresce no máximo 1 por
passo. Além disso R(0) = 0 e R(|E|) = k'². Seja t* o primeiro t com R(t) = ⌈k'²/2⌉. Então
|U| ≤ ⌊k'²/2⌋. ∎

### Lema 7 [A] (grade)

Numa grade k'×k', k' ≥ 2, com células coloridas R, U e M, suponha |R| = ⌈k'²/2⌉ e
|U| ≤ ⌊k'²/2⌋. Seja μ = |M| + #(pares vizinhos R–U). Então μ ≥ ⌈k'/2⌉.

*Prova.*

- Se existem uma linha toda R e uma linha toda U, cada coluna contém R e U. Então cada coluna
  contém um M ou um par vizinho R–U vertical, e μ ≥ k'.
- Se nenhuma linha é toda U, toda linha que não é toda R contém um M, ou então contém R e U sem M,
  e nesse caso tem um par R–U horizontal. Linhas todas R são no máximo |R|/k'. Logo
  μ ≥ k' − ⌈k'²/2⌉/k', e como μ é inteiro, μ ≥ ⌈k'/2⌉.
- O caso "nenhuma linha toda R" é simétrico, com |U|/k' ≤ k'/2. ∎

### Lema 8 [A] (par R–U ⇒ bloco misto de T1)

Sejam X e Y blocos internos de T0, vizinhos, com X ∈ R e Y ∈ U. Então existe um bloco 8×8 Z de T1
que cobre um quadrante 4×4 de X e um de Y. Z é misto. Cada Z serve a no máximo 4 pares.

*Prova.* Faça X = (i, j) e Y = (i, j+1), com 1 ≤ i, j e j+1 ≤ k−2.

- As colunas de Z são [8j+4, 8j+12). Esse intervalo está entre limites consecutivos de T1, porque
  1 ≤ j e j+1 ≤ k−2 ≤ j_max.
- As linhas de Z são [8i−4, 8i+4) se i ≥ 2, ou [12, 20) se i = 1. Isso exige k ≥ 4, isto é,
  n ≥ 32.

O deslocamento de Z em relação a X e a Y está em {±4}². Pelo Fato F3, E'(Z) contém uma aresta de
E'(X) ⊆ P_t e uma de E'(Y), que é disjunto de P_t. Então Z é misto.

Z cobre 2×2 blocos de T0, e entre eles há 4 pares vizinhos. O caso vertical é idêntico. ∎

### Teorema 2

Seja n par, n ≥ 32, e seja π *qualquer* ordem das arestas de K(n×n). Então existe t tal que f tem
um conjunto enganador de tamanho 2^m no corte t, com

  m ≥ ⌈ ⌈k'/2⌉ / 5 ⌉,  k' = ⌊n/8⌋ − 2.

Portanto todo π-OBDD, π-ZDD (inclusive não determinístico), QOBDD ou autômato em camadas para os
tours do n×n tem pelo menos

  2^{⌈(⌊n/8⌋−2)/10⌉} ≥ 2^{n/80 − 0,35}  nós,  isto é, c = 2^{1/80} ≈ 1,0087.

*Prova.*

1. Tome t = t* (Lema 6). Pelo Lema 7, |M| + #(R–U) ≥ ⌈k'/2⌉.
2. Cada M é um bloco 8×8 misto de T0. Pelo Lema 8, os pares R–U dão pelo menos #(R–U)/4 blocos
   8×8 mistos e distintos de T1.
3. Então um dos dois ladrilhamentos tem m ≥ ⌈k'/2⌉/5 blocos 8×8 mistos.
4. Nesse ladrilhamento, monte em pente. Os blocos mistos recebem C_Q ou C'_Q (Lema 5) e os demais
   recebem o ciclo do catálogo (Fato F2').
5. Os Lemas 2, 4, 3 e 0 fecham a prova. ∎

**Observação (retângulos).** O mesmo argumento, com a grade k'_h × k'_L de blocos e o Lema 7 para
grades retangulares, dá 2^{Ω(h)} para h×L com h ≤ L. Isso não foi escrito em detalhe nem
verificado.

---

## 3. O que foi verificado por computador (e o que não)

| item | script | resultado |
|---|---|---|
| contador `hc.c` | `compara_exp18.py` | 6×6 = 9862, 5×8 = 44 202 e 5×10 = 13 311 268 tours, iguais aos valores do exp. 18 e da OEIS |
| F1 (famílias com portas) | `hc.c` + `familia_colunas.py` | todos os membros conferidos em Python, como tours e com vetores distintos |
| F2, F2', F3 (catálogo) | `catalogo.py` → `catalogo.json`; `confere_catalogo.py` | reconferido em Python puro, independente do C |
| montagens globais do Teorema 1 | `familia_colunas.py` → `familia_colunas.json` | 15 casos, h de 5 a 23 e L de 10 a 26. Para uma faixa só, todos os membros. Para várias faixas, cerca de 3 100 membros. Em todos: tours, vetores distintos e 3 000 cruzados verificados pela checagem genérica (graus + conexidade). Nenhum cruzado é tour |
| prova construtiva do Teorema 2 | `ordem_arbitraria.py` → `ordem_arbitraria.json` | n ∈ {32, 38, 48} × 5 ordens (aleatória, colunas, bloco a bloco adversária, diagonal, espiral). Em todos: m ≥ garantido, tours, vetores distintos e 400 cruzados sem tour |
| consistência com o exp. 18 | `compara_exp18.py` | sem portas, o número de vetores de grau-esquerda distintos fica ≤ red do exp. 18 em todos os 6 cortes testados |

**Não verificado por computador (é argumento):** os Lemas 0 a 8 e a parte "para todo n, toda
ordem" dos teoremas.

**Ressalva sobre o contador.** As famílias de F1 vêm do `hc.c`, mas sua validade não depende dele,
porque cada membro foi reconferido em Python. Só o fato "2098 é o número **exato** para a = 5"
depende de a enumeração do `hc.c` ser completa. Isso é sustentado pelo total de 13 311 268 tours no
5×10 sem portas, igual à OEIS A175855. A cota usa só a existência das 2098 testemunhas.
