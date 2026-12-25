# Estado do paper

O paper não fica neste repositório (ver `docs/README.md`). Este documento
registra o que ele reivindica, para que o código seja auditável contra as
afirmações que sustenta.

**Versão corrente:** `knight_tour_tightness`, v5, 15/08/2026.
Substitui a linha `knight_tour_complete` (v1-v3), que é anterior à auditoria
de citações e **não deve ser usada como referência**.

## Sistema de selos

O paper marca cada enunciado com um de três selos, e mantém uma regra
explícita entre eles:

| selo | significado |
|---|---|
| **provado** | tem demonstração válida para toda a família indicada, ou, quando é sobre tabuleiros específicos, estabelecida por construção explicitamente auditada |
| **verificado** | verificado por computação nos casos listados; afirma o que foi medido e nada além |
| **aberto** | conjectura |

> **Regra:** nenhum enunciado marcado apenas como *verificado* é usado como
> premissa de um enunciado *provado*.

Essa disciplina é o que torna o documento auditável, e vale a pena preservá-la
em qualquer reescrita.

## O que está provado

| resultado | escopo |
|---|---|
| `Q(n) = 3` | todo `n >= 6`, mais o caso retangular `Q(n,m) = 3` para `min(n,m) >= 6`. Formalizado em Lean 4 sem `sorry` (`Q_abstract_eq_three`) |
| conexidade do bulk | provada e formalizada sem `sorry`; é o único ingrediente geométrico de `Q(n)=3` |
| lema da redução | `Z_bulk(n) ⊆ Ham(n)` implica `dim Ham(n) = beta_1(n) - 3` |
| **tightness por certificados** | quadrados `n ∈ {6, 8, 10, 12, 14}` e retângulos `6×7`, `6×8`. Por construção, via certificados `C = H_A ⊕ H_B` auditados um a um, **sem amostragem** |

### A tabela de certificados

| `n` | hexágonos | certificados | sem cert. | rank | gera `Z_bulk`? |
|---|---|---|---|---|---|
| 8 | 2.264 | 1.966 | 298 (13,2%) | 101/101 | sim |
| 10 | 5.088 | 4.888 | 200 (3,9%) | 185/185 | sim |
| 12 | 9.000 | 8.848 | 152 (1,7%) | 293/293 | sim |

Rank cheio, com folga: os hexágonos sem certificado não são necessários. O
argumento é unilateral na direção segura: certificados a menos só impediriam
de *provar* a cota inferior, jamais produziriam deficit maior.

**Duas rotas independentes.** Para `n ∈ {8,10,12}` o resultado saiu duas vezes:
por certificação dirigida e por flips hexagonais. A segunda rota acrescenta `n
∈ {6,14}`. As duas erram de formas diferentes, o que torna a concordância
informativa.

**O caso `6×8` é o mais forte metodologicamente:** 48 casas, enumeração
inviável, e a tightness foi estabelecida **sem conhecer o conjunto de tours**,
bastou certificar hexágonos até o rank atingir `dim Z_bulk = 65`.

## O que está aberto

### Conjectura principal (geração por hexágonos)

> Para todo `n >= 8` par, os hexágonos certificados do bulk geram `Z_bulk(n)`.

**Atualização de 24/12/2026:** a conjectura segue da indução `n-6 -> n`
(`tightness_inducao/`, branch `experimento/dnc-blocos`): a colagem leva um
hexágono que é diferença de passeios do sub-tabuleiro num hexágono que é
diferença de passeios do tabuleiro maior, e as bases 8, 10, 12 e 14 fecham só
com hexágonos (conferido de novo na auditoria, também em `n = 6`). Prova
escrita, sem revisão externa. Ver `experiments/06_invariante_Q/tightness_retangulos/`.

Pelos lemas de dimensão e redução, isso implica **tightness para todo `n`
par**.

> **Correção de 25/12/2026.** Aqui a redução é usada no papel. Em Lean estão
> `Q(n) = 3` e a redução na forma abstrata; a ponte com o `Ham` combinatório
> (L4 de `Reduction.lean`) está **aberta**, e os casos-base da tightness são
> certificados fora do Lean. O caso base da tightness não está em Lean.

O ganho em relação à formulação anterior ("requer um argumento de deformação
local não coberto") é de precisão: agora é uma afirmação sobre um subespaço
**fixo e explicitamente descrito**, de dimensão `beta_1 - 4`, e não sobre o
rank de uma matriz com `~10^26` linhas (os passeios do 10×10; a versão
anterior dizia `~10^22`, valor do estimador de Knuth, errado).

Duas propriedades favorecem indução `n -> n+2`: o gadget que produz os
certificados tem tamanho **constante** (`|V(W)| = 8`, em caixa `5×5`), e no
interior o grafo do cavalo é invariante por translação. O passo indutivo tem
alvo numérico exato: `dim Z_1(n+2) - dim Z_1(n) = 12(n-1)`.

### O que governa o limiar (corrigido em 24/12/2026)

Os cantos dão a cota superior, e em altura 5 eles dão uma cota superior
**mais forte** que em lados `>= 6`. No `5×L` os cantos `(0,0)` e `(4,0)` têm
um vizinho comum, a casa `(2,1)`. As duas arestas forçadas a saturam, então
as outras 4 arestas de `(2,1)` não aparecem em passeio nenhum; o mesmo vale
em `(2,L-2)`. Toda diferença de passeios vive no espaço de ciclos do
tabuleiro sem os 4 cantos e sem essas 2 casas, e isso dá `deficit >= 9`. Com
lados `>= 6` os cantos não têm vizinho comum e só sai o 3.

A cota inferior também fecha: `deficit(5×L) = 9` para todo `L` par `>= 8`, e
`deficit(a×b) = 3` para todo `a, b >= 6` com `ab` par. Prova escrita (colagem
por 2-troca e Mayer-Vietoris, como na indução quadrada), com as partes finitas
refeitas por código independente na auditoria:
`experiments/06_invariante_Q/tightness_retangulos/`. Sem revisão externa e sem
Lean.

O que continua fora: o `5×6` (deficit 27, só 8 passeios e grafo de flips
desconexo) e o `3×L` (deficit 11). No `3×L` os 2 funcionais além dos 9 de grau
também são locais, mas vêm de eliminação de subciclo, não de grau (ver o
README da pasta acima).

> **Versão anterior (incorreta), mantida como registro.** "Os tabuleiros
> `5×6` e `5×8` têm exatamente a mesma estrutura de cantos, quatro vértices de
> grau 2, bulk conexo, `Q = 3`, e deficit **27** e **9**. O que separa os casos
> *tight* é a cota **inferior**, `Z_bulk ⊆ Ham`. Qual parâmetro a governa
> permanece em aberto. A obstrução do `5×8` **desaparece ao alongar o
> tabuleiro**, o que é incompatível com qualquer explicação por gadget local."
>
> Por que estava errado: o deficit é 9 em `5×8`, `5×10`, ..., `5×22` (medido;
> `5×8` por enumeração exata dos 44.202 passeios), e a causa é local. A
> leitura "some ao alongar" veio de comparar hexágonos do `5×8` e do `5×10` na
> mesma posição sem notar que a casa bloqueada da ponta direita muda de lugar:
> é `(2,6)` no `5×8` e `(2,8)` no `5×10`. `tightness_inducao/logs/ob8.txt`,
> `ob10.txt` e `ob12.txt` já listavam as 8 arestas nunca usadas.

## Posicionamento

A literatura de grafos Hamilton-generated opera no regime denso ou
pseudoaleatório, onde a resposta típica é deficit nulo. O grafo do cavalo é o
extremo oposto (esparso, grau mínimo 2) e ainda assim admite resposta exata.

Ver `docs/prior-art.md` para o detalhamento do que é e do que não é
contribuição.

## Notas de leitura do código

Afirmações do paper que dependem de scripts deste repositório:

| afirmação | código |
|---|---|
| `Q(n)=3`, verificação `n=8,12` | `experiments/06_invariante_Q/deficit_theorem/` |
| localidade de `Q` | `experiments/06_invariante_Q/Q_locality_theorem.py` |
| certificados de tightness | `experiments/06_invariante_Q/tightness_witnesses/` |
| família híbrida | `experiments/06_invariante_Q/tightness_intermediate.py` (exige `K >= 250k`) |
| deficit toroidal nulo | `experiments/06_invariante_Q/rank_ham_torus.py` (exige muitas sementes) |
| viés do amostrador | documentado como resultado, não como erro: é a razão de a tightness ter sido construída sem amostrar |

## Pendência: texto da pressão de vértice (Seção 4.1, linha `complete`)

`knight_tour_complete_v3.tex`, Seção 4.1, diz que a pressão de vértice
"prioriza vértices com mais restrições acumuladas". Até `563a368`, o código
fazia isso só no primeiro critério (grau ativo). No desempate, preferia a
**maior** folga, ou seja, o vértice **menos** restrito. A branch
`mrv-padrao` inverte o desempate (MRV/fail-first) e o texto passa a
descrever o código. Se essa linha do paper for reaproveitada:

- a frase da Seção 4.1 vale como está, desde que se cite a versão do código;
- a Tabela 9 e o remark "Heurística f∞: marginal" foram medidos com o
  desempate antigo. Com o MRV no mesmo motor (`TheoryHeuristicV2`), f∞ passa
  a uniforme (126 vs. 119 tours/s) em vez de perder (254 vs. 336);
- o remark da Tabela 12 ("~40% dos seeds" com timeout no 18²) não se
  reproduz: são 10% (IC 4–21%) com o código antigo e 2% com MRV.

Dados e protocolo: `experiments/08_heuristicas/mrv/`.
