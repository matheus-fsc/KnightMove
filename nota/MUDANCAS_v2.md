# Nota v2 (28/12/2026): o que mudou em relação à versão de 22/12

**Título novo:** *The Growth Constant of Closed Knight's Tours: Existence and Certified Bounds of 2.0986 and 3.1334*.

**Ordem final (v9.6 e v9.7, sugestão do orientador).** O artigo abre pela existência da constante. O texto abaixo usa as
letras antigas: **B é o Teorema 1** (existência), **A é o Teorema 2** (cota inferior) e **C é o Teorema 3** (cota superior);
o Corolário AB é o corolário que vem logo depois deles. A prova principal do Teorema 2 é agora a que usa o
Teorema 1, sem portas; a construção com portas e bloco composto ficou em seção própria, como segunda prova. Os números
de seções abaixo são os da ordem antiga. Os dois certificados grandes vão para o Zenodo
(doi:10.5281/zenodo.25726399). Nenhum número mudou.

**Conjectura c = e (v9.8, proposta pelo orientador).** Fecha a Discussão, declarada como especulativa. O texto diz que as
estimativas de campo médio (8/e), de Bethe (189/64) e a extrapolação de N(6), N(8), N(10) apontam para um valor maior.

**Resultados.** A nota passa a se organizar em três teoremas.

- **Teorema A (cota inferior):** limsup N(n)^{1/n²} ≥ 2,098698, sem condições. A cota vem de blocos
  7×L com L → ∞: o número de ciclos de um bloco é limitado por baixo por um certificado de
  Collatz-Wielandt para a matriz de transferência da faixa de altura 7, conferido em inteiros exatos
  nos 16.126.879 estados (μ = 32158956904/10⁶, e μ^{1/14} ≥ 2,098698). A colagem final é o teorema
  do Lean já existente. O lema da faixa com portas e o bloco composto são provas escritas, fora do Lean
  (Seção 6). Há uma segunda via, pelo Teorema B e sem portas, **formalizada em Lean 4 dado o certificado**
  (`teoremaA`, `KnightTour/TeoremaA/`; Seção 8). O certificado numérico continua fora do Lean.
- **Teorema B (existência do limite):** c = lim N(n)^{1/n²} (n par) existe e é igual a
  sup N(h×L)^{1/(hL)}. A prova usa as arestas de canto, que estão em todo passeio, e uma moldura de
  escadas que conecta todos os blocos (Lema 20, com as três observações que estavam implícitas agora
  escritas; Seção 7). A prova está **formalizada em Lean 4** (`teoremaB`, `KnightTour/TeoremaB/`), sem `sorry` nem
  `native_decide`, só com os três axiomas padrão. O que resta ao leitor é conferir o enunciado e as definições
  (`ENUNCIADO_TEOREMA_B.md`, `Sanidade.lean`).
- **Teorema C (cota superior):** 3,133317 com m = 9, sem alteração.
- Juntos: 2,098698 ≤ c ≤ 3,133317 (Corolário AB, que depende do Teorema B).
- 1,942605 (6×100) e 2,001846 (7×60) viraram Proposições 10 e 11, como etapas intermediárias.
  A antiga Conjectura 17 (existência do limite) saiu. A seção "What remains open" agora lista o valor
  de c e a taxa de convergência.
- **Cotas explícitas** (Seção 10): N(n) ≤ 3,133317^{n²} para todo n par ≥ 6, e N(n) ≥ 2,001846^{(n−42)(n−166)} para
  todo n par ≥ 180. Selo Computer-assisted: usam o Teorema C e D(7×60). Em Lean
  (`TeoremaB/Explicita.lean`): N(n) ≤ c^{n²}, com c o supremo do `teoremaB`, sem hipóteses (`cota_superior_sup`);
  e as duas cotas numéricas, dados c ≤ 3,133317 e o valor de D(7×60).

**Literatura.**

- Saíram as frases "não houve melhora desde 1997". Entrou a dissertação de mestrado de **Fuga Otsuka**
  (Yokohama National University, 2022, orientador K. Ozeki, em japonês, não publicada): blocos 6×6
  colados ao longo de árvores geradoras, B = 213613, liminf ≥ (e^{4G/π}·213613)^{1/36} ≈ 1,4524 para
  6 | n. Uma nota de rodapé registra que a forma explícita 0,0012824·n²·1,4524^{n²} supõe
  τ(i×i) ≥ e^{1,1662436 i²}, o que falha por um termo de borda de cerca de −1,8 i (conferido pelo
  teorema da matriz-árvore, `nota/conferencia_otsuka/arv.py`), sem mudar a constante. A ideia de colar
  pelas arestas de canto forçadas é creditada a ele. Há um agradecimento ao Prof. Kenta Ozeki.
- Trabalho paralelo na **grade quadrada** (grau 4, planar, números não comparáveis): Hernandez
  (Zenodo, v1 de 16/12 e v2 de 24/12) prova a existência do limite com a mesma ideia de arestas de
  canto e dá 1,4563 ≤ κ ≤ 1,4933 (v2). A nota explica por que o cavalo exige a moldura (alcance 2,
  grafo não planar, blocos alinhados nunca se fundem pelos cantos). Pulikkoonattu (arXiv:2612.33856)
  é citado pelo resumo: os arquivos servidos pelo arXiv são de outro artigo do mesmo autor, cujo Teorema 12
  também é citado (`nota/conferencia_pulikkoonattu/`).
- Nova busca (arXiv, Zenodo, web) em 28/12: nada novo sobre contagem assintótica de passeios do cavalo.
- O Exercício 210 do Knuth ficou de fora (a nota não trata de funções geradoras).

**Outros.** Data de 28/12/2026; "Code and data availability" aponta para o branch `nota-release-v2` (pacote enxuto), com
release `v2.0-nota` a publicar e o DOI geral do Zenodo; "Use of AI tools" atualizado (leitura da dissertação, provas dos
Teoremas A e B, revisão do Lema 20 feita por IA).
