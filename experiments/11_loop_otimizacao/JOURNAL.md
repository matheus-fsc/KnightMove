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
- Iteração 1: ACEITO do agente revertido pelo loop (bench.sh h4_bitset_trail: CRITERIOS: NAO_ATENDIDOS (sem ganho de 5% em nós nem em tempo sem sobreposição)). Log: logs/verif_iter1_20261104_051924.txt
