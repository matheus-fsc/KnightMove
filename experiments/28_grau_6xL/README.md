# 28: grau do denominador de Σ N(6×L) x^L

Σ_L N(h×L) x^L = P(x)/Q(x). O exp. 21 mediu Q para h = 3 (grau 21 em x²) e h = 5 (4106 em x²). Quanto dá h = 6?

**Resposta: ordem k = 118 653 e grau de Q = 118 652, em x, iguais nos 4 primos.** Que a ordem é ≥ 118 653 é
rigoroso (assistido por computador). A igualdade é **conjectura**.

## O que é rigoroso e o que não é

- **Teorema (assistido por computador): a ordem da recorrência de N(6×L) é ≥ 118 653.** A complexidade linear de
  um prefixo mód p nunca passa da ordem sobre Q. Vale dado que os termos estão certos (ver Controles).
- **Ordem não é grau de Q.** Ordem = max(gr Q, gr P + 1) = gr Q + (nº de termos transientes). No Q medido há 1
  transiente (gr P = gr Q = 118 652), igual ao 5×L (8213 contra 8212). O prefixo sozinho não limita o número de
  transientes, então "gr Q = 118 652" é medição, não teorema.
- **Conjectura:** ordem = 118 653. Apoio: 4 primos concordam, k não muda do termo 237 304 ao 240 000, e a
  recorrência também vale nos 51 termos que o BM não leu.
- **Para certificar mód p**, o teto útil não é 788 mil: é o número de órbitas vivas, 253 760, porque a matriz
  reduzida já gera a sequência. Bastam 507 520 termos (cerca de 3 h no total, retomando de `ck.bin`). Isso provaria k mód cada
  um dos 4 primos. Sobre Q ainda faltaria excluir que os 4 primos dividam os menores de Hankel. **Ainda não foi
  feito:** o kernel da extensão está pronto em `kaggle_ext/` (`gera_notebook.py ext`).

## Método

1. **Varredura (`onda.c`).** Estados do `tmE.c`. As colunas virtuais −2 e −1 entram saturadas, então o passo é o
   mesmo em toda coluna: a matriz é montada uma vez, em camadas esparsas, e N(6×L) é o peso do estado "tudo
   saturado, ciclo fechado" após L colunas. Os 4 primos (os 4 primeiros de `primos.txt`, < 2^62) vão juntos.
2. **Simetria.** As arestas são decididas em pares {e, reflexão de e}. Toda camada é invariante pela reflexão das
   linhas, e guarda-se uma órbita por classe. A redução é exata, e `SIM=0` a desliga.
3. **BM incremental (`bm62.c`).** Atualiza k a cada 1000 termos. Para quando, nos 4 primos, k está parado há
   ≥ 2000 termos e há ≥ 2k + 2000 termos.
4. **Kaggle.** Kernel privado `matheusfsc/knight-grau-6xl`, versão 1, com controles e medida de tempo antes da
   rodada. Termos gravados a cada coluna; checkpoint a cada 1000.

## Controles

| controle | resultado |
|---|---|
| 3×L, mesmo programa, SIM = 0 e 1 | ordem 45, grau 42 em x = **21 em x²**, 4 primos |
| 5×L, mesmo programa, SIM = 0 e 1 | ordem 8213, grau 8212 em x = **4106 em x²**, 4 primos; coef. de x² = −590, como no exp. 21 |
| 6×L contra o `tmE.c` (PMOD) | L = 1..40, todas iguais nos 4 primos (`controles/`) |
| 6×L contra a OEIS A175881 | 19 de 19 termos |
| 6×L, SIM = 0 contra SIM = 1 | 300 termos iguais nos 4 primos |
| sessão cortada e retomada | termos idênticos (ensaio local) |
| Q·A por multiplicação de polinômios (FLINT, sem o BM) | zero do índice k ao 240 050, 4 primos |

## Resultados

| | 6×L |
|---|---|
| estados de fronteira alcançáveis | 788 223 (396 381 órbitas) |
| estados vivos (chegam ao fim) | 503 939 (253 760 órbitas) |
| nós / arestas por coluna, com simetria | 3 565 704 / 6 599 527 |
| tempo por coluna (Kaggle, 4 vCPU Xeon 2,2 GHz) | 0,0214 s |
| colunas calculadas; tempo total | 240 050; 1,44 h |
| **k por primo** | **118 653** nos 4 |
| último termo em que k mudou | 237 304 nos 4 |
| termos usados pelo BM; folga sobre 2k | 240 000; 2694 |
| grau de Q; grau de P | 118 652; 118 652 |
| maior autovalor (iteração em double) | 64,0819785002; quadrado 4106,49997 (exp. 26: 4106,49996) |

- **Coeficientes.** Q = 1 − 99x + 846x² + 141355x³ − 5849541x⁴ + 259370590x⁵ − … Os 9 primeiros, centrados, são os
  mesmos inteiros nos 4 primos.
- **Autovalor.** λ₆ vem da matriz em ponto flutuante, não das raízes de Q, que só conhecemos mód p. Como λ₆ é a
  taxa de crescimento de N(6×L), 1/λ₆ é a menor raiz de Q.

### Crescimento com h

Para h ímpar Q só tem potências pares de x; para h = 6 não (59 326 coeficientes ímpares não nulos, e
mdc(Q(x), Q(−x)) = 1). A comparação justa é na mesma variável, **x**:

| h | ordem k (cota inferior rigorosa) | grau de Q em x (medição) | razão por linha (grau) | vivos / grau | fronteira red (exp. 18, soma das paridades) / grau |
|---|---|---|---|---|---|
| 3 | 45 | 42 | | 3,8 | 3,3 |
| 5 | 8 213 | 8 212 | 13,98 (√195,5; duas linhas) | 5,1 | 4,9 |
| 6 | **118 653** | **118 652** | **14,45** | 4,2 | 4,2 (497 579) |

No 3×L a ordem e o grau são exatos (exp. 21, em inteiros).

A razão k₆/k₅ em x é 118 653 / 8 213 = **14,45**, contra ~14 previstos. Dividir 118 652 por 4106 daria 28,9, mas
isso mistura x com x². O chute "dezenas de milhares" ficou baixo por esse mesmo fator 2.

### Extra: fatores pequenos de Q mód p

Q é livre de quadrados mód os 4 primos e coprimo com P. A fatoração completa em grau 118 652 foi estimada em horas
por primo e não foi feita. Contamos só os fatores irredutíveis de grau 1, 2 e 3:

| primo | grau 1 | grau 2 | grau 3 |
|---|---|---|---|
| …847 | 2 | 1 | 0 |
| …817 | 1 | 1 | 0 |
| …787 | 0 | 0 | 0 |
| …761 | 0 | 0 | 0 |
| média de um polinômio aleatório | 1 | 1/2 | 1/3 |

Compatível com genérico, sem sinal de muitos fatores pequenos. É evidência **fraca**: 4 primos e graus ≤ 3 não
excluem uma quebra em poucos fatores grandes. O teste equivalente ao do exp. 23 não foi feito.

## Prior art

Não procuramos se este grau já foi publicado e não reivindicamos novidade. Matriz de transferência, quociente por
simetria e Berlekamp-Massey são clássicos.

## Arquivos

| arquivo | o que é |
|---|---|
| `onda.c`, `bm62.c` | varredura e BM incremental |
| `roda_kaggle.py`, `gera_notebook.py`, `kaggle/` | runner, gerador e notebook enviado |
| `confere.py`, `controles/` | conferência com o `tmE.c` e a OEIS |
| `analisa_Q.py` | Q·A = P, mdc's e fatores pequenos (python-flint) |
| `resultados/` | logs do Kaggle, `lambda6.txt`, `analise_Q.jsonl`, SHA-256 dos dados brutos |
| `dados_brutos/` | **não versionado** (38 MB): `termos.txt`, `ck.bin`, `Q.{0..3}.txt` |

```sh
gcc -O3 -march=native -fopenmp -o onda onda.c -lm && gcc -O3 -march=native -fopenmp -o bm62 bm62.c
export PRIMOS=$(head -4 primos.txt | paste -sd,)
./onda 6 240050 termos.txt ck.bin && ./bm62 termos.txt Q 0
./onda 6 -120 lambda6.txt                      # maior autovalor
python analisa_Q.py termos.txt Q.0.txt 0 3
```

## Veredito

**Medição positiva; nenhuma compressão.** A faixa 6×L tem ordem ≥ 118 653 (rigoroso) e, por conjectura, exatamente
isso, com 118 652 "ondas". O fator por linha, 14,45, repete os ~14 de 3 para 5: com três alturas, o grau segue
crescendo exponencialmente, a uma fração quase constante (1/3 a 1/5) da largura do DAG mínimo.
