# Passo de indução `tight(n−6) ⇒ tight(n)` e a tightness para todo n par

Data: 24/12/2026. Escrito sobre o trabalho não versionado desta pasta
(`lib_passo.py`, `t1.py` a `t4.py`, `logs/`). Os scripts novos são
`verifica_mv.py`, `verifica_L.py`, `verifica_colagem.py` e o certificado
`certificado_L.json`.

**Status, em uma linha.** O passo vale para todo n par ≥ 16, e a prova abaixo
está completa. Ela depende de três verificações finitas e de um teorema já
formalizado em Lean. Com os casos-base n ∈ {6, 8, 10, 12, 14}, já certificados
no repositório, segue a tightness `rank Ham(n) = β₁(n) − 3` para **todo n par
≥ 6**. O texto **não foi formalizado** em Lean nem revisado por terceiros. Até
lá, trate-o como prova escrita, não como teorema estabelecido.

> **Esclarecimento de 25/12/2026.** O "teorema já formalizado em Lean" acima é
> só o `bulkR_connected` (conexidade da interseção, n ≥ 18). Os casos-base n ∈ {6, 8, 10, 12, 14} são
> certificados **fora do Lean** (`tightness_witnesses/`). O Lean prova `Q(n) = 3`
> e a redução na forma abstrata; a ponte com o `Ham` combinatório (camada L4 de
> `Reduction.lean`) está aberta. O caso base da tightness **não** está em Lean.

---

## 0. Notação e reformulação

- `G_n` é o grafo do cavalo no tabuleiro n×n, e `K_n` é o conjunto dos 4 cantos.
- Para um retângulo X, `bulk(X)` é o grafo do cavalo induzido em X menos os 4
  cantos de X. Escrevemos `Z(H)` para o espaço de ciclos sobre F₂ de um grafo H
  e `Z_bulk(n) = Z(bulk([0,n)²))`, que tem dimensão `3n² − 12n + 5 = β₁(n) − 4`.
- `D(n)` é o espaço gerado pelas somas `T + T'` de passeios fechados do n×n.

**Lema 0 (reformulação).** `tight(n)`, isto é, `rank Ham(n) = β₁(n) − 3`,
equivale a `D(n) = Z_bulk(n)`.

*Prova.* Todo passeio contém as 8 arestas de canto, porque os cantos têm grau 2.
Logo `T + T'` é um subgrafo par que evita os cantos: `D(n) ⊆ Z_bulk(n)`. Além
disso, `Ham(n) = F₂·T₀ ⊕ D(n)`, já que T₀ ∉ D(n), pois T₀ usa arestas de canto.
Então `rank Ham = 1 + dim D ≤ 1 + β₁ − 4`, com igualdade se e só se
`D = Z_bulk`. ∎

(A forma "Z_bulk ⊆ Span Ham" do FLIP_GRAPH_RESULTS é equivalente: se
`z = εT₀ + d`, olhar uma aresta de canto força ε = 0.)

---

## 1. Enunciado

Seja n par ≥ 16 e m = n − 6. Os quatro sub-tabuleiros de canto, de lado m, são

```
A = [0,m)×[0,m)   B = [0,m)×[6,n)   C = [6,n)×[0,m)   D = [6,n)×[6,n)
```

Denotamos também por A, B, C, D os grafos `bulk(·)` correspondentes.

> **Teorema (passo).** Para n par ≥ 16: `tight(n−6) ⇒ tight(n)`.
>
> **Corolário.** `tight(n)` para todo n par ≥ 6.

*Prova do corolário a partir do teorema.* Os casos 6, 8, 10, 12 e 14 estão
certificados (§5). O passo leva 10 → 16 → 22 → …, 12 → 18 → 24 → … e
14 → 20 → 26 → …, o que cobre todo n par ≥ 10. ∎

A prova do teorema encadeia três fatos:

```
(I)  colagem:        D(n) ⊇ ι_X(D(m))           para X ∈ {A,B,C,D}   [Lemas 1, 5]
(II) hipótese:       D(m) = Z(bulk m×m)          (tight(m), Lema 0)
(III) Mayer–Vietoris: Z(A)+Z(B)+Z(C)+Z(D) = Z_bulk(n)                  [Lemas 2, 3, 4, MV]
```

Juntando, `Z_bulk(n) ⊆ D(n) ⊆ Z_bulk(n)`.

---

## 2. (I) Colagem do sub-tabuleiro

Seja `L = [0,n)² ∖ A`, o "L" de largura 6, e sejam
`q = (3,m)–(1,m+1)`, `a = (0,m−1)`, `b = (2,m−2)`, `x = (1,m+1)` e `y = (3,m)`.

**Lema da 2-troca (clássico).** Sejam C₁ e C₂ ciclos hamiltonianos de
conjuntos de vértices disjuntos V₁ e V₂, com ab ∈ C₁, xy ∈ C₂, a~x e b~y. Então
`C₁ + C₂ + {ab, xy, ax, by}` é um ciclo hamiltoniano de V₁ ∪ V₂: os caminhos
a…b e x…y se fecham por ax e by. ∎

**Lema 1.** Se L tem um passeio fechado T_L que contém q, então para todo
passeio t do sub-tabuleiro A,
`g(t) = t + T_L + {ab, q, ax, by}` é um passeio do n×n e `g(t) + g(t') = t + t'`.
Logo `D(n) ⊇ D(A)`. O mesmo vale para B, C e D, pelas simetrias do tabuleiro
(reflexões vertical, horizontal e a composta), que levam A em X e L no L de X.

*Prova.* `a = (0,m−1)` é canto de A e tem grau 2 em A, com vizinhos (1,m−3) e
(2,m−2). Então toda t contém ab. Temos a~x, porque a diferença é (1,2), e b~y,
porque a diferença é (1,2). Aplica-se a 2-troca. A igualdade das somas é
imediata. ∎

**Lema 5 (existência de T_L, uniforme em m).** Para todo m ≥ 6 par, L tem um
passeio fechado contendo q.

*Prova.* Divida o braço vertical `[0,m)×[m,n)` em blocos 6-largos de alturas
`r, 6, 6, …, 6`, de cima para baixo, com r ∈ {6, 8, 10} e r ≡ m (mod 6). Isso é
a partição `cortes(m)` do usuário. Depois vem o bloco de canto
`K = [m,n)×[m,n)`, e o braço horizontal é o transposto do vertical. Fixam-se,
**independentemente de m**, cinco passeios: B₆, B₈ e B₁₀ (r×6), M (6×6) e
K (6×6). Fixa-se também um padrão de colagem vertical, que remove
`e_bot = (−2,3)–(−1,1)` do bloco de cima e `e_top = (0,2)–(1,0)` do bloco de
baixo, em coordenadas relativas à fronteira, e adiciona `(−2,3)–(0,2)` e
`(−1,1)–(1,0)`. As condições finitas são:

- (R1) M contém e_top e e_bot. K contém e_top e e_topᵀ, que são distintas.
  B_r contém q e e_bot, com q ≠ e_bot, para r = 6, 8 e 10.
- (R2) Os dois pares adicionados são movimentos de cavalo. Isso é invariante
  por translação.

Colando em sequência ao longo do caminho de blocos
`B_r → M → … → M → K ← Mᵀ ← … ← B_rᵀ`, cada colagem une dois ciclos disjuntos
pela 2-troca. As arestas removidas são distintas e ainda estão presentes:

- num bloco intermediário, e_top fica nas linhas 0–1 e e_bot nas linhas h−2 e
  h−1, com h ≥ 6;
- em K, as duas arestas removidas são e_top e e_topᵀ;
- q fica nas linhas 1 e 3 de B_r e nunca é removida, porque a única remoção em
  B_r é e_bot, nas linhas r−2 e r−1 ≥ 4;
- as arestas adicionadas cruzam fronteiras e não são removidas depois.

Para cada m, o resultado é portanto um ciclo hamiltoniano de L que contém q.
Como (R1) e (R2) não dependem de m, a verificação é finita. ∎

*Verificado* (`verifica_L.py`, certificado em `certificado_L.json`): (R1) e
(R2) são verdadeiros. A construção explícita para m = 6, …, 60 dá ciclo
hamiltoniano contendo q em todos os casos, com zero falhas.
*Ponta a ponta* (`verifica_colagem.py`): para n = 16, …, 24, nos 4 cantos, os
colados são hamiltonianos e as somas são preservadas.

Observação: o `tourL` do usuário (`t2.py`, log `o2`) faz a mesma colagem com
blocos sorteados a cada n. Isso é evidência para n ≤ 40, mas não prova para
todo n. O Lema 5 troca o sorteio por blocos fixos, e é isso que torna o
argumento uniforme.

---

## 3. (III) Os quatro espaços de ciclos geram Z_bulk(n)

**Lema MV (Mayer–Vietoris para espaços de ciclos sobre F₂).** Sejam
G₁ = (V₁,E₁) e G₂ = (V₂,E₂) subgrafos, e suponha que o complexo interseção
`(V₁∩V₂, E₁∩E₂)` seja conexo. Então `Z(G₁ ∪ G₂) = Z(G₁) + Z(G₂)`.

*Prova.* Dado z ∈ Z(G₁∪G₂), escreva `α = z ∩ E₁` e `β = z ∖ E₁ ⊆ E₂`. Como
∂z = 0, temos ∂α = ∂β. Esse conjunto de vértices está em V₁ ∩ V₂ e tem
cardinalidade par. Pela conexidade da interseção, existe p ⊆ E₁ ∩ E₂ com
∂p = ∂α: basta emparelhar os vértices e somar caminhos. Então
`z = (α+p) + (β+p)`, com α+p ∈ Z(G₁) e β+p ∈ Z(G₂). ∎

Essa é a parte exata da sequência de Mayer–Vietoris
`H₁(G₁)⊕H₁(G₂) → H₁(G₁∪G₂) → H̃₀(G₁∩G₂)`, que é padrão. *Teste*
(`verifica_mv.py`): em 141 pares aleatórios de subgrafos do 7×7 com interseção
conexa, a igualdade vale em 141. Em 59 pares com interseção desconexa, a soma é
estritamente menor em 59.

Aplicação: primeiro `A∪B`, depois `C∪D`, e por fim `(A∪B)∪(C∪D)`.

**Lema 2 (cobertura).** Para m ≥ 10, vale `A ∪ B ∪ C ∪ D = bulk(n)` como
conjuntos de arestas.

*Prova.* Uma aresta ocupa um intervalo de linhas R de comprimento ≤ 3. Se R
contém m−1, então R ⊆ [m−3, m−1] ⊆ [6, n) e 6 ∉ R, porque m−3 > 6. Se R contém
6, então R ⊆ [4, 8] ⊆ [0, m) e m−1 ∉ R. Escolhe-se então um intervalo de
linhas, [0,m) ou [6,n), em que as linhas da aresta não tocam o extremo
"interno" (m−1 ou 6). Faz-se o mesmo nas colunas. No bloco X escolhido, um
canto tocado pela aresta teria as duas coordenadas em extremos externos, ou
seja, seria um canto de [0,n)², o que é excluído. ∎

*Verificado* para n = 16, …, 80. Em n = 14 (m = 8) a cobertura **falha**.

**Lema 3 (forma das interseções).** Os complexos interseção são exatamente
bulks de retângulos:

- `A ∩ B = bulk([0,m)×[6,m))`, um retângulo m × (m−6);
- `C ∩ D = bulk([6,n)×[6,m))`, um retângulo m × (m−6);
- `(A∪B) ∩ (C∪D) = bulk([6,m)×[0,n))`, um retângulo (m−6) × n.

*Prova.* Nos três casos, os vértices retirados pelos cantos dos blocos que
caem no retângulo de interseção são exatamente os 4 cantos desse retângulo.
Por exemplo, em A∩B os cantos (0,m−1) e (m−1,m−1) vêm de A, e (0,6) e (m−1,6)
vêm de B. Uma aresta do retângulo que evita esses 4 cantos está nos dois
blocos. No terceiro caso usa-se o argumento do Lema 2 nas colunas. ∎

*Verificado* com igualdade exata de conjuntos para n = 16, …, 80.

**Lema 4 (conexidade).** As três interseções são conexas para todo n par ≥ 16.

*Prova.* O lado curto é m − 6 = n − 12.

- Para n ≥ 18, o lado curto é ≥ 6 e o lado longo é ≥ 12. Vale o teorema Lean
  `bulkR_connected` (`formalization/lean/KnightTour/RectBulkConnectivity.lean`,
  sem `sorry`): `BulkR(n,m)` é conexo para n, m ≥ 6.
- Para n = 16 os retângulos são 10×4 e 4×16. A conexidade é uma verificação
  finita, feita em `verifica_mv.py`: são conexos. ∎

Em n = 14 o lado curto é 2, e 8×2 e 2×14 têm 4 componentes cada. Junto com a
falha da cobertura, isso explica o `404 < 425` de `logs/o4.txt`.

*Conferência direta do rank* (`verifica_mv.py`, independente de `t4.py`):

| n | rank de Z(A)+Z(B)+Z(C)+Z(D) | dim Z_bulk(n) |
|---|---|---|
| 14 | 404 | 425 |
| 16 | 581 | 581 |
| 18 | 761 | 761 |
| 20 | 965 | 965 |
| 22 | 1193 | 1193 |

---

## 4. Fechamento

Por (I) e (II), `D(n) ⊇ Z(A) + Z(B) + Z(C) + Z(D)`. Por (III), essa soma é
`Z_bulk(n)`. Como `D(n) ⊆ Z_bulk(n)`, temos `D(n) = Z_bulk(n)`, ou seja,
`tight(n)` pelo Lema 0. ∎

A prova **não usa** a conjectura de geração por hexágonos do README: o passo a
contorna. Os hexágonos só entram nos casos-base, via FLIP_GRAPH.

---

## 5. Casos-base e dependências

| ingrediente | natureza | onde |
|---|---|---|
| tight(6), tight(8), tight(10), tight(12), tight(14) | certificado computacional | `tightness_witnesses/FLIP_GRAPH_RESULTS.md` (flips de hexágonos realizados); de novo por `walk.cpp` (`logs/w.txt`, recompilado e rodado hoje: TIGHT para 6, 8, 10, 12 e 14) |
| Q(n) = 3 (cota inferior) | Lean | `formalization/lean/` |
| `bulkR_connected` (min ≥ 6) | Lean, sem sorry | `RectBulkConnectivity.lean` |
| (R1) e (R2) do Lema 5 | verificação finita | `verifica_L.py`, `certificado_L.json` |
| conexidade de 10×4 e 4×16 | verificação finita | `verifica_mv.py` |
| Lemas 0, 1, 2, 3, MV e 2-troca | prova escrita (acima) | este arquivo |

**O que falta para virar teorema publicado:** revisão independente do texto e,
idealmente, formalização em Lean. Os Lemas 2 e 3 são aritmética de intervalos;
o MV pode usar `bulkR_connected`; R1 e R2 podem ser checados com
`native_decide`.

**Prior art.** A colagem por 2-troca de blocos é clássica (Cull–De Curtins
1978, Schwenk 1991, Parberry). O Mayer–Vietoris para grafos também é padrão.
`docs/prior-art.md` registra a tightness apenas para n fixos. O que pode ser
novo é a combinação que dá a tightness para todo n par, mas isso exige checar
a literatura de Hamilton space antes de qualquer reivindicação.

---

## 6. Problemas encontrados nos logs do usuário

1. **`logs/o3.txt`, "rank diferencas 17 / dim Z_bulk(6) = 41":** não é
   evidência contra a tightness em 6×6, que vale (rank 42 de 45). O gerador
   `lib_passo.tour` tem início fixo `min(V)` e ordenação quase determinística,
   então é muito enviesado: 400 amostras só alcançam rank 17. Para medir rank,
   não use esse gerador. O `t3.py` só testa a colagem, e esse teste está
   correto.
2. **`logs/w.txt`, linha 5×10 "rank 0 fechados 0 deficit<=69":** o `walk.cpp`
   não fechou nenhum passeio em 12 s. Mas 5×10 tem passeios, e o `dp.cpp`
   (`logs/d1.txt`) dá rank 60, deficit 9. É uma falha do backbite nessa
   semente, não um fato sobre 5×10. A cota "≤ 69" é válida mas vazia.
3. **`logs/d1.txt`:** três "despejou núcleo" sem registro de qual tamanho os
   causou. As linhas que restam (5×10: deficit 9) batem com `ob10.txt`.
4. **`logs/o4.txt`, n = 14:** a falha não vem só da interseção desconexa.
   Com m = 8 a cobertura também falha. O limiar n ≥ 16 está correto.
5. **`ret.py` / `logs/ret.txt`** (versão retangular com uma faixa de largura
   s ∈ {3,5,6,7,8}): verificado só até lado 24, e as "faixas com porta" foram
   achadas com timeout de 1 s, sem construção uniforme. Os 16 casos-base
   listados estão todos TIGHT em `w.txt`. Transformar isso numa prova para
   retângulos exigiria um análogo do Lema 5 para as faixas. Não foi feito aqui.
6. `t1.py` mede a interseção com `verts(A) & verts(B)`, ou seja, vértices
   incidentes a alguma aresta. Isso coincide com "retângulo menos cantos"
   porque o bulk não tem vértices isolados nesses tamanhos. Está correto, só
   não está explícito.

## Veredito

**Positivo, com ressalva de revisão.** O passo `tight(n−6) ⇒ tight(n)` para n
par ≥ 16 está provado (§§2–4). As únicas partes computacionais são finitas e
fixas: R1/R2, os retângulos 10×4 e 4×16 e os casos-base 6, …, 14, já
certificados. Com elas, a tightness `rank Ham(n) = β₁(n) − 3` vale para todo n
par ≥ 6. Falta revisão independente e formalização.
