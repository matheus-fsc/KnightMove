# 22. Lema da moldura e existência do limite

Pergunta: as "portas de graça" nos cantos (as 8 arestas de canto de um retângulo
estão em todo passeio) bastam para colar blocos com **todos** os passeios,
N(h×L), em todo n par grande e não só em 420 | n? Isso fecharia a existência de
lim N(n)^{1/n²}.

## O que foi feito

- `prova.md`: o argumento completo, com lemas numerados. Os Lemas 1–3 tratam
  arestas de canto, a regra dos cortes e a unicidade das portas. O Lema 4 é a
  colagem do Teorema 3 da nota, o 5 a escada e o 6 a conexidade, que é o lema
  da moldura. Seguem os Teoremas A e B e o Corolário C.
- `construcao.py`: a construção de referência, para todo n par, h ≥ 6 e L ≥ 6
  par.
- `moldura.py`: acha todos os losangos entre arestas de canto, monta a árvore
  BFS e confere portas distintas e unicidade.
- `varre.py` → `varredura.json`: conexidade para h = 6..20, L = 6..24 par, mais
  6×30, 6×60, 6×100, 7×30, 7×60, 8×40, 30×30 e 40×40, com todo n par de 42 a
  240.
- `varre_grande.py` → `varredura_grande.json`: oito tamanhos com n = 242..600.
- `simula.py`, `passeio.c` → `simula.log`: colagem de verdade. Cada peça recebe
  um passeio achado por busca aleatória, as fusões da árvore são aplicadas e o
  resultado é conferido como ciclo hamiltoniano de n×n.

## A construção, em uma frase

Um anel de largura 12 (duas fileiras de peças com cortes a cada 6, defasados de
4, nos quatro lados) cerca faixas de blocos h×L. As faixas alternam o
deslocamento β, β+2, e por isso os blocos formam cadeias verticais em
zigue-zague. Cada cadeia encosta na escada de cima. As peças sem parceiro no
interior são a primeira das faixas pares e a última das ímpares, e encostam nas
escadas laterais. Para h ímpar, a escada lateral usa lacunas 6/8 com período 2h.

## Resultados

| item | status |
|---|---|
| Regra dos cortes (Lema 2) e unicidade das portas (Lema 3) | provado; formalizado em Lean (`exists_quad`, `quad_unique`) |
| Conexidade (Lema 6), para todo n par ≥ n0 | provado; **formalizado em Lean** (`Frame.connected`) |
| Conexidade, portas distintas e unicidade, 158 pares (h,L), n = 42..240, mais 8 pares com n = 242..600 | verificado, 0 falhas fora de n pequeno demais para a construção existir |
| Colagem real (ciclo hamiltoniano no fim) para 6×6, 7×8, 8×10, 6×14, 7×12, 10×10, 9×10 com n = 44..100, e 7×60 com n = 150..156 | verificado, 0 falhas em 408 colagens |
| Teorema B: lim_{n par} N(n)^{1/n²} existe e é sup N(h×L)^{1/(hL)} | provado (depende do Lema 6) |
| c ≥ 2,001846 para **todo** n par grande (D(7×60) ≤ N(7×60)) | provado, mesmo insumo exato da nota |
| N(7×60)^{1/420} ≈ 2,01466 | empírico: double do `g7.txt`, contagem exata não rodada |

Sobre a extrapolação "≈ 2,012 com 7×60": o valor medido é 2,01466, um pouco
acima. Ainda é ponto flutuante: para virar teorema, N(7×60) precisa da mesma
contagem exata mod primos + Brégman feita para D(7×60) (cerca de 10 h e 4 GB,
fora do orçamento desta rodada). Com 6×L a construção não passa de N(6×100)^{1/600}
≈ 1,9497. A faixa de altura 6 chega a ≈ 2,0004 quando L → ∞.

## Lema 5 da tightness (dica recebida)

Não foi preciso. O L do Lema 5 cola blocos *alinhados*, empilhados um sobre o
outro, com arestas prescritas `e_top` e `e_bot`. Para isso fixa passeios
B6/B8/B10/M/K que contêm essas arestas. Aqui todas as portas são arestas de
canto, que são forçadas. Assim nenhuma peça precisa de passeio fixo: basta
existir um, pelo teorema de Schwenk. Blocos alinhados nunca se fundem por
cantos (Lema 2: os cortes ficam a distância 0). Por isso a moldura usa escadas
defasadas e não o L. As "bordas irregulares de 2 linhas" desaparecem porque as
faixas são retas: o deslocamento fica nos cortes de coluna, β e β+2, e não nas
linhas.

## Prior art

Não achamos prova da existência de lim N(n)^{1/n²} para passeios do cavalo. A
nota (Conjectura 2) e a busca Scopus/WoS da nota registram isso como aberto.
Para ciclos hamiltonianos no reticulado quadrado L×L, a entropia por sítio
(≈ 1,47) aparece na física (Jacobsen–Kondev 1998, Higuchi 1998) como definição
e estimativa, sem prova de existência que tenhamos achado. O passo
"supremo ⇒ limite" é o Fekete com erro de borda padrão (Hammersley; Oh 2016 para
mosaicos de nós, na versão de duas variáveis). A colagem por 2-troca é a de
Lee–Takefuji 1994 e Parberry 1997, e o lema abstrato é o da nota. O que
parece novo aqui é o uso das arestas de canto como portas sem custo e a moldura
de escadas. **Não reivindicamos novidade antes de uma busca dedicada.**

## Limitações

- O Lema 6 tem muitos casos de resíduo, mod 6 e mod 2h. A
  varredura é finita e cobre todos os resíduos até n = 240 (600 para 8 pares).
  Desde 28/12/2026 a prova está formalizada em Lean 4 (`Frame.connected` e
  `teoremaB`, em `formalization/lean/KnightTour/TeoremaB/`); a varredura é só
  conferência extra.
- n0(h,L) é o menor n em que a construção existe: é preciso K ≥ 1 (ou 2) e
  J ≥ 0. Os valores medidos estão em `varredura.json`, entre 42 e 66 para os
  tamanhos testados. Em Lean está provado que n ≥ 46 + 2h + 2L basta
  (`frame_bound`).
- O buscador de passeios (`passeio.c`) não sorteia passeios uniformemente.
  Isso não afeta a prova (Lema 4 vale para qualquer escolha) e serve só de
  teste de sanidade.
- Quadrados m×m com m ímpar e retângulos com h ou L < 6 ficam fora do
  Teorema A. Os ímpares têm N = 0. Os com lado 5 não foram tratados: lá a
  lacuna 2h − 6 = 4 não fecha a escada.

## Veredito

**Positivo; o Lema 6 e o Teorema B estão provados em Lean 4.** A moldura existe: um anel de
escadas de largura 12 fecha a lacuna para todo n par ≥ n0. Com isso o limite
c = lim_{n par} N(n)^{1/n²} existe e é igual a sup_{h,L≥6} N(h×L)^{1/(hL)}.
A cota c ≥ 2,001846 vale para todo n par grande, não só para 420 | n. Uma cota
rigorosa acima disso pede uma contagem exata de N(h×L), por exemplo N(7×60),
que não foi feita.

`figura.py` gera a figura da moldura do artigo (`nota/fig_frame.tex`) a partir de `construcao.py`.
