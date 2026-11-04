# Journal do loop de otimização

## Iteração 1 — 2026-11-04 — H3: poda por 2-conexidade / vértice de corte
- Mecanismo: após cada `fix_and_propagate` OK que desativou alguma aresta, roda Tarjan (articulações,
  O(V+E), Python puro) no grafo das arestas ainda possíveis; desconexo ou com vértice de corte → poda.
  A checagem não conta nó.
- Referência: condição necessária de hamiltonicidade (2-conexidade, toughness ≥ 1 com |S| = 1); Chvátal 1973.
- Variante: `h3_biconexo` (`variantes/h3_biconexo.py`, parâmetro `periodo`; padrão 1), commit ver `git log` desta entrada
- Correção: 6×6 = 9862 (sementes: 0, 1, 2, 42), 8×8 válidos: sim (sementes 0–4, K=4000, 4000/4000 distintos)
- Nós 6×6: 155788 → 155866 (+0,05%)
- Tempo 6×6 mediana [mín, máx]: 12,219 [10,520, 12,420] s → 16,051 [14,740, 17,262] s (+31%)
- Nós/tour 8×8: 3,9447 → 3,9324 (−0,31%)
- Veredito: REJEITADO — a poda quase nunca dispara (6×6 seed 0: 1 poda em 19336 checagens; seed 1: 0;
  8×8 K=4000: 2 em 7939), porque R2 + union-find já elimina esses ramos antes; só sobra o custo do DFS.
- Comando: harness/bench.sh h3_biconexo (JSON: resultados/20261104_050601_h3_biconexo.json)
- Lição: não vale acelerar a checagem (numba/incremental): o número de nós não muda. Podas estruturais
  mais fortes que |S| = 1 (toughness com |S| ≥ 2) teriam de ser avaliadas por taxa de disparo antes de
  serem implementadas. Os +70 nós na seed 0 vêm da mudança no consumo do RNG do MRV, não de contagem errada.

## Iteração 2 — 2026-11-04 — H4: estado em bitset com desfazer por trail
- Mecanismo: arestas livres num int Python usado como bitset, máscara de arestas por vértice; R2 percorre
  bits com `m & -m` (mesma ordem crescente de `adj_edges`). O snapshot/restore de 7 arrays numpy por nó foi
  trocado por um trail (fixações e uniões empilhadas, desfeitas até a marca). Grau, disponíveis e union-find
  em listas Python; prioridades f∞ pré-calculadas e adjacências ordenadas de forma estável. Sem numba.
- Referência: trail de solvers SAT/CP (MiniSat, Eén & Sörensson 2003).
- Variante: `h4_bitset_trail` (`variantes/h4_bitset_trail.py`), commit 75ad568
- Correção: 6×6 = 9862 (sementes: 0, 1, 2, 42), 8×8 válidos: sim (sementes 0–4, K=4000, 4000/4000 distintos)
- Nós 6×6: 155788 → 155788 (0,00%; idênticos por semente: 38600/38902/39114/39172)
- Tempo 6×6 mediana [mín, máx]: 12,607 [12,458, 12,993] s → 3,011 [2,941, 3,142] s (−76,1%)
- Nós/tour 8×8: 3,9447 → 3,9447 (0,00%; nós por semente também idênticos)
- Referências verificadas: hipótese já estava na fila (não passou pelo verificador nesta iteração)
- Revisor externo: Kimi INDISPONIVEL (HTTP 410, modelo `moonshotai/kimi-k2-instruct` em fim de vida desde
  2026-05-12) / DeepSeek INDISPONIVEL (HTTP 404 no endpoint). Não muda o veredito; o servidor MCP
  `claude-agents` precisa trocar os dois modelos para o veto voltar a funcionar.
- Veredito: ACEITO — a árvore de busca é a mesma do core e o custo por nó caiu ~4×: critério (b) com
  intervalos [mín, máx] bem separados, escala 8×8 inalterada.
- Comando: harness/bench.sh h4_bitset_trail (JSON: resultados/20261104_051358_h4_bitset_trail.json)
- Lição: o gargalo do core era custo por nó (cópia de arrays numpy, acesso escalar a numpy), não a
  contagem. Próximas hipóteses de poda passam a ser medidas contra este motor ~4× mais rápido, o que
  torna podas com custo por nó ainda mais difíceis de pagar. Hipóteses de redução de nós (H1 simetria,
  H2 contração) devem ser implementadas sobre `h4_bitset_trail`, não sobre o core.
- Correção (fora do loop): a reversão da iteração 2 acima foi um bug do `loop.sh`, não da variante.
  A verificação usava como referência o `BASELINE.json` já atualizado pelo agente, comparando
  `h4_bitset_trail` com ela mesma (Δ = 0%). Commits 75ad568 e c326c3b restaurados por cherry-pick;
  o `loop.sh` passou a usar a referência do `BASELINE.json` de antes da iteração.
- Verificação independente (fora do loop, 2026-11-04): `BENCH_SEMENTES_6="860990 548699 278596 39366"
  BENCH_SEMENTES_8="652102 642133 666405 233495 675308" harness/bench.sh h4_bitset_trail --ref baseline`
  → CORRECAO: OK, CRITERIOS: ATENDIDOS. Nós idênticos ao core semente a semente (156724 = 156724),
  tempo 12,516 [12,468, 12,774] s → 3,040 [2,989, 3,117] s (−75,7%). JSON: resultados/20261104_052117_h4_bitset_trail.json
