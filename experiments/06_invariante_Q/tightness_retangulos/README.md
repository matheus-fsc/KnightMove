# Tightness nos retângulos: deficit 3 com lados >= 6, deficit 9 em 5×L

Data: 24/12/2026. Origem: `prova_retangulos_auditoria.md` (texto da auditoria
externa, mantido aqui sem alteração). Este README traz a prova relida como
adversário, com as verificações finitas refeitas por código escrito aqui,
independente de `sh.cpp`, `r2.cpp`, `t.cpp` e `faixas.py` da auditoria e de
`certificado_L.json`.

**Status, em uma linha.** Prova escrita, partes finitas verificadas por
código próprio, sem revisão externa e sem Lean. Não achei furo que derrube o
enunciado; achei uma lacuna de redação na conexidade dos núcleos (§5), que se
fecha com uma indução nas duas direções ou com o `bulkR_connected` do Lean.

## 1. Enunciados

Notação: `D(X)` é o espaço gerado pelas somas `T + T'` de passeios fechados de
X, `Z(H)` o espaço de ciclos de H sobre F₂, `β₁ = E − V + 1`.

O **núcleo** `N(a×b)` é o grafo do cavalo induzido no retângulo sem os 4
cantos; se `a = 5`, também sem as casas `(2,1)` e `(2,b−2)`.

> **Teorema 1.** Para `a, b >= 6` com `ab` par: `D(a×b) = Z(N(a×b))`, ou seja,
> `rank Ham(a×b) = β₁ − 3`.
>
> **Teorema 2.** Para `L >= 8` par: `D(5×L) = Z(N(5×L))`, ou seja,
> `rank Ham(5×L) = β₁ − 9`.
>
> **Corolário (hexágonos).** Para todo `n` par `>= 8`, os hexágonos que são
> diferença de dois passeios do `n×n` geram `Z_bulk(n)`. (Medido também em
> `n = 6`, ver §6.)

## 2. A cota superior e o porquê do 9

Todo passeio contém as arestas das casas de grau 2. Em altura 5, os cantos
`(0,0)` e `(4,0)` têm vizinhos `{(1,2),(2,1)}` e `{(3,2),(2,1)}`: o vizinho
`(2,1)` é comum e as duas arestas forçadas o saturam. As outras 4 arestas de
`(2,1)` nunca aparecem, e as 2 forçadas aparecem sempre; logo `T + T'` não toca
`(2,1)`. O mesmo vale em `(2,L−2)`. Então `D(5×L) ⊆ Z(N(5×L))`.

Arestas retiradas: 8 de canto mais 4 em cada uma das 2 casas, 16 no total;
casas retiradas: 6. Com o núcleo conexo, `dim Z(N) = (E − 16) − (V − 6) + 1 =
β₁ − 10`. Como `Ham = F₂·T₀ ⊕ D` (T₀ usa arestas de canto, que nenhuma
diferença usa), `rank Ham <= 1 + β₁ − 10 = β₁ − 9`. Com lados `>= 6` os cantos
não têm vizinho comum, sai só `β₁ − 3`.

## 3. O passo indutivo

Tabuleiro `a×b` (a linhas, b colunas), passo `w = 6` se `a >= 6`, `w = 8` se
`a = 5`; `m = b − w`; `A` = colunas `[0,m)`, `B` = colunas `[w,b)`.

1. **Colagem (Lema 1 de `../tightness_inducao/prova_passo.md`).** Se a faixa
   `a×w` das colunas `[m,b)` tem um passeio que contém `q = (3,m)-(1,m+1)`,
   então todo passeio t de A se cola por 2-troca: `g(t) = t + T_faixa +
   {ab, q, ax, by}`, com `a = (0,m−1)` (canto de A, grau 2), `b = (2,m−2)`,
   `x = (1,m+1)`, `y = (3,m)`. `g(t) + g(t') = t + t'`, logo `D(a×b) ⊇ D(A)`.
   Para B, a reflexão horizontal.
2. **Cobertura.** `N(A) ∪ N(B) = N(a×b)` para `b >= 2w + 6` (b >= 18 se
   `a >= 6`, b >= 22 se `a = 5`). *Prova (reescrita aqui, mais curta que a
   original):* uma aresta ocupa no máximo 3 colunas consecutivas. Se a maior
   coluna é `<= m−3`, a aresta está em A e não toca casa retirada de A no lado
   interno (colunas `m−2`, `m−1`); as retiradas do lado externo são as mesmas
   do tabuleiro grande. Senão, a menor coluna é `>= m−4 >= w+2`, e o argumento
   espelhado a põe em B. ∎
3. **Interseção.** `N(A) ∩ N(B)` (casas e arestas) é exatamente o núcleo do
   retângulo `a×(m−w)` nas colunas `[w,m)`: as casas retiradas que caem nessa
   faixa são as de A nas colunas `m−2, m−1` e as de B nas colunas `w, w+1`, que
   são o padrão de núcleo do retângulo menor. Lado `m − w = b − 2w >= 6`.
4. **Mayer-Vietoris** (interseção conexa): `Z(N(A)) + Z(N(B)) = Z(N(a×b))`.
   Com a hipótese `D(A) = Z(N(A))`, `D(B) = Z(N(B))` e a cota superior,
   `D(a×b) = Z(N(a×b))`. ∎

**Ordem da indução.** Teorema 1: indução em `a + b`. Se `a, b <= 17`, é base.
Se `b >= 18`, passo em b a partir de `a×(b−6)` (mesma paridade de área). Se
`a >= 18`, transpõe e faz o passo em a, com a faixa `b×6`; isso pede a faixa
`k×6` com q para **todo** `k >= 6`, que é a construção uniforme do item 1
abaixo. Teorema 2: base `L = 8, 10, ..., 20`; o passo `L−8 → L` vale para
`L >= 22`, com `L − 8 >= 14` (nunca cai no `5×6`).

## 4. Verificações finitas, com código próprio

| verificação | resultado | código / log |
|---|---|---|
| bases `[6,17]²` com área par (57 pares) e `5×8, ..., 5×22` | **65 de 65** com cota inferior = cota superior | `posto_ret.cpp`, `bases.txt` |
| `5×8` exato | 44.202 passeios, rank 42 = β₁ − 9 | `enumera_ret.cpp`, `funcionais.py` |
| fora da base (conferência) | `5×24`, `5×30`, `6×25`, `7×30`, `18×20`: todos iguais | `hexagonos_e_extras.txt` |
| faixa `a×6` com q, blocos achados aqui (B_r, r = 6..11, e M) | construída e conferida para `a = 6..200`, zero falhas | `verifica_passo.py`, `verifica_passo.txt` |
| faixa `5×8` com q | existe | idem |
| Lema 1 ponta a ponta | `6×18`, `7×18`, `8×18`, `6×21` (w = 6), `5×22`, `5×26` (w = 8): colados hamiltonianos, somas preservadas | idem |
| cobertura, interseção, conexidade da interseção | `a = 6..30`, `b = 18..60` (w = 6) e `5×22` a `5×80` (w = 8): zero falhas | idem |
| núcleos conexos | bases `{6,7}²`, `5×6`, `5×7`; varredura `a, k <= 30` e `5×k`, `k <= 60` | idem |
| hexágonos só (corolário) | `n = 6, 8, 10, 12, 14`: os flips de hexágono aceitos geram `Z_bulk` | `hexagonos_e_extras.txt` |

Como funciona `posto_ret.cpp`: a cota superior é a propagação de grau (casa
com 2 arestas não proibidas força as duas; casa com 2 forçadas proíbe as
outras), e `D ⊆ Z(livres)`. A cota inferior é o posto dos ciclos trocados por
uma cadeia de flips (4 e 6 ciclos alternados) sobre passeios, mais 1. As duas
coincidem, logo o valor é exato sem precisar de uniformidade da cadeia.

**Comparação com o código da auditoria.** Os mesmos 60 tabuleiros de
`bases.txt` da auditoria deram os mesmos valores aqui; os 5 a mais (`5×8` a
`5×16`, que a auditoria citava de rodada anterior) também batem.

## 5. Leitura adversarial: o que foi procurado

| ponto | veredito |
|---|---|
| cobertura para b pequeno | o limiar `b >= 2w+6` está provado (§3, item 2); abaixo dele a base cobre. Por curiosidade, a cobertura vale também em `b = 17` (w = 6) e `5×20`, `5×21` (w = 8), mas isso não é usado |
| `w = 8` em altura 5 | necessário: com `w = 6` a interseção seria `5×(b−12)` e o passo cairia em `5×6` (deficit 27). Com `w = 8`, `L − 8 >= 14` e a interseção é `5×(L−16)`, `L − 16 >= 6`, núcleo conexo. A faixa `5×8` com q existe |
| base `[6,17]` | suficiente: o passo em b pede `b >= 18`, e todo `b >= 18` desce por 6 até `[12,17]`. Os 57 pares e as transpostas estão cobertos (rank é simétrico) |
| faixa `k×6` para todo k | o passo em a precisa dela para todo `k >= 6`, não só `[6,17]`. A construção por blocos é uniforme: as condições (arestas exigidas presentes e distintas em B_r e M; arestas novas de cavalo) não dependem de k |
| **conexidade dos núcleos** | **lacuna de redação.** O texto original diz "indução em k, com base finita". Para `a >= 6` isso não basta: a indução em k (k−2 → k) deixa como base `a×6` e `a×7` para **todo** a, que é infinito. Conserto: induzir também em a (a divisão por linhas vale para `a >= 8`, por simetria do bulk), com base `{6,7}²`; ou citar `bulkR_connected` (Lean, sem sorry), como faz `prova_passo.md`. Para `a = 5` a indução em k com base `5×6`, `5×7` fecha (a divisão por colunas falha em k = 7 para a = 5, mas k = 7 é base) |
| Mayer-Vietoris | a interseção usada é o complexo `(V₁∩V₂, E₁∩E₂)`, que aqui é o subgrafo induzido no núcleo menor; conexo pelo item acima |
| Lema 0 em 5×L | `T₀ ∉ D` porque T₀ usa arestas de canto; vale igual |
| corolário dos hexágonos | a colagem leva um hexágono `h = T + T'` de A em `g(T) + g(T')`, de novo um hexágono que é diferença de passeios. O passo é o quadrado `n−6 → n` de `prova_passo.md` (que depende do Lema 5 daquele arquivo, não reverificado aqui). Bases 8, 10, 12, 14 conferidas só com hexágonos; o 6 também passa |

## 6. Em 3×L: os 2 funcionais que faltavam (item 3c)

Em `3×L` o deficit é 11 e a propagação de grau explica 9. Com enumeração exata
(`enumera_ret.cpp`: 16, 176, 1536, 15.424 e 147.728 passeios em `3×10` a
`3×18`; o
mesmo enumerador dá 9862 no `6×6` e 8 no `5×6`) e o espaço `A = {f : f·T = 0 para todo T}` calculado
em `funcionais.py`:

| tabuleiro | rank Ham | deficit | previsto por grau | funcionais extras de menor peso |
|---|---|---|---|---|
| `3×12` | 16 | 11 | 9 | `x[(0,1)-(1,3)] + x[(0,2)-(2,1)]` e o espelho na ponta direita |
| `3×14` | 22 | 11 | 9 | idem |
| `3×16` | 28 | 11 | 9 | idem |
| `3×18` | 34 | 11 | 9 | idem |
| `3×10` | 5 | 16 | 9 | 7 extras: arestas a mais nunca usadas e pares |

**O funcional, e por que vale (prova).** Na ponta esquerda do `3×L`, as casas
de grau 2 formam dois caminhos forçados:
`P₁ = (0,1)-(2,0)-(1,2)-(0,0)-(2,1)` e `P₂ = (0,2)-(1,0)-(2,2)`. A ponta
`(0,1)` de P₁ precisa de mais uma aresta, `(2,2)` ou `(1,3)`; a ponta `(2,1)`
precisa de `(0,2)` ou `(1,3)`. As duas em `(1,3)` fecham P₁ num ciclo de 6
casas; `(0,1)-(2,2)` com `(2,1)-(0,2)` fecham `P₁ ∪ P₂` num ciclo de 8 casas.
Sobram dois casos, e nos dois as arestas `(0,1)-(1,3)` e `(0,2)-(2,1)` entram
juntas ou ficam fora juntas. Logo
`x[(0,1)-(1,3)] + x[(0,2)-(2,1)] = 0` em todo passeio de todo `3×L`. É **local**, mas não é de grau: é eliminação de
subciclo, que a propagação de grau não enxerga. O espelho dá o outro.

**Status.** O argumento acima é prova de que os 2 funcionais anulam todos os
passeios. Que eles sejam independentes das restrições de grau e que não haja
outros (deficit exatamente 11) está **medido** em `L = 12, 14, 16, 18` por
enumeração, não provado para todo L.

## 7. Prior art

`docs/prior-art.md` registra a tightness só para `n` fixos e o enquadramento
(Hamilton space) como conhecido. A colagem por 2-troca é clássica
(Cull-De Curtins, Schwenk, Parberry) e Mayer-Vietoris para grafos é padrão. O
que pode ser novo é o enunciado para todos os retângulos e o valor 9 em altura
5; não foi feita busca na literatura de Hamilton space especificamente para
retângulos, então **não reivindicamos novidade**.

## Arquivos

| arquivo | o que faz |
|---|---|
| `posto_ret.cpp` | cota superior por propagação de grau e cota inferior por flips; `posto_ret R C segundos [hex] [semente]` |
| `enumera_ret.cpp` | enumeração exata dos passeios de `R×C` (para tabuleiros pequenos) |
| `funcionais.py` | rank exato, arestas sempre/nunca usadas, funcionais que anulam todos os passeios e não vêm do grau |
| `verifica_passo.py` | blocos das faixas, colagem, Lema 1 ponta a ponta, cobertura, interseção, conexidade |
| `bases.txt`, `hexagonos_e_extras.txt`, `verifica_passo.txt`, `funcionais.txt` | saídas |
| `prova_retangulos_auditoria.md` | texto original da auditoria |

```sh
g++ -O2 -march=native -std=c++17 -o posto_ret posto_ret.cpp
g++ -O2 -std=c++17 -o enumera_ret enumera_ret.cpp
./posto_ret 16 17 300            # uma linha por tabuleiro
./enumera_ret 3 16 t316.txt && python funcionais.py t316.txt 4
python verifica_passo.py
```

## Veredito

**Positivo, com ressalva de revisão.** A prova passa na leitura adversarial:
cobertura, interseção, base, faixas uniformes e o caso `w = 8` estão corretos,
e as partes finitas foram refeitas com código independente (65 bases, faixas
até `a = 200`, cobertura e interseção em varreduras largas). A única falha é
de redação, na conexidade dos núcleos com `a >= 6`, e se conserta com indução
nas duas direções ou com `bulkR_connected`. Ficam provados (por escrito, sem
revisão externa nem Lean): deficit 3 em todo `a×b` com lados `>= 6` e área
par, deficit 9 em todo `5×L` com L par `>= 8`. No `3×L`, os 2 funcionais
extras são locais (eliminação de subciclo nas pontas), com prova de que
anulam todos os passeios; a igualdade deficit = 11 está medida, não provada
para todo L.

## Adendo de 25/12/2026: conexidade dos núcleos sem Lean

A lacuna de redação do §5 (conexidade dos núcleos com `a >= 6`) está fechada
por escrito em `conexidade_nucleos.md`: indução dupla em `(a, k)`, passo em k
para `k >= 8` (divisão por colunas `[0,k−2)` e `[2,k)`), passo em a para
`a >= 8` (transposição), base `{6,7}²`. A base já estava conferida em
`verifica_passo.txt` e foi reconferida à parte. Com isso a prova dos
retângulos não depende do `bulkR_connected` do Lean. O texto da auditoria
(`prova_retangulos_auditoria.md`) e o veredito acima ficam como estavam.
