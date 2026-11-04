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
