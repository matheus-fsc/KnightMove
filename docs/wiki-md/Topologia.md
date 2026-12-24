# Topologia: como Q muda com a superfície

Se o deficit `Q = 3` vem dos cantos do tabuleiro (ver [[Invariante-Q]]), então
mudar a topologia deve mudar `Q`. Muda, e é isso que dá conteúdo geométrico ao
invariante.

## A hierarquia

| superfície | identificações | `Q` |
|---|---|---|
| **plano** `n×n` | nenhuma | **3** |
| **cilindro** | X modular, Y rígido | **0** |
| **toro** | ambas modulares | **0** |
| **Klein** | uma com inversão | **1** se `n+m` par, **0** se ímpar |

Interpretação: `Q` mede a obstrução introduzida pela **borda**. Numa
superfície sem borda, ela desaparece.

## Por que o toro tem deficit zero

A explicação não é a topologia: é a **simetria**.

O grafo do cavalo toroidal é um **grafo de Cayley** sobre `Z_n × Z_n`. Para
grafos de Cayley, deficit nulo é corolário de um teorema de **Alspach, Locke e
Witte (1990)**.

O que elimina o deficit é a **transitividade por vértices**: toda aresta é
equivalente a toda outra, então nenhuma pode ser forçada por um argumento
local. No plano, a fronteira quebra a transitividade e cria exatamente os
quatro vértices de grau 2 que geram `Q = 3`.

> Plano versus toro é, em essência, **com fronteira** versus **sem fronteira**.

Isso reposiciona a hierarquia abaixo: ela não é uma lista de medições soltas,
é uma consequência de quanto de transitividade cada superfície preserva.

## Cilindro

`beta_1 = 1`. Grafo 6×6: `V=36`, `E=108`, sem vértices de grau 2. A ancoragem
usa `C_m` em `x = 0`.

`Q_cilindro = 0`: a paridade do winding number se distribui 50/50. Remedido
em 24/12/2026 com a cadeia de flips (uniforme se o grafo de flips for conexo,
o que não está provado): 0,4995 a 0,5005 no 6×6, 8×8 e 10×10, erro ~0,0008
(`experiments/07_topologia/classes_flips.py`). A versão anterior citava "18k
tours únicos" de backtracking, que não é amostra uniforme.

## Toro

`beta_1 = 2`. Grau uniforme 8 em todo vértice: não há canto, não há borda.

`Q_toro = 0` confirmado: as 4 classes `(paridade_y, paridade_x)` aparecem com
~25% cada. Remedido em 24/12/2026 com a cadeia de flips: 0,2488 a 0,2506 por
classe no 6×6, 8×8 e 10×10, erro ~0,0007. A versão anterior citava "20k tours"
de backtracking, que não é amostra uniforme. O rank é **cheio** (`rank = beta_1`) em `n ∈
{4, 6, 8, 10}`.

Isso refutou uma conjectura levantada durante o projeto, de que `rank = número
de órbitas`. Nota metodológica: uma medição anterior deu `rank ≈ 21` por usar
uma única semente; a medição correta exige muitas sementes.

## Garrafa de Klein

O resultado mais interessante da seção. Varrendo 11 combinações de paridade
(76k tours):

- a paridade off-diagonal `(0,1)` e `(1,0)` é **sempre proibida**;
- logo `H_1 = Z`, não `Z²`;
- `n+m` par implica `Q = 1`; `n+m` ímpar implica `Q = 0`.

Nota de 24/12/2026: a regra da garrafa de Klein é um argumento de cor (as
arestas que cruzam a costura trocam a cor de `x + y` conforme a paridade de
`n + m`; ver a docstring de `klein_winding.py`), não uma propriedade de
`H_1`. O mesmo argumento decide o toro cisalhado.

## Toro cisalhado

Toro com parâmetro de cisalhamento `s`. Serve como família interpolante e para
testar se os resultados dependem da geometria específica ou só da topologia.

**Correção de 24/12/2026.** A regra antiga "`Q > 0` sse `s = n/2`" estava
errada e vinha de um bug no cálculo do winding (`sheared_shared/sheared_winding.py`
devolvia sempre `(0,0)`). Com `n`, `m` pares manda a paridade de `s`: `s` ímpar
força `w_x` par (argumento de cor, o mesmo da garrafa de Klein), `s` par não
restringe. Medido no 8×8 com a cadeia de flips: `s = 1, 3, 5` dão 2 classes,
`s = 0, 2, 4` dão 4 classes com ~25% cada. Ver
`experiments/07_topologia/SHEARED_TORUS_README.md`.

## Família híbrida toro→plano

Interpolando entre toro e plano em 10 pontos, `rank = beta_1 - Q` vale em
todos. Além disso, a geometria da identificação **não importa**, só o número
`k` de cantos com grau 2. Configurações geometricamente distintas com o mesmo
`k` dão o mesmo resultado.

**Código:** `experiments/07_topologia/`, `core/knight_tours_{torus,cylinder,klein,sheared}.py`
