# 21: DAG mínimo do 7×L medido no Kaggle, e função geradora P/Q das faixas 3×L e 5×L

Duas perguntas:

- **A.** O exp. 18 mediu o DAG de fronteira (alcançáveis, podados, QOBDD reduzido, ZDD) para
  h = 3, 5 e 6, e só **estimou** h = 7. Quanto ele mede de verdade em 7×L?
- **B.** Σ_L N(h×L) x^L = P(x)/Q(x). Qual é o grau de Q para h = 3 e h = 5, e como ele se compara à
  largura do DAG mínimo? Quais são as raízes ("ondas") no 3×L?

## A. 7×L no Kaggle

Kernel privado `matheusfsc/knight-dag-7xl` (CPU, sem internet, versão 1, status COMPLETE). Ele roda
o `dag.c` do exp. 18 **sem alteração** (sha256 conferido no próprio kernel). A passada para frente
foi feita uma vez até L = 16, porque as fronteiras B_j não dependem de L. Depois vieram as passadas
para trás de 7×16, 7×12, 7×10 e 7×8, duas em paralelo.

- **Tempo:** 75 min no total. A passada para frente levou cerca de 130 s por coluna. A passada para
  trás levou 330 a 510 s por pedaço de 2 colunas.
- **Memória:** pico de 6,5 GB por processo. A estimativa prévia era de cerca de 10 GB.
- **Disco:** cerca de 4 GB de pontos de verificação, apagados no fim.
- **Teste local antes do envio:** o mesmo notebook rodou com R = 6, L = 8 e 10. As linhas `CAM`/`N`
  saíram idênticas às de `../18_dag_reduzido/saidas/saida_6x{8,10}.txt`, conferidas com `diff`.

### Contagem

N(7×8), N(7×10), N(7×12) e N(7×16) batem exatamente com a OEIS A193054 (7 × 2n), linha DATA
consultada em 2026-12-24. Os valores são 34 524 432 316; 1 250 063 279 938 854;
38 350 427 205 194 670 084; 40 157 773 188 600 794 694 366 079 616. Também batem com o N mod 2^64 de
`faixas_R7/g7.txt`.

### Por tabuleiro

| tabuleiro | máx alc | máx poda | máx red | máx zdd | total alc | total poda | total red | total zdd |
|---|---|---|---|---|---|---|---|---|
| 7×8 | 38 184 686 | 4 991 095 | 2 992 570 | 1 936 893 | 1,223·10^9 | 1,551·10^8 | 8,36·10^7 | 4,49·10^7 |
| 7×10 | 39 235 191 | 21 788 533 | 18 304 938 | 13 544 843 | 2,088·10^9 | 6,719·10^8 | 5,203·10^8 | 3,216·10^8 |
| 7×12 | 39 235 191 | 22 500 275 | 18 952 301 | 14 117 433 | 2,953·10^9 | 1,244·10^9 | 1,016·10^9 | 6,421·10^8 |
| 7×16 | 39 235 191 | 22 583 557 | 19 021 097 | 14 177 396 | 4,682·10^9 | 2,387·10^9 | 2,008·10^9 | 1,283·10^9 |

### Regime (meio do 7×16)

As fronteiras 8 e 10 são idênticas nas quatro medidas. As fronteiras 9 e 11 diferem em 1 estado:
o período é 2, como em h = 3 e 5.

| medida | fronteira (par / ímpar) | máx. por camada | nós por coluna (Δtotal/ΔL, 7×12 → 7×16) |
|---|---|---|---|
| alc | 16 126 880 / 12 182 118 | 39 235 191 | 432 342 748 |
| poda | 10 122 611 / 8 879 229 | 22 583 557 | 285 881 490 |
| red | 10 032 450 / 8 857 358 | 19 021 097 | 248 010 553 |
| zdd | 7 663 636 / 6 101 465 | 14 177 396 | 160 259 838 |

Razões por coluna em regime: red/alc = 0,574, red/poda = 0,868 e zdd/red = 0,646. As faixas
anteriores dão 0,55–0,61, 0,87–0,90 e 0,58–0,64. O padrão de h = 3, 5 e 6 se mantém: quase todo o
ganho vem da poda, e a fusão por função-resto acrescenta só cerca de 13 %.

### Medido contra a estimativa do exp. 18

| grandeza (red) | estimativa | medido |
|---|---|---|
| máx. por camada | 1,7–2,3·10^7 | **1,90·10^7** (dentro) |
| fronteira | 6–9·10^6 | **8,86–10,03·10^6** (um pouco acima) |
| nós por coluna | ~4·10^8 (fator 35–40 sobre h = 6) | **2,48·10^8** (fator 23,2; a estimativa errou para cima por 1,6×) |

Fatores de 6 para 7 linhas (red): 20,2 na fronteira, 25,3 no máximo por camada e 23,2 por coluna. O
fator por linha **não** cresceu de 5→6 para 6→7: era 23,7–25,7 na fronteira e 34,3 por coluna. A
extrapolação do exp. 18 ("o fator aumenta com h") fica enfraquecida. Com 4 alturas (3, 5, 6, 7), o
fator por linha oscila entre cerca de 17 e 34, sem tendência clara.

Efeito de borda no 7×8 (todas as camadas a no máximo 4 colunas de uma borda): o máximo red é
3,0·10^6, contra 1,9·10^7 em regime, e o total red é 8,4·10^7, contra 1,2·10^9 alcançáveis.

## B. Função geradora racional P/Q

Método: `matriz_transf.c` monta a matriz de transferência **por coluna** T sobre os estados de
fronteira do `dag.c`. As colunas virtuais −2 e −1 entram como casas de grau 2, então o passo é o
mesmo em toda coluna e N(h×L) = (T^L)[fim, ini]. Ficam só os estados vivos, isto é, alcançáveis a
partir de ini e que chegam a fim. A sequência satisfaz então uma recorrência linear de ordem ≤ número
de estados vivos. Com M + 1 ≥ 2·(essa cota) termos, o Berlekamp–Massey dá a recorrência mínima
exata.

### 3×L, exato em inteiros (`pq_3xL.py`, `pq_3xL.json`)

- **Estados:** 270 alcançáveis e 160 vivos, com 458 arestas. Foram usados 521 termos.
- **Recorrência:** ordem mínima 45. Q tem grau 42 e só potências pares de x, ou seja grau 21 em
  y = x². P tem grau 44, o que dá ordem 45 e 3 autovalores nulos de transiente.
- **Conferências:** Q·A anula os coeficientes de 45 até 520, e mdc(P, Q) = 1. N(3×L) confere com o
  exp. 18 para L = 10, 12, 16, 20, 30, 40, e N(3×2n) confere com a linha DATA da A070030.
- **Q(x) = −(131072y^21 + 573440y^20 − 966656y^19 + … + 64y² + 6y − 1)**, com y = x². A sympy diz
  que esse polinômio de grau 21 em y é **irredutível sobre Q**.
- **Prior art.** É a mesma função geradora que já está na OEIS A070030 (recorrência de ordem 21 em n,
  Kotesovec 2016). **Nada novo aqui**; serve de conferência do método.

Autovalores por coluna, isto é, os inversos das raízes de Q. Cada valor de y aparece como ±√y. A
tabela dá módulo e argumento, e eles batem com os autovalores dominantes de T calculados pelo ARPACK
(`autovalores_3xL.json`).

| módulo | argumentos (graus) | papel |
|---|---|---|
| 3,119490 | 0, 180 | dominante: N(3×2n) ~ c·9,73122^n (3,11949² = 9,73122; ~1,4611 por casa) |
| 2,091327 | ±88,18, ±91,82 | primeira "onda": razão 0,670 por coluna; período de cerca de 4 colunas, modulado |
| 1,848229 | 0, 180 | real |
| 1,552609 | ±32,55, ±147,45 | complexo |
| 1,551382 | ±83,13, ±96,87 | complexo |
| 1,474820; 1,458455; 1,308506 | 0, 180 | reais |
| 1,337198 | ±90 | |
| 1,131939; 1,039636; 1,037354 | vários | complexos |
| 1,042837; 1,007366 | 0, 180 | reais |
| 0,419991 | ±90 | |
| 0 (×3) | | transiente (grau de P ≥ grau de Q) |

O par ± em todo autovalor reflete a paridade: N(3×L) = 0 para L ímpar. O que oscila de verdade é
y = x², e as "ondas" em y têm argumento 2θ. Por exemplo, a primeira tem |y| = 4,3736 e arg ≈ ±176,4°,
ou seja, alterna de sinal com uma deriva lenta.

### 5×L, módulo primos (`bm_mod.c`, `bm_5xL.json`, `bm_5xL.log`)

- **Estados:** 66 951 alcançáveis e **41 847 vivos**, com 1 461 058 arestas. As fronteiras podadas
  em regime do exp. 18 somam 22 137 + 19 707 = 41 844.
- **Termos:** a_0..a_83894, isto é, 2·41 847 + 200 termos, calculados mód p pelo produto
  matriz-vetor esparso. Cada primo levou de 3 a 6 min localmente, em 1 núcleo.
- **Primos:** 2147483647, 2147483629, 2147483587 e 2147483579, todos de 31 bits.

| resultado | os 4 primos |
|---|---|
| ordem mínima da recorrência (BM) | **8213** nos 4 |
| grau de Q | **8212** em x = **4106 em y = x²** (todos os coeficientes ímpares nulos) |
| folga M + 1 − 2·ordem | 67 469 (o BM estabilizou muito antes do fim) |
| coef. de x² em Q | −590 nos 4 (normalizado Q(0) = 1) |
| a_6..a_12 mód p | batem com A175855 (8; 44 202; 13 311 268; 4 557 702 762) |

- **Rigor.** A ordem 8213 é rigorosa como **cota inferior** da ordem sobre Q: o posto de Hankel
  mód p ≤ posto sobre Q. A igualdade sobre Q é o caso genérico, e os 4 primos concordam, mas não está
  provada.
- **Coeficientes.** Os coeficientes inteiros de Q não foram reconstruídos, porque seria preciso CRT
  com muitos primos. Fica `Q5_mod_2147483647.txt` como amostra.

Autovalores de maior módulo de T, por ARPACK (`autovalores_5xL.json`, 40 autovalores). **Ressalva:**
são autovalores de T e não foi verificado que cada um é raiz de Q. Um autovalor pode sumir de P/Q por
cancelamento.

| módulo | argumentos (graus) |
|---|---|
| **18,12031** | 0, 180 (dominante; 18,12031² = 328,3456 = razão a(20)/a(19) da A175855, que dá 328,34562; ~1,7850 por casa) |
| 10,60863 | 0, 180 (razão 0,585) |
| 9,87023 | ±89,3, ±90,7 |
| 9,74880 | ±80,6, ±99,4 |
| 9,64776; 9,12138 | 0, 180 |
| 8,70300; 8,67014; 8,50049; 8,45558; 8,41102 | complexos, perto de 0/90/180 |

### Grau de Q contra a largura do DAG mínimo

| h | grau de Q em y = x² (por par de colunas) | estados vivos de T | red na fronteira (exp. 18, par / ímpar) | máx red por camada |
|---|---|---|---|---|
| 3 | 21 | 160 | 69 / 69 | 105 |
| 5 | 4106 | 41 847 | 21 023 / 19 394 | 32 591 |

A descrição **linear** mínima (posto de Hankel, isto é, a dimensão da realização linear mínima)
é cerca de **5 vezes menor** que a largura da fronteira do DAG determinístico mínimo
(Myhill–Nerode), e cerca de 10 vezes menor que o número de estados vivos. Isso é esperado: o
autômato booleano mínimo precisa distinguir funções-resto diferentes, enquanto a realização de
contagem só precisa do posto do espaço que elas geram. **O ganho é um fator constante.** O grau
cresce com h tanto quanto a largura: de 21 para 4106 ao subir 2 linhas (fator ~196, ou ~14 por
linha), contra ~290 da largura red. Não há sinal de que a descrição linear seja subexponencial em h.

## Prior art

- **3×L:** a função geradora já está na A070030 (Kotesovec). A175855 (5 × 2n) e A193054 (7 × 2n) não
  trazem função geradora nem recorrência nas páginas consultadas, mas as tabelas de Knuth (2025;
  A383660–A383664) e os b-files sugerem que outros já calcularam essas contagens. **Não procuramos**
  se o grau 4106 do 5×L já foi publicado. Não reivindicamos novidade.
- **Métodos:** matriz de transferência e Berlekamp–Massey são clássicos. Para BDD/ZDD e o método de
  fronteira, ver o README do exp. 18.

## Arquivos

| arquivo | o que é |
|---|---|
| `dag.c` | cópia idêntica de `../18_dag_reduzido/dag.c` |
| `roda_kaggle.py` | driver: frente uma vez, trás por L em pedaços, com retomada e conferência de N |
| `gera_notebook.py`, `kaggle_7xL/` | gera o notebook (dag.c e driver embutidos em base64) e o `kernel-metadata.json` |
| `saidas_kaggle/` | saída baixada do kernel: `saidas/saida_7xL.txt` (linhas CAM/N), `resultados_7.json`, logs |
| `analisa_7xL.py`, `analise_7xL.txt` | tabelas por tabuleiro e coluna, Δ por coluna, conferência com A193054 |
| `matriz_transf.c` | matriz de transferência por coluna (estados vivos) |
| `matriz_3.txt` | a matriz do 3×L (a do 5×L tem 20 MB e é regenerável: `matriz_transf 5 m5.txt`, ~1 min) |
| `pq_3xL.py`, `pq_3xL.json` | P/Q exatos, fatoração e raízes do 3×L |
| `bm_mod.c`, `bm_5xL.json`, `bm_5xL.log`, `Q5_mod_2147483647.txt` | BM mód p do 5×L |
| `autovalores.py`, `autovalores_{3,5}xL.json` | autovalores dominantes de T (ARPACK) |

```sh
gcc -O3 -march=native -o mt matriz_transf.c && gcc -O3 -march=native -o bm bm_mod.c
./mt 3 m3.txt && ./mt 5 m5.txt
./bm m5.txt 0 2147483647 2147483629 2147483587 2147483579      # ~20 min, 1 núcleo
PYTHONPATH=<sympy> python pq_3xL.py m3.txt ../18_dag_reduzido/saidas > pq_3xL.json
python autovalores.py m5.txt 40 > autovalores_5xL.json
python gera_notebook.py 7 16,12,10,8 2 && kaggle kernels push -p kaggle_7xL
```

## Limitações

- **Ordem de variáveis.** Há uma só ordem de variáveis, a do exp. 18. O regime do 7×L foi tomado
  de um único tabuleiro (7×16), e o regime é definido por contagem, sem verificar que as camadas
  sejam isomorfas.
- **Grau do 5×L.** O grau 8213 do 5×L é cota inferior rigorosa e igualdade genérica (4 primos), não
  provada sobre Q. Os coeficientes inteiros não foram reconstruídos.
- **Autovalores do 5×L.** São os de T, em ponto flutuante, sem verificar que pertencem a Q.
- **7×L.** Não calculamos P/Q do 7×L. Os estados vivos devem passar de 1,8·10^7, e o BM exigiria
  cerca de 4·10^7 termos com uma passada de coluna por termo: inviável assim.
- **sympy.** Não está no venv. Foi instalado com `pip --target` numa pasta temporária, só para
  fatorar o Q do 3×L.

## Veredito

**Medição positiva; a hipótese de compressão continua negativa.**

- **7×L medido.** Em regime, o DAG mínimo para esta ordem tem 1,90·10^7 nós no máximo por camada,
  ~10^7 na fronteira e **2,48·10^8 nós por coluna** (ZDD: 1,60·10^8). A estimativa do exp. 18
  acertou o máximo por camada, mas errou para cima o total por coluna, por 1,6×. O fator por linha
  de 6 para 7 (~20–25) não é maior que o de 5 para 6, então a extrapolação "o fator cresce com h" não
  se confirma com este ponto.
- **P/Q.** No 3×L o grau de Q é 21 em x², a mesma recorrência já conhecida da A070030 (Q irredutível;
  dominante 3,11949 por coluna; primeira onda com módulo 2,0913, perto de ±90°). No 5×L o grau é
  **4106 em x²** (ordem 8213, cota inferior rigorosa, igualdade nos 4 primos). Isso é ~5× menor que a
  largura do DAG mínimo booleano, mas cresce exponencialmente em h no mesmo ritmo. A descrição
  linear ganha um fator constante, não uma mudança de escala.
