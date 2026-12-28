# KnightMove

Pesquisa sobre o **passeio do cavalo** (knight's tour): da tentativa de
otimizar o backtracking até a reformulação do problema no **espaço de ciclos
sobre GF(2)**, e daí para os invariantes topológicos que essa reformulação
expõe.

O repositório é o registro completo dessa investigação, incluindo os
resultados negativos, que são a maioria e são apresentados como tal.

**[Leia a wiki](https://github.com/matheus-fsc/KnightMove/wiki)** para a
narrativa completa, com a teoria por trás de cada etapa.
**[Abra o visualizador](https://matheus-fsc.github.io/knight-tour-visualizer/)**
para inspecionar o grafo, os 105 ciclos fundamentais e o XOR sobre GF(2)
direto no navegador.

---

## Como a ideia evoluiu

O projeto não começou como pesquisa em topologia combinatória. Começou como
inconformismo com a ideia de que um problema clássico NP-difícil se resolvesse
"só com backtracking". Cada caixa abaixo é uma etapa real, na ordem em que
aconteceu.

```mermaid
flowchart TD
    A["1. Backtracking ingenuo (C++)<br/>legacy/cpp, o inicio do projeto"]
    B["2. Podas, poda inversa, Warnsdorff<br/>paridade de cores do tabuleiro"]
    C["3. Simetria diedral D4<br/>espaco de busca reduzido ~8x"]
    D["4. Fixar inicio e fim<br/>amostrar o tabuleiro + podas contra dead ends"]
    E["5. DESCOBERTA: os loops<br/>na arvore de recursao, caminhos colidem"]
    F["6. Espaco de ciclos GF(2)<br/>o numero de loops e beta_1 = |E| - |V| + 1"]
    G["7. Z3 / SAT com clausulas XOR<br/>tours como XOR de ciclos fundamentais"]
    H["8. Backtracking + espaco de ciclos + union-find<br/>deteccao incremental de sub-ciclos"]
    I{"9. Revisao de literatura"}
    J["10. Tudo ja publicado<br/>Rubin 1974, Kocay 1992,<br/>Mateti-Deo 1976, Sheffield 2000"]
    K["11. PIVO: da algoritmica para<br/>a matematica computacional"]
    L["12. Invariante de deficit Q(n) = 3<br/>ciclos proibidos, tightness"]
    M["13. Topologias alternativas<br/>cilindro, toro, Klein, toro cisalhado"]
    N["14. Formalizacao em Lean 4"]
    O["15. Transferencia cross-domain<br/>TSP, pathfinding, proteinas"]
    P["16. Otimizacao do motor<br/>MRV, H2, H4; Chalaturnyk 2008 ainda 2,6x a frente"]
    Q["17. Cadeia de flips (MCMC)<br/>N(10x10) estimado a 0,28% do exato"]
    R["18. Constante de crescimento: primeiras cotas<br/>2,0018 a 3,1333 por colagem e matriz de transferencia"]
    S["19. Integrabilidade<br/>espectro caotico, sem evidencia"]
    T["20. Tightness para todo n par<br/>inducao n-6 para n por Mayer-Vietoris"]
    U["21. Geometria dos flips<br/>comutacao, camadas da obstrucao, codim 2"]
    V["22. Descricoes compactas<br/>sorteador exato, ordens de varredura, DAG minimo"]
    W["23. Teorema B: o limite c existe<br/>arestas de canto + moldura de escadas"]
    X["24. Teorema A: c >= 2,098698<br/>faixa de altura 7, certificado em inteiros"]
    Y["25. Lean 4: Teorema B sem hipoteses<br/>Teorema A dado o certificado"]
    Z["26. Nota v2<br/>2,098698 <= c <= 3,133317"]
    AA["27. Varreduras sao exponenciais<br/>cota inferior para OBDD, ZDD e matriz de transferencia"]
    AB["28. Funcoes geradoras das faixas<br/>denominador do 5xL generico, grau do 6xL"]
    AC["29. Ergodicidade por janelas<br/>evidencia positiva, sem prova"]
    AD["30. Reencaixe e patching<br/>resultados negativos"]

    A -->|dead ends dominam o custo| B
    B -->|ainda exponencial| C
    C --> D
    D -->|arvore desenhada a mao| E
    E --> F
    F --> G
    F --> H
    G -->|~25x mais lento que H| H
    H --> I
    I --> J
    J -->|sem avanco algoritmico possivel| K
    K --> L
    K --> M
    K --> N
    K --> O
    H -->|ainda prior art| P
    K --> Q
    K --> R
    R -->|matriz de transferencia| S
    L --> T
    Q -->|flips sao a navegacao| U
    T --> U
    R -->|blocos maiores?| V
    R -->|falta a existencia do limite| W
    R -->|blocos de comprimento infinito| X
    W --> Y
    X --> Y
    N -->|colagem ja em Lean| Y
    R -->|cota superior| Z
    Y --> Z
    V --> AA
    V --> AB
    U --> AC
    U --> AD
```

**Onde cada etapa mora no repositório**

| etapa | diretório |
|---|---|
| 1 | `legacy/cpp/` (no GitHub; origem do projeto) |
| 2 | `experiments/01_backtracking/` |
| 3 | `experiments/02_simetria_d4/` |
| 4 | `experiments/03_amostragem/` |
| 5-6 | `experiments/04_espaco_ciclos/` |
| 7 | `experiments/05_solvers_xor/` |
| 8 | `solvers/incremental_subtour/`, `solvers/knight_tours_optimized/` |
| 9-10 | `docs/prior-art.md` |
| 12 | `experiments/06_invariante_Q/` |
| 13 | `experiments/07_topologia/` |
| 14 | `formalization/lean/` |
| 15 | `experiments/09_cross_domain/` |
| 16 | `experiments/08_heuristicas/` (MRV, DnC em C) no branch `experimento/dnc-blocos`; `experiments/11_loop_otimizacao/` no branch `loop/otimizacao` |
| 17 | `experiments/10_cadeia_flips/` no branch `experimento/cadeia-flips-numba` |
| 18 | `experiments/11_cota_colagem/`, `experiments/12_cota_superior/` nos branches `nota-colagem` e `nota-release` |
| 19 | `experiments/13_integrabilidade/` no branch `integrabilidade` |
| 20 | `experiments/06_invariante_Q/tightness_inducao/` no branch `experimento/dnc-blocos` |
| 21 | `experiments/14_geometria_flips/`, `experiments/17_camadas_obstrucao/` no branch `experimento/dnc-blocos` |
| 22 | `experiments/15_amostrador_exato/`, `16_ordem_varredura/`, `18_dag_reduzido/` no branch `experimento/dnc-blocos` |
| 23 | `experiments/22_limite_moldura/` no branch `nota-release-v2` |
| 24 | `experiments/26_cota_faixas/` no branch `nota-release-v2` |
| 25 | `formalization/lean/KnightTour/TeoremaB/` e `TeoremaA/` no branch `nota-release-v2` |
| 26 | `nota/` no branch `nota-release-v2` |
| 27 | `experiments/20_cota_inferior_obdd/` no branch `experimento/dnc-blocos` |
| 28 | `experiments/21_kaggle_7xL_e_PQ/`, `23_fatoracao_PQ/`, `28_grau_6xL/` no branch `experimento/dnc-blocos` |
| 29 | `experiments/24_janela_ergodicidade/` no branch `experimento/dnc-blocos` |
| 30 | `experiments/19_reencaixe/`, `27_patching/` no branch `experimento/dnc-blocos` |

As etapas 16 a 30 ainda não foram mescladas na `main`. O número da etapa não é o
número da pasta: a numeração das pastas
segue a ordem das ideias, e o número 11 aparece em dois branches com
experimentos diferentes (`11_loop_otimizacao` e `11_cota_colagem`).

---

## O que é original e o que não é

Isso importa mais do que a lista de resultados. A auditoria completa, com
citações e trechos dos originais, está em `docs/prior-art.md`.

**Já existia na literatura** (redescoberto de forma independente aqui):

- o **algoritmo inteiro**: backtracking em variáveis-aresta + propagação de
  grau 2 + union-find de segmentos é o *multi-path method* de Rubin (1974),
  Christofides (1975) e Kocay (1992);
- o **XOR de ciclos**: é o *circuit vector space method* de Welch (1966) e
  Mateti-Deo (1976), e o **resultado negativo também já era teorema em 1976**:
  a razão tours/2-fatores tende a zero, logo enumerar por uniões de circuitos
  é desperdício assintótico;
- o **enquadramento**: `Ham(n) ⊆ Z_1` e seu deficit são o *Hamilton space*
  `C_n(G)` e sua codimensão; é área ativa (Heinig 2013, Hou-Yin 2025,
  Hefetz-Krivelevich 2025, Christoph-Nenadov-Petrova 2024);
- **`deficit > 0`**: Heinig observou que `delta(G) >= 3` é necessário para
  Hamilton-generation, e o cavalo tem cantos de grau 2. A *existência* da
  obstrução não é descoberta deste projeto;
- **tours em superfícies**: Watkins (2004), Forrest-Teehan (2015),
  Forrest-Lague (2024) já classificam tours por classe de homotopia no toro,
  cilindro, Möbius e Klein;
- flips por face = *Z-transformation*, Sheffield (2000); DPLL(XOR) é padrão.

**Contribuição própria, até onde a revisão alcançou:**

- o **valor exato** `deficit = 3` (não apenas `> 0`) e sua **constância em `n`**:
  o colapso `4 -> 3` via o núcleo do funcional soma é onde está a matemática;
- a **localidade**: `Q(G_T \ S) = 3 <=> W_corners ⊆ S`, `Q = max(0, k_deg2 - 1)`;
- a **conexidade do bulk** para `n >= 6` (indução `n -> n+2`);
- **tightness** provada por certificados auditados em 7 tabuleiros, incluindo o `6×8` **sem conhecer o conjunto de tours**;
- a formalização em **Lean 4** de `Q(n)=3` e `Q(n,m)=3`, sem `sorry`;
- **equidistribuição** por classe de homologia nas superfícies: a literatura
  responde *existência*, estas medições respondem *distribuição*, que é
  estritamente mais forte;
- a documentação sistemática dos **resultados negativos** e o diagnóstico de
  que conectividade não é linear sobre `F_2^E`;
- **a constante de crescimento existe**: `c = lim N(n)^(1/n^2)`, `n` par, é
  igual a `sup N(h×L)^(1/(hL))`. Provado em Lean 4, sem hipóteses (`teoremaB`);
- **cotas para a constante de crescimento**: `2,098698 <= c <= 3,133317`, com
  certificados conferidos em inteiros. A cota inferior está em Lean dado o
  certificado (`teoremaA`); a superior está fora do Lean. Melhoram 1,3535 (Kyek,
  Parberry e Wegener, 1997), 1,4524 (Otsuka, dissertação de mestrado,
  Yokohama, 2022, para `6 | n`) e 3,5671 (Feder e Subi, cota geral);
- **tightness para todo `n` par `>= 6`** por indução `n-6 -> n` (colagem com
  um L de blocos fixos e Mayer-Vietoris sobre `F_2`). Prova escrita, com as
  partes finitas verificadas por computador; **aguarda revisão humana e Lean**;
- **codimensão exatamente 2 dos losangos** em todo tabuleiro com os dois lados
  `>= 5`: o invariante é `(#H+, #V+) mod 2`, a paridade das arestas de
  inclinação `+1/2` e `+2`. Mesma ressalva: sem revisão externa.

A originalidade das quatro últimas ainda não foi checada a fundo contra a
literatura de Hamilton space e de matrizes de transferência.

**Reposicionamento.** A literatura de Hamilton space opera no regime denso /
pseudoaleatório, onde o deficit tipicamente é zero. O grafo do cavalo é
esparso (`|E| ≈ 4|V|`, grau mínimo 2). Lido assim, o resultado é *o primeiro
exemplo estruturado de deficit positivo, exato e constante numa família
esparsa natural, determinado por geometria local*, complementar à literatura,
não concorrente.

---

## Resultados principais

| tema | resultado | onde |
|---|---|---|
| solver mais rápido | backtracking + espaço de ciclos + union-find incremental: ~25x sobre Z3 no 10×10; custo por tour constante em `n ∈ {6..14}` | `solvers/incremental_subtour/` |
| teorema do deficit | `Q(n) = 3` provado para `n >= 6`; verificado em `n = 8` (rank 102) e `n = 12` (rank 294) | `experiments/06_invariante_Q/deficit_theorem/` |
| localidade de Q | `Q(G_T \ S) = 3 <=> W_corners ⊆ S`; `Q = max(0, k_deg2 - 1)` | `experiments/06_invariante_Q/Q_locality_theorem.py` |
| tightness | provada por certificados auditados, sem amostragem, em `n ∈ {6,8,10,12,14}` e nos retângulos `6×7`, `6×8`. Para todo `n` par `>= 6`, por indução (aguarda revisão) | `experiments/06_invariante_Q/tightness_witnesses/`; `tightness_inducao/` no branch `experimento/dnc-blocos` |
| pipeline GF(2) 10×10 | `V=100, E=288, beta_1=189`, rank 186, 8 arestas obrigatórias | `experiments/04_espaco_ciclos/board_10x10/` |
| ciclos proibidos | 3 ciclos proibidos no 6×6; detector dual mínimo de 2 termos | `experiments/04_espaco_ciclos/forbidden_cycles_6x6/` |
| topologia | plano `Q=3`, cilindro `Q=0`, toro `Q=0`. O deficit nulo no toro é corolário de Alspach-Locke-Witte (1990): o cavalo toroidal é um grafo de Cayley, e é a **transitividade por vértices** que mata o deficit, não a topologia | `experiments/07_topologia/` |
| Lean 4 | `Q(n)=3` e `Q(n,m)=3` formalizados sem `sorry`; Teorema B, e Teorema A dado o certificado, no branch `nota-release-v2` | `formalization/lean/` |
| estimador de contagem | o estimador de Knuth deu `N(10) ≈ 2.4e22`, **errado por 4 ordens de grandeza**. A cadeia de flips estimou `(1,068 ± 0,004)e26`, 0,28% abaixo do valor exato `1,071e26` citado da OEIS A001230 | `experiments/08_heuristicas/tour_count_estimator.py`; `10_cadeia_flips/` |
| existência do limite | `c = lim N(n)^(1/n^2)` sobre `n` par existe e é `sup N(h×L)^(1/(hL))`; provado em Lean, sem hipóteses | `22_limite_moldura/`, `KnightTour/TeoremaB/` (branch `nota-release-v2`) |
| constante de crescimento | `2,098698 <= c <= 3,133317`; inferior pela faixa de altura 7 (certificado inteiro em 16.126.879 estados), superior por matriz de transferência certificada (`m = 9`) | `26_cota_faixas/`, `12_cota_superior/` (branch `nota-release-v2`) |
| cotas para todo `n` | `N(n) <= 3,133317^(n^2)` para `n` par `>= 6`; `N(n) >= 2,001846^((n-42)(n-166))` para `n` par `>= 180` | `nota/` (branch `nota-release-v2`) |
| descrições por varredura | todo OBDD, ZDD ou matriz de transferência em ordem fixa tem tamanho exponencial na largura; prova escrita, sem revisão externa | `20_cota_inferior_obdd/` |
| invariante dos losangos | os 4-ciclos geram exatamente os ciclos com `(#H+, #V+) = (0,0)`; losangos e hexágonos geram todo o espaço de ciclos (lados `>= 5`) | `17_camadas_obstrucao/prova_codim2/` |
| comutação de flips | como XOR sempre comutam; o que falha é a conexidade, decidida por cruzamento na ordem do tour e orientação (critério exato em 643.456 pares do 6×6) | `14_geometria_flips/` |
| sorteador exato | tours exatamente uniformes em faixas `h×L` (`6×40` em 5 min); `8×8` não cabe | `15_amostrador_exato/` |
| divide-and-conquer | catálogo de blocos 6×6 universal; 18×18 em 0.01s contra timeout de 60s do backtracking | `experiments/08_heuristicas/dnc_*.py` |

### Resultados negativos (documentados de propósito)

| hipótese | veredito | onde |
|---|---|---|
| cláusulas XOR aceleram o Z3 | speedup ≈ 1.00x | `experiments/05_solvers_xor/xor_clauses_benchmark/` |
| tabela de fase local `f∞` acelera a busca | speedup constante ~1.0; o ganho real vem da pressão de vértice | `experiments/08_heuristicas/local_phase_heuristic/` |
| LUT de patch XOR resgata sub-tours | taxa de resgate 0% em 16k casos | `experiments/08_heuristicas/investigate_patch.py` |
| XOR de ciclos enumera caminhos s→t | cobre 0,0086% dos caminhos no 6×6 | `experiments/09_cross_domain/path_decomposition_experiment/` |
| XOR em GF(2) ajuda em TSP / pathfinding | ~15% pior que 2-opt; falha dominante é desconexão (90,8%) | `experiments/09_cross_domain/tsp_cycle_space/`, `.../pathfinding_xor_experiment/` |
| método se aplica a sítios ativos de proteínas | inviável: soluções são k-cliques, não subgrafos pares (0 de 17.367 XORs válidos) | `experiments/09_cross_domain/protein_study/` |
| o motor em C supera a literatura | não: a reconstrução do código de Chalaturnyk (2008) segue ~2,6x mais rápida | `experiments/08_heuristicas/` (branch `experimento/dnc-blocos`) |
| propor só flips válidos acelera a cadeia | 3 a 12x **mais lento** por amostra independente: a validade de flips distantes muda quando eles se cruzam na ordem do tour | `10_cadeia_flips/VALIDOS.md` |
| a matriz de transferência é integrável | espectro caótico, sem evidência de integrabilidade | `13_integrabilidade/` (branch `integrabilidade`) |
| o DAG mínimo comprime o conjunto de tours | só ~1,7x menor que a fronteira bruta; cada linha a mais multiplica o tamanho por 17 a 34 | `18_dag_reduzido/` |
| uma ordem de varredura melhor viabiliza `8×L` | ganho constante de ~0,76x; `8×L` continua precisando de 50 a 100 GB | `16_ordem_varredura/` |
| losangos e hexágonos conectam todos os tours | falso em geral: no `5×6` nenhum flip de ciclo simples, de qualquer tamanho, liga as 2 componentes; `3×16` e `3×20` exigem ciclos de 8 | `17_camadas_obstrucao/` |
| reamostrar uma janela inteira mistura mais rápido que flips | 20 a 150x **mais lento** na melhor janela | `19_reencaixe/` (branch `experimento/dnc-blocos`) |
| o denominador da função geradora do `5×L` tem estrutura | genérico: fatora como um polinômio aleatório nos 20 primos testados | `23_fatoracao_PQ/` (branch `experimento/dnc-blocos`) |

O fio condutor dos negativos: **conectividade é a obstrução global**, e ela
não é capturada pelo espaço de ciclos sobre GF(2).

---

## Estrutura do repositório

```
KnightMove/
├── core/                  engines reutilizáveis (plano, toro, cilindro, Klein, cisalhado, D&C)
├── solvers/               solvers de produção: union-find incremental, otimizado, matriz de transferência
├── experiments/
│   ├── 01_backtracking/   primeiras engines, destruição de loops, correlações
│   ├── 02_simetria_d4/    redução por simetria diedral
│   ├── 03_amostragem/     amostragem massiva 8×8 (Fase A/B) e 10×10 (Fase C)
│   ├── 04_espaco_ciclos/  pipeline GF(2), exclusões de ordem superior, ciclos proibidos
│   ├── 05_solvers_xor/    Z3, AllSAT, cláusulas XOR, Yen vs XOR
│   ├── 06_invariante_Q/   teorema do deficit, localidade de Q, tightness, busca residual
│   ├── 07_topologia/      toro, cilindro, Klein, toro cisalhado, winding numbers
│   ├── 08_heuristicas/    fase local f∞, martingale, razão tours/2-fatores, D&C, estimador
│   ├── 09_cross_domain/   TSP, pathfinding, decomposição de caminhos, proteínas
│   │                      (as pastas abaixo ainda vivem em outros branches)
│   ├── 10_cadeia_flips/   cadeia de flips em Numba, N(8), N(10), flips válidos
│   ├── 11_cota_colagem/   cota inferior por colagem de blocos exatos
│   ├── 11_loop_otimizacao/ variantes do motor avaliadas por auditor (H2, H4, H7)
│   ├── 12_cota_superior/  cota superior certificada por matriz de transferência
│   ├── 13_integrabilidade/ testes de integrabilidade do modelo de laços
│   ├── 14_geometria_flips/ geometria do grafo de flips e comutação
│   ├── 15_amostrador_exato/ sorteio exatamente uniforme em faixas h×L
│   ├── 16_ordem_varredura/ ordens de arestas para a busca de fronteira
│   ├── 17_camadas_obstrucao/ invariante dos losangos, camadas, codim 2
│   ├── 18_dag_reduzido/   tamanho mínimo do DAG de fronteira
│   ├── 19_reencaixe/      reamostragem por janela (negativo)
│   ├── 20_cota_inferior_obdd/ varreduras são exponenciais na largura
│   ├── 21_kaggle_7xL_e_PQ/ DAG do 7×L e função geradora das faixas
│   ├── 22_limite_moldura/ Teorema B: existência do limite
│   ├── 23_fatoracao_PQ/   fatoração do denominador do 5×L
│   ├── 24_janela_ergodicidade/ conexidade dos flips por janelas
│   ├── 26_cota_faixas/    Teorema A: certificado da faixa de altura 7
│   ├── 27_patching/       2-fator aleatório + fusão por flips
│   └── 28_grau_6xL/       grau do denominador do 6×L
├── benchmarks/            comparações entre solvers
├── formalization/lean/    formalização em Lean 4
├── viz/                   geração de figuras e árvores de backtracking
├── data/                  resultados agregados + archives/ (amostras brutas, Git LFS)
├── docs/                  história, prior art, prompts de agente, relatórios, fonte da wiki
└── tests/                 testes de regressão
```

Cada diretório tem seu próprio `README.md` com o contexto específico.

---

## Começando

```bash
python -m venv venv && ./venv/bin/pip install -e ".[fast,analysis]"

# teste de regressão rápido: deve encontrar exatamente 9862 tours no 6x6
./venv/bin/python benchmarks/benchmark_exhaustive_6x6.py

# solver de referência
./venv/bin/python -m solvers.knight_tours_optimized.benchmark
```

Scripts em `experiments/` e `benchmarks/` que precisam das engines de `core/`
carregam um bootstrap de 5 linhas no topo do arquivo, que localiza a raiz do
repositório e insere `core/` no `sys.path`. Isso significa que podem ser
executados de qualquer diretório, sem `PYTHONPATH`.

## Dados

`data/archives/` guarda as amostras brutas das Fases A/B/C (2,4 GB de JSON
comprimidos para 66 MB) via **Git LFS**. `data/raw/` não é versionado: contém
saídas regeneráveis, incluindo o catálogo de destruição de 352 MB (regenerável
por `experiments/01_backtracking/cavalo_loop_destruicao_6x6.py`).

## Projetos relacionados

| projeto | o que é |
|---|---|
| **[Wiki do KnightMove](https://github.com/matheus-fsc/KnightMove/wiki)** | a narrativa completa em formato de leitura: história, teoria GF(2), invariante Q, topologia, resultados negativos e prior art |
| **[Visualizador (site)](https://matheus-fsc.github.io/knight-tour-visualizer/)** | roda no navegador, sem instalar nada: grafo 8×8, árvore geradora BFS, os 105 ciclos fundamentais animados, órbitas D4 e XOR sobre GF(2) |
| **[knight-tour-visualizer (código)](https://github.com/matheus-fsc/knight-tour-visualizer)** | o fonte do visualizador |

### Páginas da wiki

| página | assunto |
|---|---|
| [Historia](https://github.com/matheus-fsc/KnightMove/wiki/Historia) | as 15 etapas, e por que o projeto mudou de rumo no meio |
| [Teoria-GF2](https://github.com/matheus-fsc/KnightMove/wiki/Teoria-GF2) | o que são os loops e por que eles são o espaço de ciclos |
| [Invariante-Q](https://github.com/matheus-fsc/KnightMove/wiki/Invariante-Q) | o deficit `Q(n) = 3`, sua localidade e sua prova |
| [Algoritmo](https://github.com/matheus-fsc/KnightMove/wiki/Algoritmo) | backtracking + espaço de ciclos + union-find incremental |
| [Topologia](https://github.com/matheus-fsc/KnightMove/wiki/Topologia) | cilindro, toro, Klein, e a hierarquia de `Q` |
| [Benchmarks](https://github.com/matheus-fsc/KnightMove/wiki/Benchmarks) | comparações entre solvers, com baselines honestos |
| [Estimativas](https://github.com/matheus-fsc/KnightMove/wiki/Estimativas) | estimador de Knuth, `N(10)`, `N(12)`, divide-and-conquer |
| [Formalizacao-Lean](https://github.com/matheus-fsc/KnightMove/wiki/Formalizacao-Lean) | os teoremas em Lean 4, e o que eles não estabelecem |
| [Paper-Status](https://github.com/matheus-fsc/KnightMove/wiki/Paper-Status) | o que o paper corrente reivindica, com os selos |
| [Prior-Art](https://github.com/matheus-fsc/KnightMove/wiki/Prior-Art) | o que já existia na literatura |
| [Resultados-Negativos](https://github.com/matheus-fsc/KnightMove/wiki/Resultados-Negativos) | o que foi testado e não funcionou, e por quê |
| [Guia-do-Codigo](https://github.com/matheus-fsc/KnightMove/wiki/Guia-do-Codigo) | mapa do repositório |

## Estado atual

O paper corrente é `knight_tour_tightness` v5 (15/08/2026), e não fica neste
repositório, ver `docs/paper-status.md` para o que ele reivindica e
`docs/prior-art.md` para o que é e o que não é contribuição.

Há também uma nota sobre a constante de crescimento, com certificados e
formalização em Lean, no branch `nota-release-v2`. A versão anterior é o release
`v1.2-nota` ([doi:10.5281/zenodo.25537997](https://doi.org/10.5281/zenodo.25537997)).

Em aberto, em ordem de importância:

1. **Revisão da tightness geral**: a indução `n-6 -> n` fecha a antiga
   conjectura de geração por hexágonos, mas ainda precisa de revisão humana e
   de Lean. A codimensão 2 dos losangos é a candidata mais curta para começar
   a formalização.
2. **O valor de `c`**: fechar o intervalo `[2,098698, 3,133317]`. A altura 8 na
   cota inferior e `m = 10` na superior pedem mais memória do que usamos.
3. **Taxa de convergência** de `N(n)^(1/n^2)` para `c`. A sequência nunca passa
   de `c`; falta limitar a distância.
4. **Ergodicidade da cadeia de flips em `n×n`**: vale em todos os tabuleiros
   medidos menos `5×6`. É a pergunta estrutural mais difícil que sobra.
5. **O que governa o limiar**: `5×6` e `5×8` têm estrutura de cantos idêntica
   e deficit 27 e 9. A obstrução some ao alongar o tabuleiro, o que descarta
   explicação por gadget local. O fenômeno está delimitado, não entendido.
6. **A ponte Lean ↔ objeto combinatório**: a cadeia formalizada é a
   *equivalência*, não a tightness. Ver `docs/wiki-md/Formalizacao-Lean.md`.

Comentários e referências são muito bem-vindos via issues.

## Licença

MIT. Ver [LICENSE](LICENSE).
