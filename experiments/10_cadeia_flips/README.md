# 10 — Cadeia de flips em Numba: amostragem uniforme e contagem de N(n)

Continuação da fase anterior (handoff `knight-handoff.zip`, pasta `referencia/`):
a cadeia de Markov de flips sobre tours fechados (4-ciclos e hexágonos), que
antes rodava em Python puro a ~7×10⁵ propostas/s. Pergunta: dá para torná-la
100–1000× mais rápida e usar o ganho para contar N(8×8) com ±0,5–1% e estimar
N(10×10), que não tem valor exato publicado?

Máquina: i7-13620H (6P + 4E, 16 threads), Linux, Python 3.14.8, numba 0.67,
numba-cuda 0.30.4 (RTX 4060 Laptop, cc 8.9). Regressão: o 6×6 enumera 9862.

## Arquivos

| arquivo | o que faz |
|---|---|
| `cadeia_numba.py` | a cadeia: grafo e lista de ciclos, kernel `@njit` com cadeias em `prange`, RNG xoshiro256** por cadeia, checagem O(1) de "ciclo único", pesos de Metropolis |
| `valida_6x6.py` | Tarefa 1: checagem local × caminhada completa, velocidade, amostras × uniforme exata |
| `valida_fixacao_6x6.py` | valida a cadeia ponderada com arestas forçadas e proibidas contra a distribuição exata de K |
| `mistura.py` | τ_int e R-hat da cadeia livre (16 partidas) |
| `interp.py` | interpolação Z(λ) com produto de razões (versão da fase anterior, com escada fixa) |
| `interp2.py` | interpolação com WHAM, troca de réplicas opcional e bootstrap por blocos; aceita fixação (A proibidas, B forçadas) |
| `conta_z0.py`, `c/conta_z0.c`, `c/motor.h` | contagem EXATA de Z(0). Em Python (`core`) e em C (motor de `experiments/08_heuristicas/dnc_blocos/c2008/`, branch `experimento/dnc-blocos`), repartida em 16 processos |
| `escolhe_fixacao.py` | escolhe τ\* e a região S por bisseção até Z(0) ∈ [10⁵, 10⁷] |
| `combina.py`, `combina2.py` | combinação das rodadas (média ponderada em log N, χ², dispersão empírica) |
| `knuth10.py` | rodadas independentes do estimador de Knuth do repositório no 10×10 |
| `prior_art_proposto.md` | entradas propostas para `docs/prior-art.md` (rascunho para revisão) |
| `resultados/` | logs e JSON de todas as rodadas citadas aqui |

## 1. A cadeia em Numba (Tarefa 1)

**É a mesma cadeia da fase anterior.** São 668 ciclos no 6×6 (52 4-ciclos e
616 hexágonos), 2500 no 8×8, 5468 no 10×10 e 9572 no 12×12. A proposta é
simétrica, então a distribuição estacionária é uniforme.

**Uma mudança de implementação.** Cada cadeia guarda a ordem dos vértices
no tour. Um flip remove 2 ou 3 arestas disjuntas e parte o tour em 2 ou 3
arcos. O resultado é um ciclo só se, seguindo as arestas novas, a volta
visita todos os arcos. A checagem é O(1); só os flips aceitos (~2%) pagam a
reconstrução O(V). Ela foi conferida contra a caminhada completa em
**43.556 flips aplicáveis: 0 divergências**.

Também foi preciso evitar *false sharing*: o estado do RNG e os contadores
de cadeias vizinhas dividiam a mesma linha de cache. Com cópias locais, a
vazão com 16 threads foi de 4,4×10⁷ para 1,15×10⁸ propostas/s.

| n | 1 thread | 16 threads |
|---|---|---|
| 6 | 1,87×10⁷ | 1,15×10⁸ |
| 8 | 1,75×10⁷ | 1,16×10⁸ |
| 10 | 1,39×10⁷ | 1,07×10⁸ |
| 12 | 1,41×10⁷ | 8,8×10⁷ |

São **~160× a referência em Python** (7×10⁵/s em 2 núcleos). O ganho por
núcleo fica em ~20–25×, e o resto vem dos 16 threads. A escala com threads
é de 6–8×, o que é normal num processador híbrido com hyper-threading. Não
medi separadamente quanto do ganho vem da checagem O(1): só ~4% das
propostas chegam nela.

**Validação no 6×6 contra a uniforme exata sobre os 9862 tours**
(`resultados/valida_6x6.json`; amostras a cada 2000 propostas, 16 cadeias):

| | cadeia | i.i.d. ideal |
|---|---|---|
| TV com N = 10⁴ | 0,3717 | 0,3684 |
| TV com N = 10⁶ | 0,0397 | 0,0395 |
| classes (H+,V+) com N = 10⁶ | 0,3960 / 0,2367 / 0,2375 / 0,1298 | exato 0,3965 / 0,2369 / 0,2369 / 0,1298 |
| χ² das classes (3 gl) | 1,02 (10⁴), 2,52 (10⁶) | |
| erro máximo de marginal por aresta | 0,0095 (10⁴), 0,0008 (10⁶) | |

**Mistura no 10×10** (`mistura.py`, 16 cadeias de 5×10⁸ propostas a partir
de 16 tours distintos do solver): pior τ_int = **3,7×10³ propostas** e pior
R-hat = **1,0000**, medidos em #H+, #V+ e 10 arestas. Uma aresta de canto é
obrigatória e constante, por isso dá NaN. Aceitação de 2,05%.

**Isso é evidência empírica, não prova.** A conexidade do grafo de flips só
está verificada exaustivamente no 6×6. No 8×8 e no 10×10, **a ergodicidade
não está provada**.

## 2. N(8×8) por interpolação (Tarefa 2)

Z(λ) = Σ_τ λ^K(τ). Z(1) = N, e Z(0) é contado exatamente. A validação usa o
valor exato de McKay, 13.267.364.410.532.

**Z(0) = 336.276** (|A| = 16, do handoff) foi recontado de forma
independente: em Python (`core`), 69 s; em C, 0,1–0,2 s.

### 2a. Protocolo da fase anterior, mais rápido (`interp.py`)

São 23 degraus (λ = 0,8^k) × 2 cadeias, cada uma com 3×10⁸ propostas
(10× a referência por degrau). Cada rodada leva ~2 min, contra ~15 min da
referência em Python.

| semente | N | barra | desvio |
|---|---|---|---|
| 1 | 1,32326×10¹³ | ±0,78% | −0,34σ |
| 2 | 1,33885×10¹³ | ±0,78% | +1,16σ |
| 3 | 1,31177×10¹³ | ±0,85% | −1,34σ |
| 4 | 1,33532×10¹³ | ±0,95% | +0,68σ |
| **combinada** | **1,3272×10¹³** | **±0,42%** | **+0,09σ**, χ² = 3,71 / 3 gl (p = 0,29) |

**Negativo registrado.** Um piloto com 3×10⁷ propostas por cadeia deu
−2,85σ. Nos degraus de λ pequeno, τ_int(K) chega a **2,4×10⁴ propostas**
(15× o de λ = 1), e com esse orçamento os lotes das médias têm só ~12 τ. A
barra fica subestimada. Com 10× mais propostas, o desvio sumiu.

### 2b. WHAM e troca de réplicas (`interp2.py`), mesmo orçamento

Como tudo depende só de K, vale Z(λ) = Σ_K a_K λ^K, com a_K = número de
tours com K arestas em A. Todas as cadeias informam sobre todos os a_K. O
estimador é o de multi-histograma de Ferrenberg–Swendsen, que equivale ao
MBAR em estados discretos. O erro vem de bootstrap por blocos de tempo, igual
para os dois estimadores. São 4 rodadas por configuração:

| configuração | barra por rodada | dispersão real entre rodadas | combinada | desvio | χ² (3 gl) |
|---|---|---|---|---|---|
| sem PT, produto de razões | 0,81% | 0,85% | ±0,40% | −1,24σ | 3,40 |
| **sem PT, WHAM** | **0,57%** | 0,34% | **±0,28%** | +0,72σ | 1,29 |
| com PT, produto de razões | 0,81% | 1,07% | ±0,40% | −0,57σ | 4,63 |
| com PT, WHAM | 0,57% | 0,64% | ±0,28% | −1,41σ | 3,38 |

- **O WHAM funciona.** Com os mesmos dados, a barra cai 30%, o que equivale
  a ~2× menos propostas para o mesmo erro.
- **A troca de réplicas não ajuda (negativo).** As trocas são aceitas em
  81–91% das vezes, mas nem a barra nem a dispersão melhoram, e a vazão cai
  ~5%. Isso acontece porque as cadeias param a cada segmento de 5×10⁴
  propostas, e 46 cadeias em 16 threads desiguais desequilibram a carga. O
  τ alto dos λ pequenos parece vir da rejeição de Metropolis dentro de cada
  λ, não de configurações presas que uma troca resolveria.

### 2c. Fixação parcial de um tour de referência

Esta é a técnica usada no 10×10, testada antes no 8×8. Escolhe-se τ\* e uma
região S (as k primeiras casas). As arestas de τ\* em S são forçadas (B) e
as outras arestas de S são proibidas (A). Então K = |τ ∩ A| + |B − τ|, e
Z(0) é o número de tours que concordam com τ\* em S.

- **Validação exata no 6×6** (`valida_fixacao_6x6.py`): Z(0) em C = 27,
  igual ao exato. A TV de P_λ(K) contra a exata fica entre 0,002 e 0,005 em
  λ ∈ {1; 0,3; 0,05}, e o WHAM recupera 9800 de 9862 (−0,6%).
- **8×8** (k = 32, |S| = 64, Z(0) = 285.078; 15 degraus com r = 0,72, 2
  cadeias por degrau, 5×10⁸ propostas): **N = 1,3259×10¹³ ± 0,31%
  (−0,20σ)**, χ² = 5,69 / 3 gl (p = 0,13).
- **Ressalva.** A dispersão real (0,83%) é ~1,35× a barra por rodada
  (0,62%); no produto de razões, p = 0,04. Hipótese, não verificada: em λ
  pequeno a cadeia fica quase restrita ao subespaço que concorda com τ\*,
  que pode ser mal conectado por flips (o aviso da fase anterior sobre
  espaços restritos). Isso cria correlações lentas que o bootstrap por blocos
  não vê. **Por isso, a barra do 10×10 abaixo é a da dispersão entre
  rodadas independentes**, e não a de cada rodada.

## 3. N(10×10) (Tarefa 3)

**Escolha de A.** Só proibir arestas não basta. Com |A| = 70, a contagem de
Z(0) estourou 10 min, e com o máximo da ordem gulosa (108 arestas) o Z(0)
continuaria grande demais. Por isso usei a fixação parcial (2c), em duas
configurações **independentes**:

| | τ\* | região | \|S\| (\|A\|, \|B\|) | Z(0) exato |
|---|---|---|---|---|
| c1 | cadeia livre, semente 1 | 63 primeiras casas | 161 (104, 57) | **4.945.479** |
| c2 | cadeia livre, semente 2 | 65 últimas casas | 169 (110, 59) | **1.437.586** |

Os dois Z(0) foram contados em C (1–2 s) e **recontados com o `core` em
Python** (479 s e 145 s): batem exatamente. Também bate o caso k = 68 da c1
(149.463).

**Escada.** São 49 degraus (λ = 0,93^k, λ_min ≈ 0,029) × 2 cadeias × 3×10⁸
propostas, com WHAM e sem PT, ~5,5 min por rodada. A sobreposição dos
histogramas de K entre degraus vizinhos fica entre 0,78 e 0,99. Um piloto com
escada mais grossa (r = 0,85, sobreposição pior) deu o mesmo valor
(1,07×10²⁶), o que descarta artefato de escada grossa.

| configuração | rodadas (×10²⁶) | combinada | χ² (3 gl) |
|---|---|---|---|
| c1 | 1,0667 · 1,0574 · 1,0711 · 1,0789 | 1,0685 ± 0,51% | 1,84 (p = 0,61) |
| c2 | 1,0542 · 1,0778 · 1,0539 · 1,0796 | 1,0668 ± 0,58% | 4,08 (p = 0,25) |

- **c1 − c2 = +0,20% ± 0,79% (+0,26σ):** as duas configurações concordam.
- **Combinada, 8 rodadas:** χ² = 5,96 / 7 gl (p = 0,54). A barra pela
  dispersão entre rodadas é ±0,37% e coincide com a declarada (±0,38%).

> **N(10×10) = (1,068 ± 0,004) × 10²⁶**  (IC95 com t de 7 gl: ±0,9%),
> log₁₀ N = 26,029

### Comparação com o estimador de Knuth do repositório

`experiments/08_heuristicas/tour_count_estimator.py` registrava N(10) ≈
2,4×10²², com IC95 em log₁₀ de [20,75; 22,83]. Rodei 8 vezes, com M = 30.000
cada (`knuth10.py`):

| semente | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| log₁₀ N̂ | 21,32 | 22,27 | 22,18 | 22,49 | 23,29 | 21,69 | 22,98 | 21,80 |
| CV | 67 | 100 | 89 | 120 | 148 | 71 | 149 | 142 |

- **O nosso valor não está dentro da barra do Knuth,** nem de longe: fica 3
  a 5 décadas acima, e **nenhum dos 8 IC por bootstrap contém 26,03**.
- **O Knuth não é consistente consigo mesmo.** As rodadas variam 2 décadas,
  e os IC de rodadas diferentes nem se sobrepõem (s1 dá [20,88; 21,58] e
  s5 dá [21,89; 23,73]).
- **A interpolação é a mais consistente:** varia 0,8% entre rodadas, e o χ²
  confere com as barras.

A leitura é que o estimador de Knuth não tem viés na média, mas tem uma cauda
tão pesada que, com 10⁴–10⁵ amostras, a média amostral fica quase sempre
muito abaixo de N. Isso é consistente com a estimativa subir junto com o CV
(a rodada que "vê" mais cauda chega mais perto). O IC por bootstrap herda esse
problema, e o IC "normal" que o script imprime (log₁₀ ≈ 14,8) é a média dos
logs, não um intervalo para N. **A entrada "N(10) ≈ 2,4×10²²" do README da
etapa 08 deveria ser corrigida.**

**Plausibilidade (não é prova).** ln N cresce 0,75 por vértice de 6×6 para
8×8. O nosso valor dá 0,82 de 8×8 para 10×10, um aumento coerente com a fração
maior de vértices interiores. O de Knuth daria 0,59. Não encontrei valor
publicado do total para o 10×10. Há só a contagem de Marlow (1998) dos tours
com simetria de 90° (415.902), citada por Jelliss e por Knuth no pré-fascículo
8A, que não diz nada sobre o total. Uma página sem fonte fala em "> 10³⁰", e
eu a desconsiderei.

## 4. O que não foi feito

- **GPU (Tarefa 4, opcional).** O ambiente está pronto: `numba-cuda[cu13]`
  no venv, com kernel, `popc` em uint64 e xoroshiro por thread testados. Mas
  a cadeia não foi portada nem validada na GPU. Nenhum número deste README
  vem da GPU.
- **Conjectura do c no 8×8 (Tarefa 5, opcional).** Não foi feita.
- **Prova de ergodicidade no 8×8 e no 10×10.** Continua em aberto.

## Veredito

**Positivo, com as ressalvas abaixo.**

1. **Velocidade.** A cadeia em Numba roda a ~1,1×10⁸ propostas/s em 16
   threads, **~160× a referência**, e reproduz a uniforme exata no 6×6 (TV
   igual à do i.i.d. ideal com até 10⁶ amostras).
2. **N(8×8)** fica dentro do alvo de ±0,5–1% e a menos de 1σ do exato em
   todas as variantes: **1,3272×10¹³ ± 0,42%** (protocolo antigo),
   **1,3294×10¹³ ± 0,28%** (WHAM) e **1,3259×10¹³ ± 0,31%** (fixação).
3. **N(10×10) = (1,068 ± 0,004)×10²⁶.** Duas configurações independentes
   concordam, e os Z(0) foram verificados por dois contadores.
4. **O estimador de Knuth do repositório subestima o 10×10 em ~4000×,** e os
   intervalos dele não são confiáveis. É um resultado negativo sobre uma
   ferramenta que já estava no repositório.

**Negativos registrados:**
- a troca de réplicas não ajuda;
- o piloto curto deu −2,85σ por subestimar a barra;
- só proibir arestas não serve para contar o 10×10;
- com fixação, a barra por rodada fica ~1,35× otimista, por isso a barra
  final vem da dispersão entre rodadas.

**O que é prova e o que é evidência.**
- **Prova (contagem exata):** Z(0), com dois contadores concordando.
- **Evidência empírica:** todo o resto, que depende de a cadeia ser
  ergódica e misturar no tempo usado. Os diagnósticos (R-hat, χ² entre
  rodadas, concordância entre configurações e a validação exata no 6×6 e
  contra McKay no 8×8) são consistentes com isso, mas não provam.
