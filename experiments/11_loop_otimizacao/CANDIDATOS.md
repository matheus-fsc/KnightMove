# Fila de hipóteses

Status: `aberta | testando | aceita | rejeitada`. Cada item precisa de mecanismo e referência.

## H1: Quebra de simetria D₄ durante a busca (lex-leader) — aberta
- Mecanismo: percorrer só um representante por órbita (1.245 no 6×6) e gerar as imagens pelas 8
  simetrias. Corta ~8× da árvore.
- Cuidado: os 13 tours autossimétricos têm órbita menor que 8. A expansão tem que dar exatamente 9862.
- Referência: canonicalização D₄ já existente em `knight_tours_optimized`; lema de Burnside.

## H2: Contração de caminhos forçados — aberta
- Mecanismo: quando um vértice fica com grau-alvo atingido por arestas forçadas, a cadeia vira uma
  super-aresta. O grafo efetivo encolhe e a propagação fica mais barata.
- Referência: Kocay 1992; tese de Chalaturnyk 2008 (conferir as seções do algoritmo).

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

## H5: Ordem de arestas inspirada em Chalaturnyk 2008 — aberta
- Mecanismo: reproduzir a heurística de seleção da tese (Apêndice A) e comparar com MRV + f∞.
- Referência: tese, Apêndice A e Tabela 11.2.

## H6: DP de fronteira só para contar (baseline de contagem) — aberta
- Mecanismo: não enumera, só conta 9862 por estados de fronteira. Serve de piso de referência e de
  ponte para o 8×8/10×10. Registrar à parte: não compete com a enumeração no mesmo critério.
- Referência: Löbbing–Wegener 1996 (BDD); frontier-based search (Minato, ZDD/Graphillion).
