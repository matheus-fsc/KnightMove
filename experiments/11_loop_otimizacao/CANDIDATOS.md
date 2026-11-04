# Fila de hipóteses

Status: `aberta | testando | aceita | rejeitada`. Cada item precisa de mecanismo e referência.

## H1: Quebra de simetria D₄ durante a busca (lex-leader) — rejeitada
- Mecanismo: percorrer só um representante por órbita (1.245 no 6×6) e gerar as imagens pelas 8
  simetrias. Corta ~8× da árvore.
- Cuidado: os 13 tours autossimétricos têm órbita menor que 8. A expansão tem que dar exatamente 9862.
- Referência: canonicalização D₄ já existente em `knight_tours_optimized`; lema de Burnside.
- Resultado (iteração 3): rejeitada pelo auditor, embora o harness tenha dado ATENDIDOS. No 6×6 os nós caíram
  83% e o tempo 52%, com 9862 exatos. A escala 8×8 (−89% nós/tour) vem quase toda da expansão em 8
  imagens, que custa zero nó. A escolha de `orbitas=3` não foi documentada. Ver JOURNAL.md e H1b.

## H2: Contração de caminhos forçados — aceita
- Mecanismo: quando um vértice fica com grau-alvo atingido por arestas forçadas, a cadeia vira uma
  super-aresta. O grafo efetivo encolhe e a propagação fica mais barata.
- Referência: Kocay 1992; tese de Chalaturnyk 2008 (conferir as seções do algoritmo).
- Resultado (iteração 6): aceita. A contração em si já existia no h4: a R2 desliga as arestas livres dos
  vértices de grau 2. O ganho vem da regra da super-aresta: a aresta livre entre as duas pontas de um
  caminho fixado é desligada na propagação. Nós 6×6 −34,4%, tempo −8,1%, nós/tour 8×8 −36,5%.
  Variante `h2_contracao_caminhos` (131b3a8) é o novo baseline. Ver JOURNAL.md.

## H3: Poda por 2-conexidade / vértice de corte — rejeitada
- Mecanismo: um grafo hamiltoniano é 2-conexo. Se o grafo das arestas ainda possíveis tiver um
  vértice de corte, o ramo morre. Checagem incremental ou a cada k decisões, para controlar o custo.
- Referência: condição necessária clássica (toughness ≥ 1); Chvátal 1973.
- Resultado (iteração 1): rejeitada. Nós +0,05%, tempo +31%. A poda quase nunca dispara depois de
  R2 + union-find (1 poda em ~19k checagens no 6×6). Ver JOURNAL.md.

## H4: Estado em bitset com desfazer por trail — aceita
- Mecanismo: 80 arestas cabem em 2 × uint64. Fixar, checar grau e propagar viram operações de máscara;
  o trail evita copiar o estado a cada nó. Ataca o custo por nó, não a contagem de nós.
- Referência: técnica padrão de solvers SAT/CP (trail do MiniSat).
- Resultado (iteração 2): aceita. Mesma árvore (nós idênticos por semente), tempo 6×6 mediana
  12,61 s → 3,01 s (−76%). Variante `h4_bitset_trail` é o novo baseline. Ver JOURNAL.md.

## H5: Ordem de arestas inspirada em Chalaturnyk 2008 — rejeitada
- Mecanismo: reproduzir a heurística de seleção da tese (Apêndice A) e comparar com MRV + f∞.
- Referência: tese, Apêndice A e Tabela 11.2.
- Resultado (iteração 5): rejeitada. A variante `h5_ordem_chalaturnyk` (9a2092f) usa âncora em grau
  decrescente (§6.2) e a primeira aresta livre (§6.1.1). Nós 6×6 +24,6%, tempo +4,7%, nós/tour 8×8 +3,6%.
  MRV + f∞ é mais forte que a ordem da tese no grafo do cavalo. Ver JOURNAL.md.

## H6: DP de fronteira só para contar (baseline de contagem) — aberta
- Mecanismo: não enumera, só conta 9862 por estados de fronteira. Serve de piso de referência e de
  ponte para o 8×8/10×10. Registrar à parte: não compete com a enumeração no mesmo critério.
- Referência: Löbbing–Wegener 1996 (BDD); frontier-based search (Minato, ZDD/Graphillion).

## H1b: H1 com medida de escala honesta — rejeitada
- Mecanismo: o mesmo de H1 (variante `h1_simetria_d4`, commit 115f78b), mas sem que a expansão infle a
  escala. Duas opções: (a) no modo amostral (K menor que o total) devolver só os representantes
  lex-leader, sem expandir, para que nós/tour no 8×8 meça a busca; ou (b) expandir, mas reportar no
  journal os nós por folha de busca e os tours por folha, ao lado do número do harness.
  Documentar a escolha de `orbitas` com varredura em sementes fora do benchmark.
- Referência: lex-leader (Crawford, Ginsberg, Luks, Roy 1996); lema de Burnside.
- Atenção: a opção (a) muda o comportamento conforme K, e o auditor deve julgar se isso é aceitável.
  A comparação no 6×6 continua valendo.
- Resultado (iteração 4): rejeitada pelo auditor (o harness deu ATENDIDOS). Variante `h1b_simetria_escala`,
  aa63e15. 6×6: −82% de nós e −65% de tempo, com 9862 exatos. 8×8: nós por folha −9%, mas a amostra
  K=4000 fica num único padrão de S e o lex não poda nada, então a escala não mede a quebra de simetria.
  Reabrir só com uma decisão do mantenedor sobre como medir escala para simetria (ver JOURNAL.md, iteração 4).

## H7: Candidatos do MRV em buckets de pontuação (mesma árvore do h2) — rejeitada
- Mecanismo: `_escolher` varre os V vértices a cada nó para calcular `s = 100·grau − disp`. Os candidatos
  têm `grau ∈ {0,1}` e `disp ∈ {2..8}`, então são no máximo 14 pontuações. Manter um bitmask de vértices
  por pontuação, atualizado em `_propagar`/`_desfazer` quando `grau` ou `disp` mudam; `_escolher` pega o
  bucket não vazio de maior `s` e extrai os candidatos em ordem crescente (`m & -m`), igual à lista atual.
  Mesmo `len(cand)` e mesmo sorteio → árvore e consumo do RNG idênticos ao h2. Só ataca custo por nó.
- Referência: Briggs, P.; Torczon, L. (1993), "An efficient representation for sparse sets", ACM LOPLAS
  2(1–4):59–69, DOI 10.1145/176454.176484; le Clément de Saint-Marcq, V.; Schaus, P.; Solnon, C.;
  Lecoutre, C. (2013), "Sparse-Sets for Domain Implementation", CP Workshop TRICS, HAL hal-01339250.
  Nenhuma das duas trata de MRV nem de buckets por bitmask: o uso aqui é adaptação de técnica padrão de CP.
- Verificador: PARCIAL (nome do primeiro autor de 2013 corrigido; adaptação declarada).
- Resultado (iteração 7): rejeitada. Variante `h7_buckets_mrv` (9394493): nós idênticos ao h2, tempo 6×6
  +35%. O `_escolher` do h2 é só ~5% do tempo; a manutenção dos buckets em `_propagar`/`_desfazer`
  (~70% do tempo) custa mais do que economiza. Ver JOURNAL.md.

## H8: Balanço bipartido de deficit por componente das arestas livres — aberta
- Mecanismo: o grafo do cavalo é bipartido. Com `def(v) = 2 − grau(v)` e F o subgrafo das arestas
  livres, cada componente de F precisa ter soma de deficit dos brancos = soma dos pretos; senão, poda.
  Se e é ponte de F, `x_e = D_W(S) − D_B(S)` do lado S, forçando 0/1 sem nó. Custo O(V+E) por checagem.
- Go/no-go obrigatório (lição de H3): instrumentar o h2 e só implementar se disparar em ≥ 5% dos nós.
- Referência: inspirada no teste de bipartição de Kocay, descrito em Chalaturnyk 2008, §9.2.1 (p. 68–69:
  "if a bipartition is found, c is set to the absolute value of the difference of the two sets found"),
  §9.2.2 (p. 69–70), §9.3.1–9.3.2 (p. 70–72); Kocay, W. (1992), Discrete Math. 101(1–3):171–188,
  DOI 10.1016/0012-365X(92)90601-B. Kocay usa a diferença de tamanho das classes no Gr inteiro, sem
  deficit e sem componentes: a versão por componente com deficit e a regra da ponte são generalização
  própria, não citação.
- Verificador: PARCIAL.

## H9: Filtragem GAC do 2-fator bipartido (fluxo + SCC) com kernel numba — aberta
- Mecanismo: o ciclo hamiltoniano é um 2-fator; no grafo bipartido isso é um b-emparelhamento W–B com
  `b(v) = def(v)` nas arestas livres. Manter o emparelhamento por caminhos aumentantes; sem
  b-emparelhamento perfeito → poda; SCC no residual desliga arestas fora de todo b-emparelhamento perfeito.
  Kernel (estado, trail, R2, `outro[]`, fluxo) em numba. Sugestão: primeiro o port numba sem filtragem
  (mesma árvore com buffer de sorteios pré-gerado), depois o filtro, para separar os ganhos.
  Medir a taxa de disparo fora do loop antes (networkx max-flow em cada nó do h2).
- Referência: Régin (1994), "A Filtering Algorithm for Constraints of Difference in CSPs", AAAI-94,
  p. 362–367; Régin (1996), "Generalized Arc Consistency for Global Cardinality Constraint", AAAI-96,
  p. 209–215; Kaya & Hooker (2006), "A Filter for the Circuit Constraint", CP 2006, LNCS 4204, p. 706–710,
  DOI 10.1007/11889205_55; Lam, Pitrou & Seibert (2015), "Numba: A LLVM-based Python JIT Compiler",
  LLVM-HPC '15, DOI 10.1145/2833157.2833162. Tutte (1952) só como contexto de f-fatores. A redução
  "2-fator → b-emparelhamento/gcc via Régin 1996" é adaptação própria.
- Verificador: PARCIAL.
