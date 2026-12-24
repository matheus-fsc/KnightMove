# Razão passeios / 2-fatores, remedida com contagem exata e amostra uniforme

Data: 24/12/2026 (auditoria). Pergunta: a lei `r(n) ≈ 0,84·e^(−0,17n)` do
README da etapa 08 vale? Ela era ajuste em poucos `n` pequenos, com amostras
que não eram uniformes (e a tabela antiga tinha `r(10) ≈ 0,057 < r(12) ≈ 0,10`,
o que já era suspeito).

**Resposta: não.** A razão cai por **casa**, não por lado: em faixas `h×L` o
fator por casa converge para `0,9848` (h = 5) e `0,9843` (h = 6), e nos
quadrados o ajuste em `n²` é muito melhor que em `n`. A lei antiga erra por um
fator 2 já no 16×16.

## Método

- **Faixas, exato.** `r = N_passeios / N_2fatores`. `N_passeios` vem do
  contador do sorteador exato (`15_amostrador_exato/amostrador.c`).
  `N_2fatores` vem de `dp2f.cpp`, programação dinâmica de perfil escrita aqui
  (graus 0, 1, 2 das últimas `2R+2` casas). Conferida contra força bruta em 7
  tabuleiros pequenos e contra o valor antigo `r(6×6) = 0,272`
  (`N_2fatores(6×6) = 36.236`, `9862 / 36.236 = 0,27216`).
- **Quadrados, cadeia.** `cadeia2f.cpp`: cadeia de flips (4 e 6 ciclos
  alternados) sobre **2-fatores**, sem exigir ciclo único, o que dá a uniforme
  sobre 2-fatores se o grafo de flips for conexo (não provado). A fração de
  amostras com um ciclo só estima r. 4·10⁸ propostas, 2·10⁵ amostras, erro por
  20 lotes. **Validação contra os exatos:**

| tabuleiro | exato | cadeia | desvio |
|---|---|---|---|
| 6×6 | 0,27216 | 0,27331 ± 0,00092 | +1,3σ |
| 6×8 | 0,32282 | 0,32309 ± 0,00089 | +0,3σ |
| 5×10 | 0,32097 | 0,32087 ± 0,00114 | −0,1σ |
| 7×8 | 0,26652 | 0,26553 ± 0,00096 | −1,0σ |

## Resultados

### Faixas (exato, `razao_h5.json`, `razao_h6.json`)

| h | L | r | fator por casa entre L−2 (ou L−1) e L |
|---|---|---|---|
| 5 | 10 | 0,32097 | 0,9753 |
| 5 | 20 | 0,15658 | 0,98483 |
| 5 | 30 | 0,07289 | 0,98482 |
| 5 | 40 | 0,03393 | 0,98482 |
| 6 | 10 | 0,27280 | 0,98620 |
| 6 | 20 | 0,10621 | 0,98426 |
| 6 | 24 | 0,07260 | 0,98427 |
| 6 | 30 | 0,04103 | 0,98427 |

(`N_2fatores` é inteiro exato até `5×32` e `6×24`; acima disso, long double,
com erro relativo desprezível para r. `N_passeios` entra pelo `log N` do
amostrador.)

O fator por casa estabiliza em 5 dígitos a partir de `L ≈ 20`: `r(h×L) ≈
C_h · ρ_h^(hL)` com `ρ_5 = 0,98482` e `ρ_6 = 0,98427`, ou seja, uma queda de
~1,5 a 1,6% por casa. Nota: os pequenos não são monótonos (`5×6`: 0,0246;
`5×8`: 0,412), efeito de borda.

### Quadrados (cadeia, `cadeia2f.txt`)

| n | r | lei antiga `0,84·e^(−0,17n)` |
|---|---|---|
| 6 | 0,27216 (exato) | 0,3029 |
| 8 | 0,2335 ± 0,0011 | 0,2156 |
| 10 | 0,1574 ± 0,0006 | 0,1535 |
| 12 | 0,0925 ± 0,0007 | 0,1092 |
| 14 | 0,0527 ± 0,0004 | 0,0777 |
| 16 | 0,0287 ± 0,0003 | 0,0553 |

Uma segunda cadeia no 16×16 (semente 99) deu 0,02797 ± 0,00035, a 1,6σ da
primeira: as barras por lote podem estar um pouco subestimadas.

Ajustes por mínimos quadrados ponderados em `ln r` (`ajuste.py`):

| modelo | n = 6..16 | n = 8..16 |
|---|---|---|
| `a + b·n` | χ² = 6453 (4 gl) | χ² = 536 (3 gl) |
| `a + c·n²` | χ² = 1286 (4 gl), c = −0,0097 | χ² = 46 (3 gl), c = −0,0111 |
| `a + b·n + c·n²` | χ² = 295 (3 gl), c = −0,0161 | χ² = 38 (2 gl), c = −0,0099 |

Leitura: a lei exponencial em n é rejeitada com folga; o termo em `n²` domina,
como nas faixas. O coeficiente do ajuste completo em 6..16 (−0,0161) bate com
o `ln ρ` das faixas (−0,0153 a −0,0159). Nenhum modelo de 2 ou 3 parâmetros
fecha o χ² (as barras por lote podem estar subestimadas, e os `n` pequenos têm
efeito de borda forte), então os coeficientes são indicativos, não medidas
finais.

## Veredito

**A lei `r ≈ 0,84·e^(−0,17n)` é rebaixada a "ajuste em n ≤ 14 com amostras
não uniformes"** e não deve ser usada para extrapolar. Medido: queda por casa
de ~1,5% nas faixas (exato) e decaimento compatível com `e^(−c·n²)`,
`c ≈ 0,010 a 0,016`, nos quadrados até 16×16 (cadeia validada contra 4
exatos). Conjectura, não provado: `ln r(n) = −σ n² + O(n)` com `σ` igual ao
`−ln ρ` das faixas largas. O teorema de Mateti-Deo (a razão vai a zero) segue
valendo; o que muda é a velocidade.

## Arquivos

| arquivo | o que faz |
|---|---|
| `dp2f.cpp` | número exato de 2-fatores de `R×C` (inteiro até ~10³⁸; acima, long double) |
| `razao_faixas.py` | r exato em faixas, chamando o amostrador do 15 e o `dp2f` |
| `cadeia2f.cpp` | cadeia de flips sobre 2-fatores; estima r |
| `ajuste.py` | ajustes da tabela dos quadrados |
| `razao_h5.json`, `razao_h6.json`, `cadeia2f.txt` | saídas |

```sh
g++ -O2 -std=c++17 -o dp2f dp2f.cpp
g++ -O2 -march=native -std=c++17 -o cadeia2f cadeia2f.cpp
gcc -O3 -march=native -o amostrador ../../15_amostrador_exato/amostrador.c -lm
AMOSTRADOR=./amostrador DP2F=./dp2f python razao_faixas.py 6 6 30 1 > razao_h6.json
./cadeia2f 16 16 400000000 2000 20 7
```
