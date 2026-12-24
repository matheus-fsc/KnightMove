# 14 — Geometria do grafo de flips contra a do hipercubo (6×6)

**Pergunta.** Os 9862 tours fechados do 6×6 são vetores em {0,1}^80. A
distância de Hamming H e o XOR do hipercubo descrevem bem esse conjunto? Ou
ele tem geometria própria, a do **grafo de flips** (T ~ T ⊕ C, com C um
losango ou hexágono do grafo do cavalo)?

Tudo aqui é 6×6, sobre os 9862 tours (`tours_closed_6x6.npy`; a contagem 9862
é conferida no carregamento). Os ciclos são os **668 da cadeia de flips** (52
losangos + 616 hexágonos), o mesmo conjunto de
`KnightMove-cadeia/experiments/10_cadeia_flips`. Como a lista de tours está
completa, "T ⊕ C é tour" se decide por consulta a um dicionário, sem busca.

## Arquivos

| arquivo | o quê | exato? | tempo |
|---|---|---|---|
| `grafo_flips.py` | monta o grafo e guarda o cache `dados/grafo_flips_6x6.npz` | exato | 0,6 s |
| `m1_hamming_vs_flips.py` | H × d em **todos** os 48.624.591 pares (BFS de todas as fontes, Numba com 4 threads) | exato | 6 s |
| `m2_dimensao_cubo_local.py` | grau e dimensão do subcubo local de cada tour | exato | 1 s |
| `m3_espectro.py` | Laplaciano normalizado, cadeia de Metropolis, τ_int exato por gradiente conjugado | exato (precisão numérica) | 41 s |
| `m4_curvatura_ollivier.py` | Ollivier–Ricci (α = 1/2) em **todas** as 67.784 arestas (`--amostra K` para amostrar) | exato (LP por aresta) | 100 s |
| `dados/m*.json` | resultados | | |
| `dados/kappa_por_aresta.npy` | κ de cada aresta, na ordem de `ea, eb` do npz | | |

`m4` lê a matriz de distâncias `dados/dist_flips_6x6_int8.npy` (97 MB), que
`m1` gera. Ela foi apagada depois da execução para não ir parar no
repositório. Para reproduzir, rode `m1` antes de `m4`.

**Nada foi amostrado.** Todas as quatro medições cobrem o conjunto inteiro.
Os únicos números que são estimativa, e não medida, são as **cotas** de tempo
de mistura derivadas da lacuna espectral (cotas padrão, não valores).

## Grafo

| grafo | arestas | grau mín/méd/máx | componentes | diâmetro | raio | d médio |
|---|---|---|---|---|---|---|
| losangos + hexágonos | 67.784 | 2 / 13,75 / 24 | **1** | **10** | 8 | 5,56 |
| só hexágonos | 52.336 | 2 / 10,61 / 20 | 1 | **11** | 8 | 5,87 |
| só losangos | 15.448 | 0 / 3,13 / 8 | **1107** | — | — | — |

O grafo só de losangos é muito desconexo: 646 tours isolados, 184 pares, a
maior componente tem 3144 tours e a segunda 403 (há 8 dessas, uma órbita D₄).
Losangos sozinhos não fazem um sampler.

**Correção de registro.** `FLIP_GRAPH_RESULTS.md` (Fase 1) dá diâmetro 10
para o grafo só de hexágonos, mas aquele valor veio de *double sweep*, que é só
cota inferior. A BFS de todas as fontes dá **11**. Os hexágonos que tocam um
canto nunca flipam, porque as duas arestas do canto estão em todo tour; por
isso usar 616 ou 532 hexágonos dá o mesmo grafo, com o mesmo número de
arestas: 104.672 / 2 = 52.336, o que confere com a Fase 1. Somando os losangos,
o diâmetro cai para 10. O arquivo antigo não foi alterado.

## 1. Hamming × distância de flips (exato, 48,6 M pares)

Grafo com losangos e hexágonos (a versão só de hexágonos está entre parênteses):

| medida | valor |
|---|---|
| Pearson(H, d) | **0,821** (0,749) |
| Spearman(H, d) | **0,798** (0,723) |
| η² = fração da variância de d explicada pela melhor função de H | **0,676** (0,563) |
| d/H: média ± dp (CV) | 0,251 ± 0,036 (14 %) |
| pares com d = ⌈H/6⌉ (a cota trivial: um flip muda ≤ 6 arestas) | 9,5 % |
| folga média d − ⌈H/6⌉ / máxima | 1,52 / 6 |

Distribuição de d condicionada a H (seleção):

| H | pares | d médio ± dp | faixa de d |
|---|---|---|---|
| 4 | 15.448 | 1 | 1–1 (são exatamente os flips de losango) |
| 6 | 52.336 | 1 | 1–1 (são exatamente os flips de hexágono) |
| 8 | 118.658 | 2,31 ± 0,62 | **2–6** |
| 12 | 756.072 | 3,09 ± 0,79 | 2–8 |
| 22 | 8.588.592 | 5,54 ± 0,72 | 4–10 |
| 24 | 8.735.629 | 6,00 ± 0,71 | 4–9 |
| 30 | 1.695.200 | 7,30 ± 0,57 | 6–10 |
| 40 (máx.) | 18 | 10 | 10 |

**Leitura.** Em escala grande, H funciona como régua grosseira: d ≈ H/4,
com Pearson 0,82. Em escala pequena ela falha. Entre os pares a Hamming 8,
23 % estão a 3 flips ou mais e 16 estão a 6 flips. Para H fixo, d varia em
uma faixa de 4 a 6 flips. Um terço da variância de d (1 − η²) não pode ser
prevista por *nenhuma* função de H. Outro fato: o H máximo entre dois tours é
40, de 72 possíveis. O conjunto ocupa uma fatia fina do cubo.

## 2. Dimensão local de cubo (exato, todos os tours)

Dois flips C₁, C₂ de T são *compatíveis* quando os ciclos não têm vértice
comum e T ⊕ C₁ ⊕ C₂ é tour (com vértices disjuntos, os dois comutam).

| medida | valor |
|---|---|
| grau (flips válidos) | 2 / **13,75** / 24 |
| pares de flips com vértices disjuntos que comutam | 82,7 % (de 321.728) |
| **k_par** (maior conjunto dois a dois compatível) | 1: 24 · 2: 2342 · **3: 6920** · 4: 576 — média **2,82** |
| **k_cubo** (todos os 2^k XORs são tours: subcubo de verdade) | 1: 24 · 2: 2390 · **3: 6872** · 4: 576 — média **2,81** |
| k_par − k_cubo | 0 em 9814 tours, 1 em 48 |
| variante: só disjunção em arestas (vértice comum permitido) | média 3,57, máx. 5 |

**Leitura.** Em volta de cada tour existe um subcubo de dimensão **≈ 3**
(no máximo 4), contra um grau ≈ 14 e log₂ 9862 ≈ 13,3. O conjunto **não** é
localmente um cubo de dimensão alta. Ele é localmente um produto de poucos
fatores (2 a 4 flips independentes), e a maioria dos ~14 vizinhos interage
com os outros (compartilha vértices). Quase sempre "comutar dois a dois" já
garante o cubo inteiro (só 48 tours têm diferença).

## 3. Laplaciano e lacuna espectral (exato)

| medida | valor |
|---|---|
| λ₂ do Laplaciano normalizado | **0,04357** (seguintes: 0,0582; 0,0796 (duplo); 0,0991) |
| λ_max | 1,617 (não bipartido) |
| caminhada preguiçosa: lacuna = λ₂/2 | 0,0218 → **t_rel ≈ 46 passos** |
| cota t_mix(1/4) da preguiçosa | entre ~31 e ~574 passos (cotas padrão, não medida) |
| Cheeger: h ∈ [λ₂/2, √(2λ₂)] | [0,022; 0,295] |
| **cadeia de Metropolis real** (668 propostas, P = I − (D−A)/668): μ₂(D−A) | 0,596 |
| t_rel da cadeia | **1121 propostas** |
| τ_int máximo possível (2/lacuna − 1, atingido pelo vetor de Fiedler) | **2240 propostas** |
| τ_int exato das 72 indicadoras de aresta não constantes | 261 – **1055** (mediana 499) |
| τ_int exato de "Hamming até um tour fixo" | 777 |
| aceitação exata (grau médio / 668) | **2,06 %** |

**Comparação com a cadeia.** O τ_int do pior observável, 2240 propostas, e o
t_rel, 1121, batem com a ordem de grandeza observada na cadeia: amostras a
cada **2000 propostas** já dão TV igual ao i.i.d. em `valida_6x6.json`, com
aceitação de 2–4 %. A lentidão da cadeia em propostas é quase toda rejeição:
1121 propostas × 2,06 % ≈ **23 flips aceitos** por tempo de relaxação, cerca de
2× o diâmetro. Em flips aceitos o grafo mistura bem. O vetor de Fiedler
correlaciona no máximo 0,41 (em módulo) com uma aresta isolada, logo o modo
lento não é "uma aresta específica".

## 4. Curvatura de Ollivier–Ricci (exato, todas as 67.784 arestas, α = 1/2)

| conjunto | média | dp | mín | mediana | máx | fração < 0 | = 0 | > 0 |
|---|---|---|---|---|---|---|---|---|
| todas | **−0,121** | 0,146 | **−0,701** | −0,094 | 0,233 | **76,1 %** | 2,9 % | 20,9 % |
| losangos | −0,053 | 0,132 | −0,551 | −0,022 | 0,219 | 56,2 % | 3,7 % | 40,1 % |
| hexágonos | −0,140 | 0,144 | −0,701 | −0,117 | 0,233 | 82,0 % | 2,7 % | 15,3 % |

Histograma (largura 0,05, de −0,75 a 0,25): 8, 8, 64, 163, 326, 850, 1530,
2545, 3585, 4965, 5125, 6149, 7794, 9847, 10633 | 7720, 4712, 1304, 400, 56.

Triângulos por aresta: 2,17 em média. Corr(κ, nº de triângulos) = 0,49. Nas
12,6 % de arestas sem triângulo, κ médio = −0,25.

**Referência.** No hipercubo Q_k, com a mesma caminhada, κ = 1/k > 0 em toda
aresta. Um subcubo local de dimensão 3 teria κ = +1/3. O grafo de flips tem
curvatura **majoritariamente negativa**: localmente parece uma árvore ou um
espaço hiperbólico, com poucos ciclos curtos. Não parece um cubo. Isso **não**
gera gargalo global: a lacuna espectral é saudável e o diâmetro é 10. Curvatura
negativa com expansão boa é o que se espera de um expansor esparso. Ela só
impede usar a cota de Ollivier (t_mix ~ 1/κ), que exige κ > 0.

## Veredito

**O hipercubo não é uma boa régua para o conjunto de tours, exceto em escala
grosseira.**

1. **Escala grande: aceitável.** d ≈ H/4 (Pearson 0,82, Spearman 0,80). Saber
   H dá a ordem de grandeza da distância.
2. **Escala local: ruim.** Para H fixo, d varia 4 a 6 flips. Pares a Hamming
   8 chegam a estar a 6 flips. Um terço da variância de d não é função de H.
3. **Estrutura local: não é cubo.** O subcubo em volta de um tour tem
   dimensão ≈ 3 (máx. 4), contra grau ≈ 14. A curvatura de Ollivier é
   negativa em 76 % das arestas, enquanto todo cubo tem curvatura positiva.
4. **Geometria intrínseca sugerida.** Um **expansor esparso de curvatura
   negativa**: diâmetro 10 com grau 14 sobre 9862 vértices, λ₂ = 0,044,
   t_rel ≈ 46 passos da caminhada preguiçosa (≈ 23 flips aceitos na cadeia
   de Metropolis), localmente parecido com uma árvore, com só 2–4 direções
   independentes em cada ponto. O conjunto de tours é uma amostra fina do
   cubo, com H ≤ 40 de 72 possíveis, e sua métrica natural é a de flips, não
   a de Hamming.
5. **Consequência prática.** A lacuna espectral reproduz quantitativamente o
   τ_int da cadeia: pior caso exato de 2240 propostas, contra ~2000 observado.
   O custo da cadeia vem da **taxa de aceitação de 2 %**, não de gargalo
   geométrico. Para "andar com menos custo", o que ajuda é propor só flips
   válidos ou mais prováveis (aumentar a aceitação). Usar a geometria do
   hipercubo não ajuda.

## Limitações

- **Só o 6×6.** No 8×8 e acima não há lista completa de tours. As medidas 1, 3
  e 4 exigem o grafo inteiro. Não se sabe se d ≈ H/4, k ≈ 3 e κ < 0 valem em
  n maior. É plausível que a dimensão local cresça com a área (mais
  hexágonos disjuntos cabem), o que aproximaria a geometria local de um cubo.
- **Só ciclos de comprimento 4 e 6.** Com flips maiores (8-ciclos), o grafo
  fica mais denso, o diâmetro cai e a curvatura sobe. Os números dependem do
  conjunto de movimentos escolhido.
- **Ollivier com α = 1/2** é uma escolha. Outros α mudam a escala de κ, mas
  não o sinal típico, que aqui vem da falta de triângulos e quadrados.
- As **cotas** de t_mix são cotas, não medidas. Medidos exatamente são λ₂,
  t_rel e os τ_int.
- "Comutar" segue a definição pedida (vértices disjuntos + T ⊕ C₁ ⊕ C₂ tour).
  A variante relaxada (só arestas disjuntas) dá dimensão um pouco maior
  (média 3,57, máx. 5).
