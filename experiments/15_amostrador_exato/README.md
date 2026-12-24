# 15 — Sorteador exatamente uniforme de tours fechados do cavalo (R×L)

Pergunta: dá para sortear tours fechados do cavalo **exatamente** uniformes (i.i.d., sem cadeia de
Markov e sem viés) em faixas R×L, a partir do contador por matriz de transferência que já temos
(`tmE.c`, em `KnightMove-nota-colagem/experiments/11_cota_colagem/`)? Até que tamanho?

**Prior art.** O método é o recursivo de Nijenhuis–Wilf (1978): contar de trás para frente e sortear
para frente. Sortear de BDD/ZDD é a mesma ideia (Knuth, TAOCP 4A, §7.1.4; Graphillion), e Löbbing e
Wegener (1996) contaram os tours do 8×8 com OBDDs. `docs/prior-art.md` não trata de amostragem. Não
procuramos na literatura um sorteador uniforme específico para tours do cavalo, por isso **não
reivindicamos novidade**: o que fizemos aqui foi aplicar o método conhecido ao nosso contador e
validar o resultado.

## Arquivos

| arquivo | o que é |
|---|---|
| `amostrador.c` | sorteador (C). A lógica de estado e transição é copiada do `tmE.c` (sem arestas forçadas) |
| `valida_6x6.py` | χ² por tour, TV e marginais contra os 9862 tours de `core/knight_tours.py` |
| `valida_marginais.py` | R×L genérico: marginais amostrais contra as exatas e simetria das marginais |
| `demo_cruzamentos.py` | estatísticas do tour típico (cruzamentos, maior trecho reto) com barras de erro |
| `validacao_6x6.json`, `validacao_6x6_modo_double.json`, `sementes_6x6.json` | validação no 6×6 |
| `validacao_6x8.json` | validação no 6×8 |
| `viabilidade.json` | estados, tempo e memória medidos |
| `demo_6x6.json`, `demo_6x10.json`, `demo_6x20.json`, `demo_6x40.json` (5000), `demo_6x40_semente4040.json` (20 000) | demonstração |
| `validacao_6x40_marginais*.json` | marginais no 6×40 (as duas sementes) |

```sh
gcc -O3 -march=native -o amostrador amostrador.c -lm      # o binário não fica na pasta
./amostrador 6 6 1000000 20261224 am66.txt marg66.txt arestas66.txt
python valida_6x6.py am66.txt marg66.txt arestas66.txt validacao_6x6.json
./amostrador 6 8 1000000 20261225 am68.txt marg68.txt arestas68.txt
python valida_marginais.py 6 8 am68.txt marg68.txt arestas68.txt validacao_6x8.json
./amostrador 6 40 5000 40 am.txt marg.txt arestas.txt
python demo_cruzamentos.py 6 40 am.txt arestas.txt marg.txt demo_6x40.json
```

Saída do amostrador: uma linha por tour, com os bits de decisão em hexadecimal (o bit i diz se a
aresta i entra). `arestas.txt` traz a tabela bit → aresta (r1 c1 r2 c2). Antes de gravar, cada tour
sorteado é conferido em C: só movimentos de cavalo dentro do tabuleiro, todas as casas com grau 2 e
um único ciclo passando pelas R·L casas. Variáveis de ambiente: `FORCA_DOUBLE=1` usa o modo double
mesmo quando N < 2^63, `VERBOSO=1` imprime estatísticas por coluna e `SO_FRENTE=1` para depois da
passada 1.

## Descrição matemática

**Palavras e estados.** Ordene as arestas do grafo do cavalo R×L como e_1, …, e_m: por coluna da
ponta direita e, dentro da coluna, na ordem do `tmE`. As colunas virtuais −2 e −1 dão arestas
inexistentes, sempre "fora". Um subconjunto X ⊆ E corresponde a uma palavra x ∈ {0,1}^m. O prefixo
x_1…x_k determina um estado σ_k:

- o grau (0, 1 ou 2) de cada casa das três colunas ativas;
- o pareamento das pontas de caminho (rótulos renumerados canonicamente);
- o bit "já fechou um ciclo".

Se uma restrição local falhar, o estado é ⊥. As restrições são: grau maior que 2; casa que sai da
janela sem grau 2; ciclo fechado antes do fim; aresta depois do fechamento. Vale
σ_{k+1} = T_k(σ_k, x_{k+1}), e os deslocamentos de coluna são transições determinísticas, sem
decisão. X é um ciclo hamiltoniano se e só se σ_m = σ_fim, o estado em que todas as casas têm grau 2
e o ciclo fechou. Ramo "dentro" sempre muda o grau da casa b, então T_k(σ,0) ≠ T_k(σ,1). Assim os
caminhos de σ_0 a σ_fim no grafo em camadas correspondem às palavras aceitas, e estas correspondem
aos tours. Essa é a bijeção tours ↔ caminhos aceitos. Que o estado é estatística suficiente é a
correção do `tmE`, já validada contra a OEIS A175881. Aqui ela foi reconferida: N(6×6) = 9862,
N(6×8) = 55.488.142 e N(6×10) = 239.187.240.144.

**Contagens para trás.** f_k(σ) = número de completamentos x_{k+1…m} aceitos a partir de σ:

  f_m(σ) = [σ = σ_fim],  f_k(σ) = f_{k+1}(T_k(σ,0)) + f_{k+1}(T_k(σ,1)),  f(⊥) = 0,  N = f_0(σ_0).

**Sorteio.** Partindo de σ_0, escolha x_{k+1} = b com probabilidade f_{k+1}(T_k(σ_k,b)) / f_k(σ_k).
Os estados com f = 0 têm probabilidade 0 e nunca são visitados.

**Uniformidade (produto telescópico).** Para toda palavra aceita x,

  P(x) = ∏_{k=0}^{m−1} f_{k+1}(σ_{k+1}) / f_k(σ_k) = f_m(σ_m) / f_0(σ_0) = 1/N.

Logo cada tour sai com probabilidade exatamente 1/N, e as amostras de chamadas independentes são
i.i.d.

**Implementação com pontos de verificação.** Guardar f em todas as camadas custa
Σ (estados) ≈ L · 19 · 10^6 entradas no 6×L, cerca de 13 GB no 6×40. Por isso só as fronteiras de
coluna B_j ficam guardadas (chaves ordenadas, f e g), e o resto é recalculado:

1. **Passada para frente:** os conjuntos B_j alcançáveis e os pesos para frente g_j.
2. **Passada para trás:** para j = L−1, …, 0, reexpande a coluna j+1 a partir de B_j, calcula f
   dentro dela e grava f_j. Poda de B_j os estados com f_j = 0. Em cada fronteira confere
   Σ_s g_j(s) f_j(s) = N.
3. **Sorteio:** para j = 0, …, L−1, reexpande a coluna, recalcula f e avança todas as S amostras do
   lote. Na mesma reexpansão calcula as marginais exatas
   P(e ∈ T) = Σ_s g_t(s) f_{t+1}(in(s)) / Σ_s g_t(s) f_t(s).

O custo é cerca de 3 vezes o de uma contagem. A memória fica em Σ_j |B_j| mais uma coluna
expandida: 8 bytes de ponteiros por estado na passada 1, e 24 bytes (ponteiros, f em double e f
inteiro) nas passadas 2 e 3.

**Aritmética.**

- **Modo inteiro exato**, usado quando N < 2^63 (o 6×L até L ≈ 14 e o 8×8, com N ≈ 1,3·10^13): f é
  guardado mod 2^64, o que é exato porque f ≤ N, e "dentro" é escolhido por rejeição com
  probabilidade exatamente f_in/(f_in + f_out). O único desvio da uniforme vem do gerador
  (xoshiro256**).
- **Modo double**, para N maiores: f é renormalizado pelo máximo em cada fronteira, com o log da
  escala guardado à parte. Cada f̃ é soma de termos não negativos, então seu erro relativo é
  θ ≤ (K+L)·u, com K = número de camadas e u = 2^−53. A probabilidade de decisão p̃ e o sorteio
  u·(f_o+f_i) < f_i erram p por no máximo (2K+3)u em valor absoluto. Acoplando passo a passo o
  sorteador ideal ao real, eles divergem no passo k com probabilidade ≤ |p̃_k − p_k|. Logo
  **TV(sorteado, uniforme) ≤ K(2K+3)u**, cerca de 1,3·10^−10 no 6×40 (K = 760). Isso fica 10^7
  vezes abaixo do que 10^6 amostras resolvem (cerca de 10^−3).
- **Sem underflow:** o menor f relativo numa fronteira foi 8·10^−7 no 6×20.

## Resultados

### Validação no 6×6 (10^6 amostras, 5,8 s no total)

| teste | observado | referência |
|---|---|---|
| amostras que são um dos 9862 tours | 100 % (0 inválidas) | — |
| tours distintos sorteados | 9862 | 9862 |
| χ² por tour (gl = 9861) | 9712,7, p = 0,85 | — |
| TV empírica | 0,03929 | i.i.d. uniforme: 0,03962 ± 0,00029 (200 simulações) |
| marginais da contagem vs enumeração | diferença máx. 1,2·10^−14 | — |
| marginais amostrais (80 arestas) | max \|z\| = 2,50; Σz² = 86,0 | — |
| estatística de cruzamentos, 5·10^4 amostras | média 57,817 ± 0,010 | exata 57,826; χ² do histograma 12,9 com 14 gl |

Repetimos com mais 5 sementes no modo exato e 6 no modo double (`FORCA_DOUBLE=1`). Os 12 valores-p
do χ² foram 0,85, 0,26, 0,72, 0,65, 0,40, 0,26 (exato) e 0,024, 0,53, 0,67, 0,56, 0,50, 0,83
(double). O 0,024 da primeira semente double não se repetiu e é compatível com acaso entre 12
testes (`sementes_6x6.json`).

### Validação no 6×8 (10^6 amostras, 21 s)

- **Contagem:** N(6×8) = **55.488.142**, igual ao `tmE` e à OEIS A175881. A contagem para trás
  reproduz o mesmo N, e Σ g·f = N vale em todas as fronteiras.
- **Simetria das marginais:** sob as reflexões horizontal e vertical e a rotação de 180°, o defeito
  máximo é 7·10^−14. A contagem anda da esquerda para a direita, então a simetria esquerda–direita
  é uma conferência real. As marginais somam 48.
- **Marginais amostrais vs exatas** (116 arestas, 8 delas forçadas, nos cantos): max |z| = 2,62,
  4,3 % com |z| > 2 e Σz² = 96 para 108 arestas livres.

### Viabilidade (1 núcleo, gcc −O3)

| tabuleiro | Σ\|B_j\| (após poda) | máx. estados numa coluna | passadas 1+2+3 | pico RAM |
|---|---|---|---|---|
| 6×6 | 1,16 M (6,7 mil) | 11,9 M | 2,5 + 2,1 + 0,8 s (10^6 amostras) | 0,32 GB |
| 6×8 | 2,7 M (254 mil) | 19,3 M | 7,8 + 7,1 + 5,5 s (10^6 amostras) | 0,52 GB |
| 6×10 | 4,3 M (1,1 M) | 19,5 M | 19,7 + 13,7 + 7,8 s | 0,58 GB |
| 6×20 | 12,2 M (6,1 M) | 19,5 M | 47 + 46 + 31 s | 0,85 GB |
| 6×40 | 28,0 M (16,2 M) | 19,5 M | 107 + 102 + 87 s (5000 amostras) | 1,13 GB |
| 7×10, 7×20 | **não rodados** (ver abaixo) | | | |
| 8×8 | **não rodado** (ver abaixo) | | | |

No 6×L o custo é linear em L: cerca de 1,1 s por coluna e por passada, e cerca de 25 MB de
fronteira por coluna. O custo por amostra é desprezível perto das passadas, cerca de 1 µs por
coluna e amostra.

**7×L, medido só nas colunas iniciais da passada 1.** As fronteiras têm 1; 1024; 41 mil; 629 mil;
8,0 M; 15,7 M estados. A coluna 6 soma 332 M estados nas suas 22 camadas e levou 124 s com 3,2 GB.
No regime (do `tmE`), a fronteira alterna entre 12,2 M e 16,1 M estados, com camada máxima de 39 M,
então espera-se 400–600 M estados por coluna. Estimativa para o 7×10:

- tempo: cerca de 150–250 s por coluna e passada, ou seja 1–1,5 h para as 3 passadas;
- memória: 24 bytes × 500 M ≈ 12 GB de coluna expandida nas passadas 2 e 3, mais 0,5 GB de
  fronteira por coluna, ou seja 15–20 GB. Dá para baixar para cerca de 8 GB por coluna se o modo
  double deixar de guardar o f inteiro;
- 7×20: cerca de 2–3 h e 20–25 GB.

Isso não cabe aqui (8 GB livres, outra medição rodando). No Kaggle (31 GB, 12 h) deve caber, mas
apertado no 7×20. O
programa gasta cerca de 2 vezes o tempo do `tmE` por estado, porque guarda os ponteiros pai → filho.

**8×8 e 10×10: estimativa, não rodado.** As fronteiras do 8×L medidas foram 1; 4096; 442 mil;
10,3 M. A coluna 4 levou 59 s e 1,2 GB, e a coluna 5 não coube em 5,5 GB e 120 s. Para os 6×,
7× e 8× linhas, as razões da coluna 3→4 são 9,7, 15,3 e 23,2, e a fronteira de regime cresce
cerca de 20 vezes por linha (0,79 M → 16 M). Extrapolando, a fronteira do 8×L no regime fica em
cerca de 3–4·10^8 estados, com cerca de 30 vezes isso por coluna, ou seja cerca de 10^10 estados.
A 0,37 µs por estado (o medido no 7×6), isso dá:

- cerca de 1 h por coluna e passada;
- cerca de 4–5 h por passada no 8×8, porque só as colunas 5–8 são caras;
- cerca de 12–15 h para as três passadas;
- **cerca de 80 GB** só para os ponteiros de uma coluna expandida, e cerca de 240 GB com f nas
  passadas 2 e 3.

**Não cabe no Kaggle (31 GB) com este programa.** Caminhos possíveis, não implementados:

- encontro no meio, usando a simetria do quadrado, porque no 6×6 só 0,6 % dos estados alcançáveis
  sobrevivem à poda;
- pontos de verificação por aresta em vez de por coluna;
- ZDD com redução de nós, como Löbbing–Wegener.

O 10×10 está fora de alcance. Os rótulos de 4 bits só vão até R = 9, e a fronteira extrapolada
(cerca de 20 vezes por linha) fica na ordem de 10^11 estados.

### Demonstração: cruzamentos de arestas no tour típico

X = número de pares de arestas do tour que se cruzam no interior. Não sai da contagem, que dá só N e
as marginais (seria preciso a marginal de cada par). As amostras são i.i.d., então o erro padrão é
dp/√S, sem tempo de autocorrelação. Como conferência, a média do número de arestas "deitadas"
(|Δc| = 2) bate com a soma exata das marginais: z = 0,67; −1,58; 0,16 (6×6, 6×10, 6×20). No 6×40 a primeira semente
(5000 amostras) deu z = −2,98 (p ≈ 0,003). Refizemos com outra semente e 20 000 amostras: z = −0,36.
Um viés real de −0,25 daria ali z ≈ −6, então o −2,98 foi flutuação. Fica registrado porque é o
tipo de coisa que "amostragem engana" pede para não esconder.

| tabuleiro | S | X médio ± erro padrão | X por casa | maior trecho reto (moda) |
|---|---|---|---|---|
| 6×6 | 50 000 | 57,817 ± 0,010 (exato 57,826) | 1,6060 ± 0,0003 | 2 |
| 6×10 | 1000 | 91,00 ± 0,12 | 1,5166 ± 0,0020 | 2 |
| 6×20 | 1000 | 173,72 ± 0,19 | 1,4477 ± 0,0015 | 2 |
| 6×40 | 20 000 | 339,95 ± 0,06 | 1,4165 ± 0,0003 | 3 |

Leituras:

- **Cruzamentos.** X/(RL) decresce com L, pelo efeito das bordas laterais. A inclinação entre 6×20
  e 6×40 é (339,95 − 173,72)/20 ≈ 8,31 cruzamentos por coluna, ou seja **≈ 1,385 por casa no
  interior da faixa de altura 6**.
- **Maior trecho reto.** No 6×40 a distribuição é 2: 35 %, 3: 55 %, 4: 7 %, 5: 2 % (média
  2,763 ± 0,005). No 6×6 o máximo é 2. Na altura 6, um trecho reto tem no máximo 5 movimentos
  (direção (±1, ±2)).
- **Marginais no 6×40** (692 arestas, 20 000 amostras): max |z| = 3,03 e 4,6 % com |z| > 2. O
  defeito de simetria das marginais exatas é ≤ 8·10^−14.

## Limitações

- **Altura.** Só faixas R×L com R ≤ 7 na prática. O 8×8 exige outra estrutura de dados.
- **Recontagem.** Cada execução refaz as três passadas, porque as contagens não são gravadas em
  disco. Para muitas amostras do mesmo tabuleiro, basta aumentar S: o custo marginal por amostra é
  cerca de 1 µs por coluna.
- **Modo double.** A uniformidade é exata a menos de TV ≤ 10^−10 (cota acima). O modo inteiro é
  exato a menos do gerador pseudoaleatório.
- **Desempenho.** O programa não é otimizado: tabelas de espalhamento recriadas a cada camada, um
  único núcleo, cerca de 2 vezes o custo do `tmE` por estado.

## Veredito

**Positivo, com alcance limitado.**

- **O que funciona.** O sorteador é exatamente uniforme por construção (produto telescópico), e a
  validação confirma:
  - 6×6: χ² por tour com p = 0,85 e TV igual à de amostras i.i.d. ideais, em 10^6 amostras e 12
    sementes;
  - 6×8: marginais por aresta dentro do erro estatístico.
- **Alcance.** Roda em faixas 6×L com L até 40 (e além, linear em L) em minutos e cerca de 1 GB.
  Com isso dá para medir qualquer estatística do tour típico com barra de erro honesta, sem tempo de
  mistura. Serve, por exemplo, como verdade de referência para as cadeias de Markov.
- **Limites.** O 7×L cabe só no Kaggle (estimativa de 1–3 h e 15–25 GB, apertado nos 31 GB). O **8×8 não cabe** com
  este programa (10^10 estados por coluna expandida, 80–240 GB), e o 10×10 está fora de alcance.
- **Novidade.** O método é prior art (Nijenhuis–Wilf; sorteio em BDD/ZDD), e não reivindicamos
  novidade.
