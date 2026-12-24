# 20 — Cota inferior para descrições por varredura (OBDD/ZDD/matriz de transferência)

**Pergunta.** Existe uma descrição do conjunto dos tours por varredura (DAG em camadas, OBDD, ZDD
ou matriz de transferência que lê as arestas numa ordem fixa) de tamanho subexponencial na largura?
Este experimento busca o resultado negativo.

**Resposta: não.** Isso está provado para toda ordem. A constante é explícita, mas fraca na ordem
arbitrária e moderada na ordem por colunas. A prova completa, com lemas numerados e com o que é
argumento separado do que é verificação, está em `prova.md`.

## Teoremas

Valem para OBDD, QOBDD, ZDD, OBDD não determinístico e autômatos/matrizes de transferência em
camadas que leem as arestas na ordem π. Todos saem de um conjunto enganador (Lema 0).

1. **Teorema 1 (ordem por colunas, h×L).** As hipóteses são h ≥ 5, L par com L = 10 ou L ≥ 16, e
   uma ordem em que as arestas de maior coluna ≤ 5 vêm antes das demais. A ordem do `tmE` e dos
   exps. 15–18 é desse tipo. Sob elas, a camada desse corte tem largura

   ≥ M(h) ≥ 12954^{⌊h/6⌋} ≥ 4,846^{h−5}.

   Valores: M(5) = 2098, M(6) = 12 954, M(10) ≈ 4,4·10⁶, M(12) ≈ 1,7·10⁸ e M(24) ≈ 2,8·10¹⁶.
   No n×n por colunas (n par, n = 10 ou n ≥ 16), a largura é ≥ 12954^{⌊n/6⌋}.
2. **Teorema 2 (ordem arbitrária, n×n, n par ≥ 32).** Para **toda** ordem π das arestas, todo
   π-OBDD ou π-ZDD dos tours tem pelo menos 2^{⌈(⌊n/8⌋−2)/10⌉} ≥ 2^{n/80 − 0,35} nós. A constante
   é c = 2^{1/80} ≈ 1,0087.

**Método.** O tour é montado de blocos de tamanho fixo, colados por pares de arestas paralelas
(portas). Dentro de um bloco que o corte atravessa, troca-se o ciclo do bloco por outro com as
mesmas portas. Ciclos com **vetores de grau-esquerda** distintos formam um conjunto enganador em
que os dois cruzamentos falham, já por grau ≠ 2 (Lema 3). A conexidade fica garantida para todas
as combinações ao mesmo tempo, porque cada troca é interna a um bloco (Lemas 1, 2 e 4).

Na ordem arbitrária, o corte é escolhido quando metade dos blocos internos já foi lida. Um
argumento de grade (Lema 7) e um segundo ladrilhamento deslocado de (4,4) (Lema 8) garantem
Ω(n) blocos "mistos". Em cada bloco misto, um 4-ciclo trocável bicromático dá 1 bit.

## Verificação por computador (resumo; detalhes em `prova.md` §3)

- **Catálogo** (`catalogo.json`, reconferido por `confere_catalogo.py` em Python puro):
  - ciclos com as 4 portas nas 45 formas a×b, com a ∈ {5,…,12,14} e b ∈ {6,…,14} par;
  - no 8×8, 138 dos 148 4-ciclos são trocáveis;
  - Γ_S é conexo e cobre 158 das 168 arestas;
  - as sobreposições com deslocamentos (±4, ±4) não são vazias (19 arestas).
- **Famílias do Teorema 1** (`familia_colunas.json`, testemunhas em `testemunhas/*.gz`):

  | bloco a×10 | ciclos com vetores distintos | origem |
  |---|---|---|
  | 5 | 2 098 | exato, por enumeração completa |
  | 6 | ≥ 12 954 | amostragem |
  | 7 | ≥ 35 502 | amostragem |
  | 8 | ≥ 59 239 | amostragem |
  | 9 | ≥ 64 931 | amostragem |

  Todos os membros foram conferidos como tours com vetores distintos. As montagens globais foram
  testadas em 15 tabuleiros, de 5×10 a 23×18. Em todas, nenhum par cruzado é tour: 3 000 pares por
  caso, pela checagem genérica de graus e conexidade.
- **Prova construtiva do Teorema 2 executada** (`ordem_arbitraria.json`). Foram testados
  n ∈ {32, 38, 48} com 5 ordens: aleatória, colunas, bloco a bloco (a ordem adversária para um
  ladrilhamento só), diagonal e espiral.

  | ordem | m (bits obtidos) |
  |---|---|
  | aleatória | 7–22 |
  | adversária, colunas | 1–3, com garantido ≥ 1 |

  Na ordem bloco a bloco, T0 dá 0 blocos mistos e T1 resolve, como previsto pelo Lema 8.
- **Consistência com o exp. 18** (`compara_exp18.json`, só leitura de `../18_dag_reduzido/saidas`).
  Sem portas, o número de vetores de grau-esquerda distintos fica abaixo da largura `red` em todos
  os 6 cortes testados:

  | tabuleiro e corte | vetores | red |
  |---|---|---|
  | 5×10, c = 5 | 2 100 | 13 675 |
  | 6×6, c = 3 | 766 | 1 741 |

  O `hc.c` reproduz 9862 (6×6), 44 202 (5×8) e 13 311 268 (5×10) tours.

**Comparação com o tamanho real (exp. 18).** No 6×10, a camada j = 6 tem red = 436 963, contra os
12 954 garantidos aqui, um fator de cerca de 34. Em regime, o 5×L tem red ≈ 21 000 contra 2 098. A
cota é verdadeira, mas frouxa: dá cerca de 4,8 por linha, contra cerca de 17–25 por linha medidos.

## Lacunas (onde trava)

1. **A constante da ordem arbitrária é ruim** (2^{1/80}). Ela usa 1 bit por bloco misto e uma
   contagem de grade grosseira. Melhorar pede famílias com muitos vetores por bloco para cortes de
   forma arbitrária dentro do bloco. Não foi feito.
2. **O método por graus tem teto.** Na ordem por colunas, só as colunas c−1 e c distinguem estados,
   logo a cota fica ≤ 3^{2h} = 9^h. A largura real cresce mais rápido. Para chegar perto dela é
   preciso enganar pela **conexidade** (pareamentos das pontas). O análogo é o posto da matriz de
   conectividade de emparelhamentos de Cygan–Kratsch–Nederlof. Como o grafo do cavalo não é
   planar, pareamentos cruzados são realizáveis. Não foi tentado.
3. **Os valores de 𝒞_a para a ≥ 6 são cotas de amostragem.** Os números exatos são maiores e
   desconhecidos. Isso não afeta a validade: as testemunhas estão gravadas e conferidas.
4. **Cobertura de L.** Faltam L ∈ {12, 14} no Teorema 1, que exigiriam dispositivos de largura 12
   ou 14, e L ímpar com h par. A versão retangular h×L do Teorema 2 é só esboçada (Observação em
   `prova.md`).
5. **Modelos fora do escopo.** Ficam de fora FBDD, d-DNNF e SDD estruturados (nesses a partição
   não é um prefixo e o Lema 6 não se aplica como está) e programas de ramificação gerais.

## Literatura (busca web limitada; nada lido na íntegra)

- **Nada encontrado** que já cubra os tours do cavalo, nem ciclos hamiltonianos em grades, com cota
  inferior de OBDD/ZDD para ordem arbitrária. Os teoremas gerais por largura não se aplicam aqui:
  - Bova–Slivovsky dão largura de OBDD 2^{Θ(pw)} para CNF/DNF monótonas de grau e aridade
    limitados;
  - Razgon (arXiv:1308.3829) e Amarilli–Capelli–Monet–Senellart (arXiv:1709.06188) tratam de CNFs
    por treewidth;
  - "ser ciclo hamiltoniano" não é uma CNF monótona dessas classes, e uma cota inferior depende da
    função, não só da largura do grafo.

  **Não há citação que feche a questão.**
- **A técnica é padrão.** Conjuntos enganadores e complexidade de comunicação são a ferramenta
  usual de cotas de OBDD: Wegener, *Branching Programs and Binary Decision Diagrams* (2000), não
  consultado diretamente aqui; Bova–Capelli–Mengel–Slivovsky, "Knowledge compilation meets
  communication complexity" (IJCAI 2016). Há também argumentos análogos por faces locais em
  grades, com ordem arbitrária:
  - Bryant–Velev, "Boolean satisfiability with transitivity constraints" (arXiv:cs/0008001):
    Ω(2^{n/4}) para restrições de transitividade na malha n×n;
  - Glinskih–Itsykson (ECCC TR19-020): Tseitin em grade, 2^{Ω(n)} para 1-NBP.
- **Contexto do grafo do cavalo.** Löbbing–Wegener (1996) contaram os tours do 8×8 com OBDDs, e
  Schröer–Wegener trabalharam com ZDDs. Para o método de fronteira, Takano (workshop em japonês,
  RIMS Kôkyûroku 1849) relaciona larguras a Catalan e Motzkin em grades. Só vimos fragmentos, e é
  ordem fixa.
- **O que sobra como contribuição**, depois de descontar o acima: a aplicação ao grafo do cavalo,
  o mecanismo "troca dentro de bloco + enganação por grau", que evita o problema de conexidade
  global, e as constantes explícitas verificadas. **Não reivindicamos novidade de método.**

## Arquivos

| arquivo | o que é |
|---|---|
| `prova.md` | prova completa (Lemas 0–8, Teoremas 1–2); separa argumento [A] de verificação [C] |
| `hc.c` | ciclos hamiltonianos de um bloco com arestas forçadas/proibidas: `find`, `enum` (exata) e `amostra` |
| `blocos.py` | portas, chamada ao `hc`, checagem independente de ciclo e montagem em pente (`junta_blocos`) |
| `catalogo.py` → `catalogo.json` | ciclos com portas para 45 formas e trocas do 8×8 (S, E', Γ_S, sobreposições) |
| `confere_catalogo.py` | reconferência do catálogo em Python puro |
| `familia_colunas.py` → `familia_colunas.json` | Teorema 1: monta e confere as famílias globais |
| `ordem_arbitraria.py` → `ordem_arbitraria.json` | Teorema 2: executa a prova para ordens concretas |
| `compara_exp18.py` → `compara_exp18.json` | consistência com as larguras `red` do exp. 18 |
| `testemunhas/*.txt.gz` | famílias 𝒞_a (linha = chave, seguida do ciclo como vértices r·10+c) |

Para reproduzir:

```bash
gcc -O2 -o $HC_BIN hc.c
```

O padrão de `$HC_BIN` está em `blocos.py`. Depois rode `catalogo.py`, `confere_catalogo.py`,
`familia_colunas.py`, `ordem_arbitraria.py` e `compara_exp18.py`, cada um com cerca de 1–2 min em
1 núcleo. As testemunhas de 𝒞_a foram geradas por `hc enum 5 ...` (a = 5) e
`hc amostra 5 60 200 ...` (a ≥ 6), com as portas como arestas forçadas. A amostragem não é
determinística entre máquinas; as testemunhas gravadas são a referência.

## Veredito

**Resultado negativo confirmado.** Nenhuma descrição por varredura dos tours do cavalo, isto é,
OBDD/ZDD/QOBDD/autômato em camadas com ordem fixa de arestas, determinístico ou não, tem tamanho
subexponencial na largura:

- em **qualquer** ordem, o n×n exige ≥ 2^{n/80 − O(1)} nós;
- na ordem por colunas, a camada tem largura ≥ 4,846^{h−5}.

Os dois resultados são provados, com o que é finito verificado por computador.

O DAG reduzido do exp. 18 não é um artefato da ordem escolhida: o crescimento exponencial em h é
intrínseco. As constantes provadas ficam bem abaixo das medidas (cerca de 4,8 contra cerca de 20
por linha). Fechar essa distância exigiria enganar pela conexidade, não só pelos graus. Isso fica
em aberto.
