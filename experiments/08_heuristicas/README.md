# 08. Heurísticas, estimativas e divide-and-conquer

## Fase local f∞, resultado negativo

A frequência de uso de cada aresta estabiliza por anel de distância à borda
quando `n` cresce (`L=1 ≈ 0.19`, `L=2 ≈ 0.20`, `L=3 ≈ 0.30`, `L=4 ≈ 0.25`). A
tabela teórica de 6 valores fixos substitui a amostragem e é 623x mais rápida
de montar.

**Mas:** o benchmark honesto (`benchmark_finf.py`) refuta a hipótese de que ela
acelera a busca. O speedup é constante ~1,0 em `n ∈ {6..16}`, com outliers
catastróficos para `n >= 12`. O ganho real vinha da pressão de vértice, não de
f∞.

## Martingale

`H_MART` forte (custo i.i.d. constante por nó) **refutada**: spread de 28%,
chi-quadrado rejeita homogeneidade. A versão fraca se sustenta: `mu_min >=
0.173` (Wilson 95%), logo `E[nós/tour] <= 5.79`. Variância linear.

## Razão tours / 2-fatores

`r(n)` vai a zero, o que refuta a leitura de que "o deficit 3 explica a
conectividade". **Correção de 24/12/2026:** a lei `r ≈ 0.84 · e^(-0.17n)` é só
um ajuste em `n ≤ 14` com amostras não uniformes. Remedido em
`razao_2fatores/` (exato em faixas, cadeia sobre 2-fatores validada nos
quadrados): a queda é por casa, ~1,5% (fator 0,9848 em h = 5 e 0,9843 em
h = 6), e nos quadrados `r` = 0,272, 0,234, 0,157, 0,092, 0,053, 0,029 para
`n` = 6 a 16, compatível com `e^(−c·n²)`, `c ≈ 0,01` a `0,016`.

> Versão anterior: "`r(n)` decai exponencialmente: 0,272 em `n=6` para 0,10 em
> `n=12`, com ajuste `r ≈ 0.84 · e^(-0.17n)`. Isso refuta a leitura de que "o
> deficit 3 explica a conectividade", `log2(1/r)` cresce de 1,88 para 3,31."

## Divide-and-conquer

Catálogo de 25,6k caminhos em blocos 6×6, universal (serve para 12×12 e
18×18). Teorema de suficiência local (compatibilidade local implica
hamiltonicidade global) confirmado em 1639 ensaios. 18×18 em 0,01s contra
timeout de 60s do backtracking direto. Filtro direcional remove 42% das
rejeições.

## Estimador de contagem

Estimador de Knuth (`tour_count_estimator.py`): `n=6` e `n=8` batem o ground
truth e a literatura dentro do intervalo de confiança. **Em `n = 10` e
`n = 12` ele erra feio (correção de 24/12/2026):** o exato é
`N(10) = 1,071 × 10^26` (OEIS A001230), 4 ordens de grandeza acima do que ele
dava. Com a cauda pesada da árvore, a média amostral fica quase sempre muito
abaixo de N, e rodadas independentes discordam em 2 décadas
(`10_cadeia_flips/`, branch `experimento/cadeia-flips-numba`). Para o 12×12 não
há valor exato; a auditoria externa informou ~3,7 × 10^42 por integração
termodinâmica, cálculo não versionado nem conferido aqui.

> Versão anterior (incorreta): "`N(10) ≈ 2.4e22` (`log10` em
> `[20.75, 22.83]`), `N(12) ≈ 1.3e33`. Coeficiente de variação ~150 em
> `n=10`."

## Patch LUT

`investigate_patch.py`: a corretude do lema XOR pré-computado está OK (9862 de
9862), mas a taxa de resgate de sub-tours é **0%** em 16k casos. O union-find
incremental funde componentes cedo demais para o patch disparar.

## MRV (fail-first) na pressão de vértice

`mrv/`: trocar o desempate da pressão de "maior folga" para "menor folga"
(MRV clássico, parente de Warnsdorff) reduz as fixações do 6×6 exaustivo em
25%, aumenta a vazão no 10×10 em 16–41% e baixa os timeouts do 18×18 de 5/50
para 1/50. Não elimina a fragilidade (cauda de 8 s no 24×24) e não ajuda no
motor da Tabela 9 com f uniforme. A LUT da híbrida é **mais frágil** que a
tabela f∞ a partir do 10×10, com ou sem MRV.
