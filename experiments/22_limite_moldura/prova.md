# Lema da moldura e existência do limite de N(n)^{1/n²}

Estado: **prova escrita à mão + verificação computacional finita, sem revisão
externa.** Separação explícita: §1–§5 são o argumento; §6 é o que foi conferido
por computador (e não é premissa de nada em §1–§5).

Notação: tabuleiro n×n, casas (linha, coluna), 0-indexadas. Retângulos são
semiabertos `[r0,r1)×[c0,c1)`. N(h×w) = número de passeios fechados
(ciclos hamiltonianos não orientados) do grafo do cavalo em h×w; N(n) = N(n×n).

---

## 1. Arestas de canto e a regra dos cortes

**Lema 1 (arestas de canto forçadas).** Se um retângulo P tem os dois lados ≥ 3,
cada casa de canto de P tem exatamente 2 vizinhos de cavalo dentro de P. Logo as
8 arestas de canto de P (2 por canto) estão em todo ciclo hamiltoniano de P.

*Prova.* O canto (0,0) só alcança (1,2) e (2,1). ∎

Uma aresta de canto é **íngreme** se o deslocamento é (2,±1) e **deitada** se é
(1,±2).

**Lema 2 (regra dos cortes).** Sejam P e Q retângulos disjuntos com todos os
lados ≥ 5, P à esquerda e Q à direita da mesma reta vertical x (P termina na
coluna x−1, Q começa na coluna x). Chame de *cortes* as linhas onde um retângulo
começa ou termina ao longo da reta. Se um corte a de P e um corte b de Q
satisfazem |a−b| ∈ {2,4} e os dois retângulos cobrem a faixa de linhas
`[min(a,b), max(a,b))`, então há um losango de cavalo entre uma aresta de canto
íngreme de P e uma aresta de canto íngreme de Q. O mesmo vale, transposto, para
retas horizontais, com arestas deitadas.

*Prova.* Caso P termina em a = r2+1 (última linha r2) e Q começa em
b = a−2 ou a−4. Aresta de P: (r2−2, x−2)–(r2, x−1) (canto inferior direito).
Aresta de Q: (b, x)–(b+2, x+1) (canto superior esquerdo). Os pares
(r2−2,x−2)→(b,x) e (r2,x−1)→(b+2,x+1) têm o mesmo deslocamento (b−r2+2, 2),
que vale (1,2) se b = a−2 e (−1,2) se b = a−4: movimento de cavalo. As duas
arestas são paralelas, logo os quatro vértices formam um 4-ciclo
(paralelogramo). O caso em que P começa em a e Q termina em b = a+2 ou a+4 é o
espelho vertical (canto superior direito de P, inferior esquerdo de Q). ∎

Equivalente operacional, usado em toda a construção: **ao longo de uma reta que
separa duas fileiras de peças, cada par de cortes (um de cada lado, nenhum nas
pontas da reta) a distância 2 ou 4 funde as duas peças que cobrem o segmento
entre os cortes.**

**Lema 3 (unicidade das portas).** Numa partição em retângulos de lados ≥ 5,
cada aresta de canto participa de no máximo um losango do Lema 2.

*Prova.* A aresta íngreme do canto inferior direito de P (última linha r2,
reta x) só faz losango com a aresta de canto superior esquerdo de uma peça cuja
casa de canto é (r2−1, x) ou (r2−3, x). Uma peça com canto em (r2−3, x) tem
altura ≥ 5 e contém (r2−1, x), então no máximo uma das duas casas é canto
superior esquerdo de alguma peça. Os outros 7 tipos de aresta são simétricos. ∎

**Lema 4 (colagem; Teorema 3 da nota, formalizado em Lean).** Se o grafo cujos
vértices são as peças e cujas arestas são os losangos do Lema 2 é conexo, então

  N(n) ≥ ∏_peças N(peça).

*Prova.* Tome uma árvore geradora com raiz qualquer, em ordem BFS. É um *gluing
datum* da Definição 4 da nota: pai antes do filho, portas = as duas arestas de
canto do losango. As portas são distintas pelo Lema 3 (cada aresta determina seu
losango). Toda família de ciclos hamiltonianos das peças é admissível, porque
pelo Lema 1 todo ciclo de uma peça contém todas as suas arestas de canto. O
Teorema 3 da nota (Lemas 5–7, `GluingData` em Lean) dá a injeção. ∎

Isto é o que as "portas de graça" compram: os blocos entram com **todos** os
passeios, N(h×L), e não só os D(h×L) com portas prescritas.

---

## 2. Escadas (ladders)

**Lema 5 (escada).** Sejam S (fileira externa) e S' (fileira interna) duas
fileiras adjacentes de peças ao longo de uma reta, com cortes internos
c'_1 < … < c'_k em S' (lacunas c'_{i+1} − c'_i ∈ {6, 8}, a última igual a 6) e
cortes c_i = c'_i + 4 (i = 1..k−1) em S. Então todas as peças de S e todas as de
S' exceto a primeira e a última formam um caminho no grafo de fusões.

*Prova.* c_i dista 4 de c'_i e g_i − 4 ∈ {2,4} de c'_{i+1}. Pelo Lema 2, o par
(c_i, c'_i) funde A_{i−1} com B_i e o par (c_i, c'_{i+1}) funde A_i com B_i, onde
A_i = [c_i, c_{i+1}) e B_i = [c'_i, c'_{i+1}). Caminho:
A_0 – B_1 – A_1 – B_2 – … – B_{k−1} – A_{k−1}. ∎

A versão espelhada (c_i = c'_i − 4, sem o primeiro, primeira lacuna 6) vale
igual. Com lacunas todas 6, isto é a escada de passo 6 com defasagem 4, que é o
"zigue-zague" de peças 6×w.

---

## 3. A construção (para h ≥ 6, L ≥ 6 par, n par ≥ n0(h,L))

Blocos h×L (h linhas, L colunas). Como N(h×L) = N(L×h), basta L par; isto cobre
todo h×L com hL par (por exemplo 7×60 com h = 7, L = 60).

**Colunas.** F1 = [0,6), F2 = [6,12) | interior [12, n−12), largura W = n−24 |
G2 = [n−12, n−6), G1 = [n−6, n).

**Linhas.** T1 = [0,6), T2 = [6,12) | faixas de blocos [12, Y1), altura h cada,
K faixas | B2 = [Y1, Y1+s2) | B1 = [Y1+s2, n), altura s1.

**Escada de cima (T1, T2) e de baixo (B2, B1)**, no interior das colunas,
coordenadas relativas a x = 12: u1 ∈ {8,10,12} com u1 ≡ n−4 (mod 6);
T2 = B2 = {u1−2, u1+4, …, W−6}, T1 = B1 = {u1, u1+6, …, W−10}. (Lema 5
espelhado; W − u1 ≡ 4 (mod 6) garante que as pontas caem em W−6 e W−10.)

**Escadas laterais (F1,F2) e (G2,G1)**, mesmos cortes nas duas:
- h par: s1 ∈ {6,8,10} com n − s1 ≡ 4 (mod 6); K = ⌊(n−18−s1)/h⌋, tirando
  uma faixa se s2 = n−12−Kh−s1 ≡ 2 (mod 6); F2 = {8, 14, …, n−s1−2}; F1 = F2 + 4 sem o último.
- h ímpar: s2 = 10, K par; com E_i = 12 + 2hi, F2 contém 8 e todos os
  E_i − 4, E_i + 2 (i = 0..K/2), completado com lacunas 6/8 (2h−6 ≥ 8, ≠ 10, é
  sempre soma de 6 e 8), e termina em n−s1−2 = Y1+8 (última lacuna 6);
  F1 = F2 + 4 sem o último.

**Faixas de blocos.** β = u1. Faixa k par: cortes β, β+L, …, β+JL; faixa ímpar:
os mesmos + 2. J = ⌊(W−10−β)/L⌋, menos 1 se β+JL ≡ u1−2 (mod 6).
Peças: primeira [0,β) ou [0,β+2); blocos h×L; última de largura ≥ 8.

Todas as peças têm lados ≥ 5 e não ambos ímpares, logo têm passeio fechado
(Schwenk 1991). Número de blocos h×L: ≥ K·J, com
K ≥ (n−28)/h − 2 e J ≥ (n−46)/L − 2.

Arquivo: `construcao.py` (função `constroi`), que é a definição de referência.

---

## 4. Conexidade (Lema 6, o lema da moldura)

**Lema 6.** Com a construção de §3, o grafo de fusões é conexo.

*Prova.* Partes, cada uma conexa:

- 𝓕 = F1 ∪ (F2 sem 1ª e última peça), 𝓖 idem, 𝓣 = T1 ∪ (T2 sem pontas),
  𝓑 = B1 ∪ (B2 sem pontas): caminhos pelo Lema 5.
- **Cadeias.** Entre faixas consecutivas, o par de cortes (β+jL, β+2+jL) está a
  distância 2 e funde P_j = [β+jL, …) da faixa par com Q_{j−1} = […, β+2+jL) da
  faixa ímpar (Q_{−1} = primeira peça ímpar). Para cada j = 0..J, a cadeia
  𝒞_j = {P_j nas faixas pares, Q_{j−1} nas ímpares} atravessa todas as faixas.
  Sobram só as primeiras peças das faixas pares (A^k) e as últimas das ímpares
  (Z^k): é a obstrução de descida (a faixa com o menor primeiro corte tem a
  primeira peça sem parceiro no interior), que obriga a existir moldura.

Ligações (cada uma é um par de cortes a distância 2 ou 4, Lema 2):

1. **𝒞_j → 𝓣**, para todo j: com τ ≡ u1−2 (mod 6) e x_j = β+jL:
   se jL ≡ 0, T2 tem corte x_j+4; se jL ≡ 2, corte x_j+2 (j ≥ 1);
   se jL ≡ 4 (j < J), corte x_{j+1}−2 ou x_{j+1}−4; o caso j = J, JL ≡ 4 é
   excluído pela escolha de J. Em todos os casos a peça de T2 envolvida não é
   ponta (corte ≥ u1+4 à esquerda, ≤ W−12 à direita), logo está em 𝓣.
2. **𝓕 → 𝓣**: F2 tem corte 14 e a faixa 0 começa na linha 12: o par (14, 12)
   funde a peça [8,14) de F2 (em 𝓕) com A^0 = [0,β) da faixa 0. O par
   (u1−2, β) = (u1−2, u1), a distância 2, funde A^0 com a 2ª peça de T2,
   [u1−2, u1+4), que está em 𝓣. Logo 𝓕 – A^0 – 𝓣.
3. **𝓖 → 𝒞_J**: G2 tem corte 14: funde [8,14) de G2 com a última peça da
   faixa 0, que é P_J ∈ 𝒞_J.
4. **𝓑 → 𝒞_0**: última faixa par: B2 tem corte β+4, funde P_0 com a 2ª peça
   de B2; última faixa ímpar: B2 tem corte β−2 = u1−2, distância 4 de β+2, funde
   Q_{−1} com a 2ª peça de B2.
5. **Pontas das escadas**: 1ª peça de F2 e 1ª de T2 pelo par (8, 6); 1ª de T2 e
   [8,14) de F2 pelo par (8, 12). Simétrico à direita (G2, última de T2). Em
   baixo: última de F2 com 1ª de B2 pelo par (n−s1−2, n−s1); 1ª de B2 com uma
   peça de 𝓕 pelo corte de F2 em Y1+2 ou Y1+4 (h par: s2 ≢ 2 (mod 6);
   h ímpar: Y1 = E_{K/2}, e F2 ∋ Y1+2).
6. **Becos**: A^k (faixa par k, linhas [y, y+h)) liga-se a 𝓕: h par, F2 ≡ 2
   (mod 6) tem corte em y+2 ou y+4 se y ≢ 2, senão em y+h−2 ou y+h−4 (h ≢ 0);
   se 6 | h, y ≡ 0 sempre. h ímpar: y = E_i e F2 ∋ E_i+2. Z^k liga-se a 𝓖 do
   mesmo modo (h ímpar: corte E_{i+1}−4).

Toda peça está em uma das partes ou é ponta/beco ligado acima. ∎

---

## 5. Teoremas

**Teorema A (moldura).** Para h ≥ 6, L ≥ 6 par e todo n par ≥ n0(h,L),

  N(n) ≥ N(h×L)^{K·J},  com  K·J·hL ≥ (n − 28 − 2h)(n − 46 − 2L).

Em particular liminf_{n par} N(n)^{1/n²} ≥ N(h×L)^{1/(hL)}.

**Teorema B (o limite existe).**

  c := lim_{n par} N(n)^{1/n²} existe e c = sup_{m par ≥ 6} N(m)^{1/m²}
      = sup_{h,L ≥ 6} N(h×L)^{1/(hL)}.

*Prova (passo tipo Fekete).* Seja s = sup_{h,L≥6} N(h×L)^{1/(hL)} ≤ 4 (cota
trivial). Para qualquer retângulo (h, L) com hL par, transpondo se preciso para
ter L par, o Teorema A dá liminf ≥ N(h×L)^{1/(hL)}; se hL é ímpar, N(h×L) = 0 e
não há o que provar. Logo liminf ≥ s. Por outro lado, para cada n par ≥ 6,
N(n)^{1/n²} é um dos termos do supremo (h = L = n), então limsup ≤ s. Assim
liminf = limsup = s, e o supremo sobre quadrados está entre os dois. ∎

Observação: não é preciso subaditividade exata em n (que não vale de forma
simples porque n mod h varia); a moldura de largura constante custa só a
fração O(1/n) de casas fora dos blocos, que some no limite. É o Fekete
"com erro de borda" padrão (Hammersley para caminhos auto-evitantes; Oh 2016
para mosaicos de nós usa a versão de duas variáveis).

**Corolário C (cota inferior para todo n par grande).**
D(7×60) ≤ N(7×60), e D(7×60) é o inteiro exato de 127 dígitos da nota. Logo

  c ≥ N(7×60)^{1/420} ≥ D(7×60)^{1/420} ≥ 2,001846,

e N(n) ≥ 2,001846^{(n−42)(n−166)} para todo n par ≥ n0 — não só 420 | n.
Com N(7×60) no lugar de D(7×60): ≈ 2,01466 por casa [**Empírico**: vem do
valor em ponto flutuante de `faixas_R7/g7.txt`; a contagem exata de N(7×60)
mod primos + Brégman, como foi feita para D, não foi rodada (≈10 h, 4 GB)].
