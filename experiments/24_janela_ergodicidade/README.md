# 24: a conexidade do grafo de flips se divide em janelas?

Parte B do pedido "fatoração / janela". Grafo de flips: passeios fechados do cavalo, com T ~ T + Z para
Z um losango (ciclo de 4) ou hexágono (ciclo de 6) do grafo do cavalo, quando T + Z ainda é passeio. É
o mesmo conjunto de movimentos de `KnightMove-cadeia/experiments/10_cadeia_flips` e do exp. 14.
Pergunta: a ergodicidade (grafo de flips conexo) do n×n se reduz a uma afirmação local?

Critérios fixados antes de rodar (do pedido, não alterados):

- B1/B2 conexos com algum colar t pequeno em todos os casos, e B3 com 100%: escrever uma conjectura
  precisa e um esboço de como ela implicaria R(n), sem chamar de prova.
- Um caso que resista a t = 3 e ao B3: parar e relatar, com desenho.

## Arquivos

| arquivo | o quê |
|---|---|
| `cavalo.h` | grafo do cavalo R×C, ciclos de 4 e 6, passeios, flip com teste por caminhada O(V) e por posições O(k) |
| `janela.c` | B1: enumeração exata dos estados de uma janela com borda fixa e componentes |
| `colar.c` | B2: busca bidirecional (melhor primeiro) com flips na janela com colar t |
| `recozimento.c` | B3: banho térmico sem rejeição, só flips válidos, até conter o alvo |
| `gerador_dnc.c`, `motor.h` | cópia do gerador DnC do exp. 08 (commit HEAD) com uma só mudança: grava os tours (`TOURS_SAIDA`) |
| `warnsdorff.c` | backtracking com ordem de Warnsdorff, desempate e casa inicial aleatórios |
| `gera_colagem.py` | faixas h×n sorteadas pelo sorteador exato do exp. 15, coladas por 2-troca |
| `alvo_L.py` | alvo do teste de R(n): F = T_L − q + {ax, by}, conferido com um g(t) explícito |
| `roda_janelas.py`, `roda_b3.py`, `exporta_casos.py`, `reproduz.sh` | drivers; `reproduz.sh dir` refaz tudo |
| `dados/janelas.json` | B1 e B2, por (n, janela, posição) |
| `dados/casos_t1.json` | os 8 pares que não ligaram com t = 1 (exterior, estado 1, estado 2, diferença) |
| `dados/b3.json`, `dados/b3.log` | B3 |

Os passeios de entrada não foram versionados; são regeneráveis pelas sementes em `reproduz.sh`.

## B0. Lema de redução (prova escrita, conferida)

Notação de `06_invariante_Q/tightness_inducao/prova_passo.md`: n par, m = n − 6 ≥ 6, A = [0,m)²,
a = (0,m−1), b = (2,m−2), x = (1,m+1), y = (3,m), q = yx, T_L o passeio fixo do L (Lema 5, blocos do
`certificado_L.json`), g(t) = t + T_L + {ab, q, ax, by} (soma = diferença simétrica). Um **flip** é
T ↦ T + Z, com Z um ciclo de 4 ou 6 do grafo do cavalo, quando T + Z ainda é passeio (então Z alterna
entre arestas de T e de fora; a relação é simétrica, porque (T + Z) + Z = T).

**Afirmação 1.** Se t e t' são passeios de A e t' = t + Z com Z ciclo de 4 ou 6 do cavalo de A, então
g(t') = g(t) + Z, e isso é um flip válido do n×n.

*Prova.* a é canto de A, logo tem grau 2 em A e ab está em todo passeio de A; o Lema 1 vale para t e
para t', então g(t) e g(t') são passeios do n×n. Pela definição, g(t) + g(t') = t + t' = Z (os termos
T_L e {ab, q, ax, by} se cancelam). O grafo do cavalo de A é subgrafo induzido do n×n, então Z é ciclo
de 4 ou 6 do n×n. Logo g(t') = g(t) + Z é passeio, isto é, um flip válido. (O fato de ab não ser tocada
não é preciso como hipótese extra: ab ∈ t ∩ t' implica ab ∉ Z.) ∎

**Afirmação 2.** Seja R(n): "todo passeio do n×n se liga por flips a algum g(t), com T_L FIXO".
Então ergodicidade(m) e R(n) implicam ergodicidade(n).

*Prova.* Sejam T₁, T₂ passeios do n×n. Por R(n), T_i ~ g(t_i) para passeios t_i de A. Pela
ergodicidade de A (m×m), existe t₁ = s₀, s₁, …, s_k = t₂ com s_{j+1} = s_j + Z_j, Z_j ciclo de 4 ou 6
em A. Pela Afirmação 1, g(s_{j+1}) = g(s_j) + Z_j é flip válido do n×n. Como ~ é simétrica e
transitiva, T₁ ~ g(t₁) ~ g(t₂) ~ T₂. ∎

**Observações (não são furos, mas limitam o alcance).**

1. R(n) tem de ser enunciada com o MESMO T_L para todos os passeios; com T_L variável seria preciso
   ainda ligar os g's de T_L diferentes.
2. "T contém F := (T_L − {q}) ∪ {ax, by}" equivale a "T = g(t) para algum t". (⇐) é imediato.
   (⇒): se F ⊆ T, toda casa do L já tem grau 2 em F, então T − F é um caminho hamiltoniano de A de
   a até b; somando ab, vira um passeio t de A, e T = g(t). Isso torna R(n) testável: o alvo do B3 em
   12×12 e 14×14 é "conter F" (`alvo_L.py` confere com um g(t) explícito).
3. A indução anda de 6 em 6: n ≡ 0 (mod 6) parte do 6×6 (ergódico, exp. 14: 1 componente com
   losangos e hexágonos); n ≡ 2 e n ≡ 4 precisariam das bases 8×8 e 10×10, cuja ergodicidade NÃO é
   conhecida aqui (o B3 dá evidência, não prova). E R(n) é exigida para todo n da cadeia.
4. A redução não diz que R(n) é mais fácil que a ergodicidade; ela só a localiza: o que falta provar
   é que todo passeio pode ser "empurrado" até conter o L fixo.

## B1. Janela com borda fixa (enumeração exata)

Para um passeio T do n×n e uma janela W = k×l: as arestas de T que não têm as duas pontas em W ficam
fixas (exterior). Os estados são todos os conjuntos S de arestas internas a W tais que exterior + S é
passeio do n×n. Os movimentos são os ciclos de 4 e 6 com todos os vértices em W. A enumeração é por
backtracking com graus prescritos (2 menos o grau exterior). O exterior entra só pelo pareamento das
suas pontas em W, e fechar um ciclo só é permitido na última aresta. Cada caso confere que o S do
próprio T está entre os estados.

**Controles (passaram):** W = tabuleiro inteiro 6×6 dá 9862 estados, 668 ciclos (52 losangos + 616
hexágonos) e 1 componente; W = 5×6 inteiro dá 8 estados e 2 componentes de 4.

**Bordas.** 300 passeios por n: 150 do gerador DnC do exp. 08 (um por semente, o 10º tour distinto
de cada execução) e 150 do Warnsdorff com backtracking, todos distintos. Cada passeio dá uma borda para
cada (janela, posição). Posições: canto (0, 0), borda (0, ⌊(n−l)/2⌋) e centro. No total são 30 casos
× 300 = 9000 bordas, sem estouro do limite de 2·10^6 estados.

**B2.** Para cada borda desconexa e cada componente que não é a maior, toma-se o par (estado da
componente, estado mais próximo em Hamming na maior componente). Isso basta: se cada um desses pares
se liga em W_t, todas as componentes da borda se juntam. Busca bidirecional, melhor primeiro
(prioridade = Hamming até o ponto de partida do outro lado), limite de 2·10^5 estados por lado.
Achar é prova. Esvaziar a fila abaixo do limite enumera a componente inteira em W_t: DESCONEXO
(exato). Atingir o limite seria INCONCLUSIVO, o que não aconteceu.

Colunas: "fração" = bordas conexas entre as que têm > 1 estado; "pares desc." = pares não ordenados
de estados em componentes diferentes, separados por mesmo pareamento interno das pontas ou não;
"t = j" = pares do B2 ligados / não ligados.

| n | janela | posição | bordas com > 1 estado | conexas | fração | máx. comp. | máx. estados | pares desc. (mesmo par. / par. dif.) | pares B2 | t = 1 | t = 2 | t = 3 | tempo B1 (s) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 12 | 4×4 | canto | 208 | 163 | 0,784 | 4 | 12 | 86 / 88 | 54 | 51 / 3 | 54 / 0 | 54 / 0 | 0,2 |
| 12 | 4×4 | borda | 178 | 160 | 0,899 | 3 | 14 | 0 / 83 | 20 | 20 / 0 | 20 / 0 | 20 / 0 | 0,0 |
| 12 | 4×4 | centro | 153 | 126 | 0,824 | 8 | 14 | 0 / 97 | 35 | 35 / 0 | 35 / 0 | 35 / 0 | 0,0 |
| 12 | 4×5 | canto | 285 | 242 | 0,849 | 4 | 47 | 170 / 1027 | 53 | 53 / 0 | 53 / 0 | 53 / 0 | 0,0 |
| 12 | 4×5 | borda | 273 | 216 | 0,791 | 3 | 96 | 14 / 648 | 63 | 63 / 0 | 63 / 0 | 63 / 0 | 0,2 |
| 12 | 4×5 | centro | 246 | 189 | 0,768 | 5 | 81 | 2 / 648 | 71 | 71 / 0 | 71 / 0 | 71 / 0 | 0,1 |
| 12 | 5×5 | canto | 299 | 271 | 0,906 | 3 | 528 | 129 / 1163 | 32 | 32 / 0 | 32 / 0 | 32 / 0 | 0,1 |
| 12 | 5×5 | borda | 299 | 255 | 0,853 | 5 | 1909 | 20 / 2476 | 57 | 57 / 0 | 57 / 0 | 57 / 0 | 0,1 |
| 12 | 5×5 | centro | 295 | 249 | 0,844 | 6 | 1337 | 5 / 1960 | 57 | 57 / 0 | 57 / 0 | 57 / 0 | 0,1 |
| 12 | 5×6 | canto | 300 | 294 | 0,980 | 3 | 11849 | 8 / 1197 | 8 | 8 / 0 | 8 / 0 | 8 / 0 | 2,1 |
| 12 | 5×6 | borda | 300 | 290 | 0,967 | 2 | 19872 | 39 / 2051 | 10 | 10 / 0 | 10 / 0 | 10 / 0 | 7,6 |
| 12 | 5×6 | centro | 300 | 286 | 0,953 | 3 | 16309 | 16 / 2854 | 16 | 16 / 0 | 16 / 0 | 16 / 0 | 3,8 |
| 12 | 6×6 | canto | 300 | 300 | 1,000 | 1 | 610451 | 0 / 0 | 0 | - | - | - | 387,5 |
| 12 | 6×6 | borda | 300 | 297 | 0,990 | 2 | 1482921 | 0 / 532 | 3 | 3 / 0 | 3 / 0 | 3 / 0 | 987,7 |
| 12 | 6×6 | centro | 300 | 295 | 0,983 | 3 | 729910 | 1 / 16444 | 6 | 6 / 0 | 6 / 0 | 6 / 0 | 120,5 |
| 16 | 4×4 | canto | 213 | 176 | 0,826 | 3 | 12 | 34 / 114 | 39 | 35 / 4 | 39 / 0 | 39 / 0 | 0,0 |
| 16 | 4×4 | borda | 158 | 132 | 0,835 | 4 | 15 | 0 / 99 | 30 | 29 / 1 | 30 / 0 | 30 / 0 | 0,0 |
| 16 | 4×4 | centro | 139 | 122 | 0,878 | 3 | 10 | 0 / 33 | 18 | 18 / 0 | 18 / 0 | 18 / 0 | 0,0 |
| 16 | 4×5 | canto | 289 | 233 | 0,806 | 3 | 68 | 93 / 665 | 60 | 60 / 0 | 60 / 0 | 60 / 0 | 0,0 |
| 16 | 4×5 | borda | 262 | 214 | 0,817 | 3 | 83 | 2 / 452 | 56 | 56 / 0 | 56 / 0 | 56 / 0 | 0,0 |
| 16 | 4×5 | centro | 244 | 181 | 0,742 | 6 | 38 | 8 / 551 | 83 | 83 / 0 | 83 / 0 | 83 / 0 | 0,0 |
| 16 | 5×5 | canto | 300 | 267 | 0,890 | 3 | 458 | 107 / 1775 | 35 | 35 / 0 | 35 / 0 | 35 / 0 | 0,1 |
| 16 | 5×5 | borda | 285 | 238 | 0,835 | 7 | 1269 | 9 / 2371 | 63 | 63 / 0 | 63 / 0 | 63 / 0 | 0,1 |
| 16 | 5×5 | centro | 294 | 238 | 0,810 | 4 | 430 | 4 / 2003 | 69 | 69 / 0 | 69 / 0 | 69 / 0 | 0,1 |
| 16 | 5×6 | canto | 300 | 297 | 0,990 | 2 | 9497 | 16 / 3236 | 3 | 3 / 0 | 3 / 0 | 3 / 0 | 2,2 |
| 16 | 5×6 | borda | 297 | 280 | 0,943 | 3 | 28320 | 38 / 3017 | 18 | 18 / 0 | 18 / 0 | 18 / 0 | 1,5 |
| 16 | 5×6 | centro | 300 | 268 | 0,893 | 4 | 24888 | 18 / 2933 | 42 | 42 / 0 | 42 / 0 | 42 / 0 | 0,6 |
| 16 | 6×6 | canto | 300 | 299 | 0,997 | 2 | 864251 | 3 / 598 | 1 | 1 / 0 | 1 / 0 | 1 / 0 | 144,4 |
| 16 | 6×6 | borda | 300 | 293 | 0,977 | 2 | 758726 | 10 / 6840 | 7 | 7 / 0 | 7 / 0 | 7 / 0 | 72,5 |
| 16 | 6×6 | centro | 300 | 293 | 0,977 | 3 | 310880 | 1 / 3701 | 8 | 8 / 0 | 8 / 0 | 8 / 0 | 27,7 |

Leitura do B1/B2:

- **Janela com borda fixa NÃO é conexa em geral.** De 8017 bordas com mais de um estado, 853
  (10,6 %) têm 2 a 8 componentes. A fração conexa cresce com a janela: 0,74–0,90 em 4×4 e 4×5,
  0,81–0,91 em 5×5, 0,89–0,99 em 5×6 e 0,98–1,00 em 6×6.
- **Quase sempre é pareamento diferente.** Somando os 30 casos, os pares desconexos com o mesmo
  pareamento interno são 833 de 60 489 (1,4 %), concentrados nas janelas de canto. Ou seja, a desconexão quase sempre separa
  estados que ligam as pontas do exterior de modos diferentes.
- **O movimento que falta é curto.** Nos 1017 pares do B2, o Hamming mínimo entre as componentes é 8
  em 920, 10 em 86, 12 em 9, 14 em 1 e 16 em 1. A diferença típica é um ciclo de 8.
- **Colar t = 1 resolve 1009 dos 1017.** Os 8 restantes são DESCONEXOS exatos em W_1: todos em janelas
  4×4 de canto (7) ou de borda (1), onde o colar fica cortado pelo tabuleiro. Em todos, T + T' é um
  único ciclo de 8. Em 5 dos 8 é o "anel" do bloco 3×3 (as 8 casas em volta do centro, que no cavalo
  formam um ciclo de 8): linhas 0–2 × colunas 1–3 no canto, linhas 1–3 × colunas 7–9 na borda. Os
  outros 3 são ciclos de 8 diferentes, encostados no canto. Estão em `dados/casos_t1.json`.
- **Colar t = 2 resolve todos os 1017**, com no máximo 8 flips no caminho encontrado. t = 3 também.
  Nenhum caso ficou inconclusivo, então não há casos difíceis para t = 3 (`dificeis.txt` vazio).

## B3. Evidência direta para a ergodicidade e para R(n)

Origens, nenhuma por flips:

- **DnC**: gerador do exp. 08, um passeio por semente (o 10º tour distinto).
- **Warnsdorff**: backtracking com ordem de Warnsdorff, desempate e casa inicial aleatórios.
- **Colagem de faixas exatas**: o sorteador exato do exp. 15 **não cabe** no 8×8 nem no 10×10 inteiros
  (o exp. 15 estima e não roda o 8×8). Ele cabe em faixas de altura ≤ 6. Então o n×n é cortado em
  faixas (10 = 5 + 5, 12 = 6 + 6, 14 = 3 + 5 + 6), cada faixa é sorteada uniformemente, e as faixas são
  coladas por 2-troca, com a quadra de troca escolhida ao acaso entre todas. O resultado não é uniforme
  no n×n. No 8×8 não há faixas com passeio (3×8 e 4×8 não têm), então ficam só duas origens.

Alvos: em 8×8 e 10×10, um T0 fixo (o 1º Warnsdorff da semente 999 999, fora das amostras). Em 12×12 e
14×14, "conter F = T_L − q + {ax, by}", que equivale a ter a forma g(t) (ver B0, observação 2). Isso
testa R(12) e R(14). Dinâmica: banho térmico sem rejeição. A cada passo enumeram-se todos os flips
válidos e escolhe-se um com peso λ^{Δ|T ∩ alvo|}. Agenda: λ = 6 por 2·10^4 passos, depois 3, 10 e 2.
Cada passo é um flip válido. No fim, o programa reconfere que o alvo está contido e que o passeio é
hamiltoniano. O teste de flip O(k) por posições foi conferido contra a caminhada O(V) em 6000 passos
(`CONFERE=3000`), com trajetórias idênticas.

| tabuleiro | alvo | origem | passeios | chegaram | flips até chegar (mediana / máx.) | tempo (s) |
|---|---|---|---|---|---|---|
| 8×8 | T0 | DnC | 1000 | **1000** | 24 / 130 | 0,5 |
| 8×8 | T0 | Warnsdorff | 1000 | **1000** | 20 / 135 | 0,4 |
| 10×10 | T0 | DnC | 667 | **667** | 47 / 171 | 1,3 |
| 10×10 | T0 | Warnsdorff | 667 | **667** | 42 / 128 | 1,2 |
| 10×10 | T0 | colagem exata 5 + 5 | 666 | **666** | 42 / 127 | 1,2 |
| 12×12 | forma g(t) | DnC | 167 | **167** | 323 / 1559 | 3,9 |
| 12×12 | forma g(t) | Warnsdorff | 167 | **167** | 290 / 1461 | 3,7 |
| 12×12 | forma g(t) | colagem exata 6 + 6 | 166 | **166** | 288 / 1358 | 3,4 |
| 14×14 | forma g(t) | DnC | 167 | **167** | 750 / 4010 | 14,6 |
| 14×14 | forma g(t) | Warnsdorff | 167 | **167** | 751 / 3217 | 14,7 |
| 14×14 | forma g(t) | colagem exata 3 + 5 + 6 | 166 | **166** | 668 / 2944 | 18,8 |

- Todos chegaram na primeira tentativa (λ = 6), então não houve o que insistir. Um segundo alvo
  (outro Warnsdorff) também chega em T0, em 9 flips no 8×8 e 48 no 10×10.
- "Flips até chegar" é o comprimento do passeio aleatório, não a distância no grafo de flips. É uma cota
  superior da distância.
- **Controle negativo (passou):** 5×6, alvo = um dos 8 passeios. Os 4 da mesma componente chegam e os
  4 da outra falham nas 4 tentativas (8,2·10^5 passos).


## Conjectura (pelo critério: B1/B2 resolvidos com t = 2 e B3 com 100 %)

**Conjectura J(6, 2).** Para todo n par ≥ 6, todo passeio T do n×n e toda janela W = k×l com k, l ≤ 6:
dois passeios que coincidem com T fora de W se ligam por flips (ciclos de 4 e 6) com todos os vértices
em W⁺², a janela W aumentada de 2 casas em cada direção e cortada no tabuleiro.

Em outras palavras: trocar o conteúdo de uma janela ≤ 6×6 é uma composição de flips locais.

**Esboço de como J levaria a R(n), com o ponto que falta.** Chame de *substituição de janela* trocar
T por T' quando T + T' tem todas as arestas dentro de uma janela ≤ 6×6. Sob J, cada substituição de
janela é uma sequência de flips. Então R(n) seguiria de:

> R_W(n): todo passeio do n×n se liga a algum g(t) (T_L fixo) por substituições de janela ≤ 6×6.

Essa forma é natural para o L: o T_L do Lema 5 é feito de blocos 6×6 (e r×6, r ∈ {6, 8, 10}). O plano
seria percorrer os blocos do L e, em cada um, trocar o conteúdo pelo bloco de T_L. **O furo:** J só liga
estados com o MESMO exterior, e o bloco-alvo em geral não é um estado compatível com o exterior atual
(o pareamento das pontas pode não bater). Portanto R_W(n) não sai de J. Seria preciso um lema extra, que
não testamos: com uma janela um pouco maior, dá para levar o pareamento das pontas no bordo do bloco ao
pareamento do T_L. Por isso J ⇒ R(n) **não** está estabelecido. O que J faz é trocar "flips" por
"substituições de janela", um movimento bem mais forte, na pergunta de conexidade.

## Veredito

**Positivo como evidência, sem prova nova além do B0.**

- **Provado.**
  - Afirmações 1 e 2 do B0 (redução: ergodicidade(n − 6) e R(n) ⇒ ergodicidade(n)), com as ressalvas 1
    a 4.
  - "T contém F" ⇔ "T = g(t)".
  - Os 9862 / 1 e 8 / 2 dos controles.
  - Por enumeração exata: 853 das 8017 bordas com mais de um estado têm janela desconexa. Em 8 pares, a
    janela 4×4 de canto ou borda com colar 1 continua desconexa (enumeração exata da componente).
  - Cada um dos 1017 pares do B2 se liga com colar 2 (certificado = caminho encontrado).
  - Cada um dos 6000 passeios do B3 está na componente do alvo: no 8×8 e no 10×10, na componente de T0;
    no 12×12 e no 14×14, R vale para esses passeios. A ressalva é que esses certificados vêm de execuções
    em C, reproduzíveis pelas sementes; os caminhos não foram gravados.
- **Medido.** Frações de conexidade por janela e posição (tabela do B1). O Hamming típico do movimento
  que falta é 8. O t mínimo é 2 em todos os casos vistos. O B3 deu 100 % em 2000 + 2000 + 500 + 500
  passeios de três origens.
- **Conjectura.** J(6, 2) acima. Ergodicidade do 8×8 e do 10×10 (bases da indução de 6 em 6 para
  n ≡ 2, 4 mód 6). R(n) para todo n. A ponte J ⇒ R(n) depende de um lema de pareamento que não foi
  formulado com precisão nem testado.

Nada resistiu a t = 3, então o ramo "PARE e relate um candidato a contraexemplo" não foi acionado.

**Ressalvas de amostragem.** As bordas e os passeios do B3 vêm de geradores enviesados (DnC,
Warnsdorff, colagem de faixas). Nenhum é uniforme no n×n, porque o sorteador exato não cabe nesses
tamanhos. Passeios "difíceis" raros podem ter ficado de fora. O repositório já registrou falsos positivos
por amostragem pequena (CLAUDE.md).

**Prior art.** Flips por ciclos de faces sobre passeios são a Z-transformation de Sheffield (2000)
(`docs/prior-art.md`). Ergodicidade de movimentos locais sobre ciclos hamiltonianos é um tema conhecido
(reconfiguração de ciclos hamiltonianos em grafos de grade, por exemplo). A redução por colagem usa a
2-troca clássica (Cull–De Curtins, Schwenk, Parberry). Não fizemos busca bibliográfica específica sobre
"ergodicidade de flips no grafo do cavalo", então **não reivindicamos novidade**.

**Tempos e memória** (máquina carregada por outros processos, até 2 núcleos nossos):

- B1: 1759 s somando os 30 casos. Os casos 6×6 dominam: 988 s no pior, a borda 6×6 do 12×12, com até
  1,48·10^6 estados por borda.
- B2: 3 s ao todo.
- B3: cerca de 75 s ao todo.
- Geração das faixas exatas: cerca de 5 min.
- Memória: menos de 200 MB em tudo.
