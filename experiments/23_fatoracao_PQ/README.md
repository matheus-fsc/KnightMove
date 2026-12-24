# 23: fatoração do denominador Q da função geradora do 5×L

Pergunta (Parte A do pedido "fatoração / janela"): Σ_L N(5×L) x^L = P/Q, com Q de grau 4106 em y = x²
(exp. 21). O grau grande não diz se existe fórmula fechada: nos dominós o grau também cresce
exponencialmente com a largura e Kasteleyn resolve o modelo. O que distingue é a **fatoração**. O Q do
5×L se quebra em muitos fatores pequenos (estrutura, como nos dominós) ou se comporta como um polinômio
genérico?

Critérios fixados antes de rodar (do pedido, não alterados):

- ESTRUTURA: em todos os primos, número de fatores acima do percentil 99 da referência aleatória, ou um
  mesmo grau pequeno repetido sistematicamente.
- GENÉRICO: graus compatíveis com a referência em todos os primos.
- Quebra em 2 ou 3 fatores grandes: conferir simetria antes de concluir.

## Arquivos

| arquivo | o quê |
|---|---|
| `bm_mod.c`, `matriz_transf.c` | cópias sem alteração dos do exp. 21 (matriz de transferência por coluna e Berlekamp–Massey mód p) |
| `matriz_domino.py` | matriz de transferência dos dominós m×L no mesmo formato (controle positivo) |
| `referencia_aleatoria.py` | fatora polinômios mônicos aleatórios mód p (referência A3-ii) |
| `fatora_Q.py` | A1, A4, A5, A6: mdc(Q, Q'), fatoração, raízes em F_p, somas de subconjuntos, critério de Jordan |
| `dados/fatoracao.json` | todos os graus de todos os fatores, por modelo e primo |
| `dados/ref{16,21,32,64,4106}.json` | referência aleatória (2000 polinômios por grau; 200 no grau 4106) |
| `dados/bm_*.log`, `dados/primos.txt` | saída do BM (ordem, folga, a_6..a_12) para os 20 primos |

Os Q mód p (`Q_<p>.txt`, 51 KB cada) não foram versionados; regenere com:

```sh
gcc -O3 -march=native -o mt matriz_transf.c && gcc -O3 -march=native -o bm bm_mod.c
./mt 5 m5.txt && ./bm m5.txt 0 $(cat dados/primos.txt)          # 5×L, 2 a 5 min por primo
./mt 3 m3.txt && ./bm m3.txt 0 $(cat dados/primos.txt)          # 3×L
python matriz_domino.py 12 d12.txt && ./bm d12.txt 0 $(cat dados/primos.txt)
pip install --target <dir> python-flint      # fora do venv; PYTHONPATH=<dir>
python fatora_Q.py fatoracao.json cavalo5=<dir com Q_*.txt> ...
```

O `Q_2147483647.txt` regenerado é idêntico byte a byte ao `Q5_mod_2147483647.txt` do exp. 21.

## Método

1. **Termos e BM (A4 incluído).** Os 20 maiores primos abaixo de 2^31 (os 4 do exp. 21 e mais 16).
   Para cada um, a_0..a_83894 mód p (2·41 847 + 200 termos, a cota completa de estados vivos) e BM.
2. **Controles positivos (A2).** Dominós 8×L, 10×L, 12×L pelo mesmo caminho: estados = máscaras da
   coluna (70, 252 e 924 vivos), mesmos 20 primos, mesmo `bm_mod.c`. Ordem mínima 16, 32 e 64
   (= 2^{m/2}), em x (os dominós têm termos ímpares).
3. **Controles genéricos (A3).** (i) 3×L do cavalo (grau 21 em y), mesmo caminho; (ii) mônicos
   aleatórios mód 2^31 − 1 do mesmo grau de cada modelo (2000 por grau; 200 no grau 4106).
4. **Fatoração (A1).** python-flint 0.9.0 (`nmod_poly.factor`, FLINT), depois de conferir
   mdc(Q, Q') = 1 mód p.
5. **A5 / A6.** Bitset das somas de subconjuntos dos graus em cada primo, interseção sobre os 20; e
   procura de fator de grau primo ℓ com d/2 < ℓ < d − 2.

## Resultados

### Tabela principal

Para os 20 primos, a ordem do BM do 5×L foi 8213 em todos, com folga 67 469 e a_6..a_12 conferindo
com a A175855. O grau em y foi 4106 em todos, com mdc(Q, Q') = 1 em todos (Q livre de quadrados mód p
nos 20 primos).

5×L, um primo por linha (graus ≤ 10 entre colchetes):

| primo | nº de fatores | maior grau | graus ≤ 10 | todos os graus |
|---|---|---|---|---|
| 2147483647 | 9 | 2801 | [4, 6, 9] | 4, 6, 9, 58, 94, 268, 293, 573, 2801 |
| 2147483629 | 6 | 2618 | [] | 66, 235, 236, 455, 496, 2618 |
| 2147483587 | 12 | 1425 | [1, 1, 4, 6, 8] | 1, 1, 4, 6, 8, 21, 26, 223, 471, 892, 1028, 1425 |
| 2147483579 | 9 | 1780 | [1, 2, 3, 3] | 1, 2, 3, 3, 39, 48, 629, 1601, 1780 |
| 2147483563 | 7 | 1539 | [1, 10] | 1, 10, 281, 351, 941, 983, 1539 |
| 2147483549 | 8 | 3148 | [4] | 4, 13, 19, 30, 167, 348, 377, 3148 |
| 2147483543 | 11 | 1372 | [1, 1, 2, 4] | 1, 1, 2, 4, 11, 35, 140, 477, 941, 1122, 1372 |
| 2147483497 | 6 | 3060 | [9] | 9, 19, 38, 48, 932, 3060 |
| 2147483489 | 7 | 3678 | [9, 10, 10] | 9, 10, 10, 11, 93, 295, 3678 |
| 2147483477 | 11 | 2213 | [3, 5] | 3, 5, 13, 18, 48, 92, 322, 400, 477, 515, 2213 |
| 2147483423 | 9 | 2902 | [2, 8] | 2, 8, 15, 20, 80, 117, 430, 532, 2902 |
| 2147483399 | 11 | 2638 | [1, 1, 2, 2, 6, 6, 7, 8] | 1, 1, 2, 2, 6, 6, 7, 8, 141, 1294, 2638 |
| 2147483353 | 7 | 3302 | [1, 1] | 1, 1, 27, 100, 216, 459, 3302 |
| 2147483323 | 8 | 2959 | [1, 3, 5] | 1, 3, 5, 16, 66, 131, 925, 2959 |
| 2147483269 | 13 | 1745 | [2, 5, 7, 9] | 2, 5, 7, 9, 15, 69, 89, 91, 327, 535, 581, 631, 1745 |
| 2147483249 | 11 | 3453 | [1, 2, 3, 4, 9] | 1, 2, 3, 4, 9, 13, 25, 70, 92, 434, 3453 |
| 2147483237 | 13 | 2413 | [2, 2, 6, 10] | 2, 2, 6, 10, 12, 40, 50, 154, 212, 219, 225, 761, 2413 |
| 2147483179 | 9 | 2810 | [1, 7, 9] | 1, 7, 9, 17, 19, 26, 537, 680, 2810 |
| 2147483171 | 8 | 3198 | [1, 2, 2, 3, 10] | 1, 2, 2, 3, 10, 164, 726, 3198 |
| 2147483137 | 7 | 3929 | [1, 1, 7] | 1, 1, 7, 24, 29, 115, 3929 |

Resumo por modelo (20 primos cada; referência = mônicos aleatórios do mesmo grau mód 2^31 − 1):

| modelo | grau | nº de fatores (mín / média / máx) | referência: média / p99 | primos acima do p99 | maior grau (mín / máx) | graus ≤ 10 por primo (média; ref.) | interseção A5 |
|---|---|---|---|---|---|---|---|
| dominó 8×L | 16 (x) | 4 / 6,2 / 16 | 3,40 / 7 | 9 de 20 | 1 / 6 | 6,2; 2,95 | {0, 2, 4, …, 16} (todos os pares) |
| dominó 10×L | 32 (x) | 4 / 7,4 / 16 | 4,03 / 8 | 3 de 20 | 2 / 10 | 7,4; 2,89 | {0, 2, 10, 12, 20, 22, 30, 32} |
| dominó 12×L | 64 (x) | 6 / 13,0 / 24 | 4,67 / 9 | 18 de 20 | 3 / 12 | 12,5; 2,87 | {0, 4, 12, 16, …, 60, 64} |
| cavalo 3×L | 21 (y) | 1 / 3,7 / 8 | 3,64 / 7 | 1 de 20 | 7 / 21 | 3,05; 2,92 | **{0, 21}** |
| **cavalo 5×L** | **4106 (y)** | **6 / 9,1 / 13** | **8,51 / 15** | **0 de 20** | **1372 / 3929** | **3,2; 2,76** | **{0, 4106}** |

- A referência aleatória do grau 4106 dá média 8,51 fatores (teórica H_4106 ≈ 8,9), mediana 8,
  percentis 1 e 99 iguais a 4 e 15, mínimo 4 e máximo 16. O maior fator tem grau médio 2479.
- O 5×L fica no percentil médio 51,5 (estrito) / 62,9 (≤) da referência. Nenhum primo passa do p99.
  Graus pequenos repetidos dentro de um primo aparecem às vezes (1, 1; 2, 2; 6, 6; 10, 10), como na
  referência, mas nenhum grau pequeno aparece em todos os primos: o grau 1 aparece em 11 dos 20 e o
  grau 2 em 8 dos 20.
- Os dominós passam no teste de "estrutura": muitos fatores pequenos que se repetem (o 12×L dá doze
  ou mais fatores em quase todos os primos, quase todos de grau 6, e o p99 da referência é 9), e a
  interseção A5 é grande. Isso mostra que o caminho termos → BM → fatoração detecta estrutura quando
  ela existe.

### A4: média de raízes em F_p

Média sobre os 20 primos do número de raízes distintas em F_p: 5×L 0,80; 3×L 1,05; dominós 1,40,
0,80 e 0,80. Pela densidade de Chebotarev, a média sobre todos os primos é o número de fatores
irredutíveis sobre Q. Com 20 primos o teste é fraco: os dominós, que são redutíveis, também dão 0,8,
porque seus fatores têm grupos pequenos e só têm raízes em poucos primos, com muitas de uma vez.
Fica como medida compatível com "1 fator", não como argumento.

### A5: irredutibilidade sobre Q (condicional)

**Enunciado.** Seja Q_Z ∈ Z[y] o denominador verdadeiro, normalizado com Q_Z(0) = 1 (lema de Fatou:
uma série racional com coeficientes inteiros tem denominador mínimo em Z[y] com termo constante 1;
então o recíproco y^d Q_Z(1/y) é mônico inteiro). **Hipótese H:** para cada um dos 20 primos, o
polinômio que o BM devolve mód p é a redução de Q_Z mód p. Sob H, Q_Z tem grau 4106 e é irredutível
sobre Q.

*Prova sob H.* Se Q_Z = A·B sobre Q, com graus 0 < a < 4106, então por Gauss A e B podem ser tomados
em Z[y] com termo constante ±1 e recíprocos mônicos, e a redução mód p de cada um tem o mesmo grau.
Então a é soma de graus de fatores irredutíveis de Q mód p, para todo p. A interseção das somas de
subconjuntos sobre os 20 primos é {0, 4106}, logo não existe tal a. ∎

**Sobre H.** H vale se a ordem mínima da recorrência sobre Q for 8213, igual à ordem mód p: o posto
de Hankel mód p é ≤ ao posto sobre Q, então a ordem 8213 é cota inferior rigorosa, e se as duas
coincidem, a redução de Q_Z anula a sequência mód p com o grau mínimo e coincide com o polinômio do BM
(que é único). O que **não** está provado é que a ordem sobre Q não passa de 8213. Indícios: os 20
primos dão a mesma ordem e o mesmo grau, com folga de 67 469 termos; e no 3×L, onde Q_Z é conhecido em
inteiros (exp. 21), o polinômio do BM mód p é exatamente a redução de Q_Z nos 20 primos (conferido).
Para tornar H incondicional bastaria reconstruir Q_Z por CRT e verificar a recorrência em inteiros (ou
provar a cota sobre Q por posto de Hankel em inteiros), o que não foi feito.

O mesmo critério dá {0, 21} para o 3×L: reconfirma que o Q do 3×L é irredutível (já sabido pela sympy
no exp. 21).

### A6: grupo de Galois (condicional a H)

Três primos dão um fator de grau primo ℓ com 2053 < ℓ < 4104: ℓ = 2801 (p = 2^31 − 1), ℓ = 2213
(p = 2147483477) e ℓ = 3929 (p = 2147483137). Em p = 2^31 − 1, Q mód p é livre de quadrados, então
(Dedekind) o Frobenius tem tipo de ciclo (4, 6, 9, 58, 94, 268, 293, 573, 2801). Elevando à potência
mmc dos outros comprimentos (todos < 2801, logo primos com 2801) sai um 2801-ciclo. Um grupo
transitivo (Q irredutível, sob H) com um ℓ-ciclo, ℓ primo > d/2, é primitivo; com ℓ ≤ d − 3, o
teorema de Jordan dá Gal ⊇ A_4106. Além disso, esse Frobenius tem 9 ciclos e 4106 − 9 é ímpar, então
é permutação ímpar e Gal ⊄ A_4106. **Sob H, o grupo de Galois de Q_5×L é S_4106.** No 3×L, o mesmo
raciocínio (fator de grau 13 ou 11 em seis primos) dá S_21, como já se sabia.

## Veredito

**GENÉRICO.** Pelo critério fixado antes de rodar: nos 20 primos o número de fatores do Q do 5×L fica
entre 6 e 13, dentro da referência aleatória (média 8,5, p99 = 15, percentil médio 51 a 63). Nenhum grau
pequeno se repete de forma sistemática. Os controles se comportam como deviam: os dominós mostram
estrutura e o 3×L é genérico. Não houve quebra em fatores grandes, então a verificação de simetria
não foi necessária.

Separação:

- **Provado.** A ordem mínima da recorrência de N(5×L) é ≥ 8213 (cota rigorosa via posto mód p). Q mód
  p tem grau 4106 em y e é livre de quadrados nos 20 primos, com os graus da tabela.
- **Provado sob a hipótese H** (o BM mód p é a redução do Q inteiro): Q é irredutível sobre Q e tem
  grupo de Galois S_4106.
- **Medido.** Contagem de fatores no percentil 51–63 da referência; média de 0,8 raízes por primo.
- **Conjectura.** H vale (equivale a "a ordem sobre Q é 8213").

O que isso diz sobre "existe fórmula": um Q irredutível com grupo S_4106 é o oposto do que acontece nos
dominós, onde o denominador se fatora em pedaços que vêm de um produto (Kasteleyn). Para o 5×L não há
fatoração do denominador que um produto desse tipo exigiria. Isso **não** prova que não existe outro
tipo de fórmula, só exclui a forma "produto de fatores pequenos".

Prior art: o 3×L já está na OEIS (A070030, Kotesovec), e a sequência do 5×L é a A175855.
Irredutibilidade e grupo de Galois de denominadores de matrizes de transferência são uma pergunta
natural. Não procuramos se alguém já fatorou o Q do 5×L, então **não reivindicamos novidade**;
`docs/prior-art.md` não trata disso.

Tempos: BM 2 a 5 min por primo em 1 núcleo, com a máquina carregada (cerca de 70 min para os 20).
Fatoração de um polinômio de grau 4106: cerca de 10 s. Referência de 200 polinômios: 34 min. Memória
abaixo de 200 MB em tudo.
