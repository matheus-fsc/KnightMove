# 14b — Por que alguns pares de flips não comutam (6×6, exato)

Complemento do `README.md` desta pasta (que não foi alterado). Lá, a medição 2
mostrou que, entre os 321.728 pares de flips válidos de um mesmo tour com
vértices disjuntos, 82,7 % "comutam" (T ⊕ h₁ ⊕ h₂ é tour) e 17,3 % não.

**Primeiro, o que "não comutar" quer dizer.** Como conjuntos de arestas,
T ⊕ h₁ ⊕ h₂ = T ⊕ h₂ ⊕ h₁ sempre: no espaço de ciclos sobre GF(2), tudo
comuta. A falha é outra: h₁ e h₂ são flips válidos de T, mas a soma dos dois
não é um ciclo só. Como os vértices são disjuntos, h₂ continua alternante em
T ⊕ h₁. A pergunta real é se **h₂ continua válido depois de h₁**. A
resposta depende só da **ordem em que o tour percorre** as arestas, e não da
posição delas no tabuleiro.

## Arquivos

| arquivo | o quê | tempo |
|---|---|---|
| `m5_comutacao.py` | todos os pares, todos os 9862 tours: padrão combinatório completo, padrões grossos e famílias de não-comutação | 41 s |
| `m5_criterio.py` | estrutura do conjunto válido de cada ciclo e critério por orientação; confere em todos os pares ordenados | 5 s |
| `dados/m5_comutacao.json`, `dados/m5_criterio.json` | resultados | |

Nada foi amostrado. Todos os números abaixo são contagens exatas.

## 1. O padrão combinatório determina tudo (29 padrões, 0 mistos)

**Padrão.** As 4 a 6 arestas removidas pelos dois flips cortam o tour. Em
ordem cíclica, cada corte recebe o rótulo do flip a que pertence (1 ou 2).
Cada extremidade de corte é descrita como (corte, lado antes/depois). As
arestas que cada flip adiciona são pares dessas extremidades. A forma
canônica é tomada módulo rotação, reflexão (ler o tour ao contrário) e troca
dos rótulos 1 ↔ 2.

| nível do padrão | classes | classes mistas (com comuta e não-comuta) |
|---|---|---|
| **completo** (intercalação + religação de cada flip, na posição relativa) | **29** | **0** |
| palavra de intercalação apenas | 7 | 3 |
| palavra + tipo de religação de cada flip visto isolado | 15 | 3 |

Por palavra de intercalação (1 = cortes de um flip, 2 = cortes do outro):

| palavra | o que é | comuta | não comuta |
|---|---|---|---|
| `1122` | 2 losangos, sem cruzar | 25.088 | 0 |
| `11122` | hexágono + losango, sem cruzar | 96.096 | 0 |
| `111222` | 2 hexágonos, sem cruzar | 68.384 | 0 |
| `1212` | 2 losangos cruzados | **0** | 5.512 |
| `11212` | hexágono + losango cruzados | 18.272 | 25.944 |
| `112122` | 2 hexágonos cruzados (2+1) | 56.576 | 19.712 |
| `121212` | 2 hexágonos totalmente intercalados (1+1+1) | 1.632 | 4.512 |
| **total** | | **266.048** (82,69 %) | 55.680 |

A tabela completa com os 29 padrões está em `dados/m5_comutacao.json`
(`tabela_completa`). Que o padrão completo determine o resultado é
**esperado por construção**: dados a ordem dos cortes e a religação, o número
de ciclos de T ⊕ h₁ ⊕ h₂ fica determinado. O que a conta mostra é que só 29
padrões ocorrem e que o código está coerente. A palavra de intercalação
sozinha **não** basta. O tipo de religação de cada flip, visto isolado, também
não. O que falta é a religação de um flip **relativa** aos cortes do outro.

## 2. O critério em palavras

**(a) Sem cruzar, sempre comuta.** Isso vale para 189.568 pares (58,9 %).
"Sem cruzar" quer dizer que todos os cortes de h₂ caem num mesmo arco de h₁.
Prova: h₁ só desloca e/ou inverte arcos inteiros. Se h₂ está dentro de um só
arco, h₂ se move rigidamente, e a validade de h₂ não muda (inverter o tour
inteiro também não altera a validade).

**(b) Cruzando, a orientação decide.** Para um flip h com arestas removidas
e₀ … e_{m−1}, seja vⱼ = 1 se o tour percorre eⱼ "no sentido" fixado (o
vértice de menor índice primeiro). Para hexágonos, conta também a ordem
cíclica dos três cortes. A validade de h depende **só** desse vetor
(ordem, v), porque os arcos entre os cortes são rígidos. Enumerando os 668
ciclos nos dois sentidos de flip (`m5_criterio.py`, 1336 casos), a estrutura é
sempre a mesma:

- **losango**: válido ⟺ v ∈ {c, c̄}. Só a orientação **relativa** das duas
  arestas importa. (É o 2-opt: o flip válido inverte um dos dois arcos.)
- **hexágono**: válido ⟺ v está a **distância de Hamming ≤ 1 de um centro c**
  (4 dos 8 vetores), quando a ordem cíclica é a "+". Com a ordem invertida,
  vale o mesmo em volta do antípoda c̄. O hexágono no **centro** é a troca pura
  de dois arcos, sem inversão. Os 3 vizinhos do centro são as trocas com um
  arco invertido, e o desvio está na aresta oposta ao arco invertido. São os 4
  religamentos "puros" de 3 arestas da literatura de 3-opt, nada novo.

h₁ age sobre h₂ assim: troca a orientação das arestas de h₂ que caem em arcos
que h₁ inverte e, se os três cortes de h₂ caem em três arcos diferentes,
inverte a ordem cíclica deles. Daí:

> **h₁ e h₂ comutam ⟺ depois de h₁, o vetor de orientação de h₂ continua no
> conjunto válido de h₂.** Em termos concretos:
> - **h₂ losango**: comuta ⟺ h₁ inverte os dois arcos que contêm as arestas
>   de h₂, ou nenhum deles. Dois losangos cruzados **nunca** comutam, porque
>   um 2-opt inverte exatamente um dos seus dois arcos (0 de 5.512).
> - **h₂ hexágono**: comuta ⟺ h₂ continua a ≤ 1 troca do seu centro. Se h₂
>   era troca pura (está no centro), ele tolera que h₁ vire **uma** de suas
>   arestas. Se h₂ tinha um arco invertido (está a 1 do centro), ele só tolera
>   que h₁ vire justamente a aresta "desviada", porque isso o leva ao centro, ou
>   essa aresta junto com uma outra, porque isso o leva a outro vizinho.

Conferência exata (`m5_criterio.py`, todos os 643.456 pares **ordenados**):
**643.456 acertos, 0 erros.** O critério é simétrico, como deve ser, porque
"comutar" é simétrico. Ele foi aplicado nas duas direções e as duas sempre
concordam.

Tabela por d = número de arestas de h₂ cuja orientação h₁ troca (com a ordem
normalizada; num losango, conta só a troca relativa):

| h₂ | d | comuta | não comuta |
|---|---|---|---|
| losango | 0 | 164.544 | 0 |
| losango | 1 | 0 | 36.968 |
| hexágono | 0 | 315.584 | 0 |
| hexágono | 1 | 48.704 | 65.368 |
| hexágono | 2 | 3.264 | 5.576 |
| hexágono | 3 | 0 | 3.448 |

d = 0 sempre comuta e d máximo nunca comuta. Nos casos intermediários do
hexágono, decide a posição de h₂ em relação ao seu centro (critério acima,
sem casos mistos).

**Negativo registrado.** A primeira hipótese testada foi "comuta ⟺ d é par",
inspirada no losango. Ela **falha**: 27.204 erros e 51.264 pares em que a
regra dá respostas diferentes conforme a direção. O motivo é que o conjunto
válido de um hexágono é uma bola de raio 1, e não uma classe de paridade.
O código da tentativa ficou em `m5_comutacao.py` (`regra_paridade` no JSON).

## 3. Famílias que não comutam

Grafo de não-comutação de cada tour: os vértices são os flips válidos, e há
aresta entre dois flips quando eles têm vértices disjuntos e não comutam.

| medida | valor |
|---|---|
| clique máxima (flips **dois a dois** não comutantes) | 1: 992 tours (nenhum par) · **2: 7632** · 3: 1196 · 4: 42 |
| tamanho das componentes conexas | de 2 a **19**; a maioria tem 2–5 (4088, 1984, 946, 1104 componentes de tamanho 2, 3, 4, 5) |

Existem grupos de até 4 flips mutuamente não comutantes. Todo par desses
grupos obedece ao critério da seção 2, porque o critério é exato par a par.
Não há uma "família" com regra própria. A não-comutação é **uma relação de
cruzamento na ordem do tour, mais orientação**. Componentes grandes (até 19
flips) aparecem porque essa relação se encadeia: A cruza B, B cruza C, e
assim por diante. Elas não são classes fechadas.

## Veredito

- **Como operação em GF(2), os flips sempre comutam.** A não-comutação vem
  inteira da restrição "um ciclo só", e ela é decidida pela **ordem cíclica
  do tour**, não pela geometria do tabuleiro.
- **Pares que não se cruzam no tour (58,9 %) sempre comutam.** Entre os que se
  cruzam (41,1 %), 57,9 % comutam. Decide se h₁ tira h₂ do seu conjunto válido:
  um par {c, c̄} para losangos e uma bola de Hamming de raio 1 para hexágonos.
  O critério explica **100 %** dos 321.728 pares (643.456 ordenados), sem
  casos mistos.
- **Consequência prática** (usada em
  `KnightMove-cadeia/experiments/10_cadeia_flips/VALIDOS.md`): depois de um
  flip, a validade de flips **distantes no tabuleiro** pode mudar, porque
  basta que eles cruzem o flip na ordem do tour. Manter a lista de flips
  válidos exige reavaliar todos os ciclos alternantes a cada passo.
- **Novidade: nenhuma.** O 2-opt como reversão de segmento e os 4
  religamentos puros do 3-opt são material padrão de heurísticas de TSP.
  A formulação "bola de raio 1" é só uma reescrita disso. Não procurei se essa
  forma exata já aparece na literatura, e `docs/prior-art.md` não trata do
  assunto.
