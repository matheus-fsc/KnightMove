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

## Iteração 3 — 2026-11-04 — H1: quebra de simetria D₄ (lex-leader) durante a busca
- Mecanismo: depois da propagação inicial, S = as 3 órbitas D₄ de arestas não decididas mais próximas
  dos cantos (parâmetro `orbitas`, padrão 3). Uma fase de ramificação sobre S, cujos nós são contados,
  poda todo prefixo cujo padrão 0/1 em S já é lexicograficamente menor que alguma das 8 imagens. Com S
  decidido, roda a busca de h4 sem mudança. Cada tour encontrado é expandido nas 8 imagens, deduplicadas
  como ciclo não direcionado (cobre os 13 autossimétricos). Completude: para todo tour T, a imagem g*·T
  de padrão máximo é lex-leader e não é podada.
- Referência: lema de Burnside / lex-leader (Crawford et al. 1996). A canonicalização "já existente em
  `knight_tours_optimized`" citada na fila não existe em `core/`; as 8 simetrias foram escritas do zero.
- Variante: `h1_simetria_d4` (`variantes/h1_simetria_d4.py`, sobre h4_bitset_trail), commit 115f78b
- Correção: 6×6 = 9862 (sementes: 0, 1, 2, 42), 8×8 válidos: sim (sementes 0–4, K=4000, distintos)
- Nós 6×6: 155788 → 26318 (−83,1%; por semente 6590/6580/6582/6566)
- Tempo 6×6 mediana [mín, máx]: 2,911 [2,886, 2,945] s → 1,410 [1,400, 1,414] s (−51,6%)
- Nós/tour 8×8: 3,9447 → 0,4377 (−88,9%)
- Referências verificadas: hipótese já estava na fila (não passou pelo verificador)
- Revisor independente: não chamado (auditor rejeitou)
- Veredito: REJEITADO — o harness deu `CRITERIOS: ATENDIDOS`, mas o auditor rejeitou. O critério de
  escala do 8×8 foi cumprido quase todo pela expansão (cada folha rende até 8 tours a custo zero de nó),
  e não pela busca. Pela estimativa do auditor, os nós por folha no 8×8 ficam em ~3,5, perto dos 3,94
  da referência. Além disso, a escolha de `orbitas=3` não foi documentada com a varredura feita, e a
  amostra 8×8 passa a vir de ~500 órbitas inteiras em vez de 4000 tours independentes.
- Comando: harness/bench.sh h1_simetria_d4 (JSON: resultados/20261104_053738_h1_simetria_d4.json)
- Lição: no 6×6 exaustivo o ganho é real (−83% de nós, −52% de tempo, contagem exata). O que falta é
  uma medida honesta de escala. Ver H1b em CANDIDATOS.md: (1) reportar nós por folha de busca e tours
  por folha separados no 8×8, ou não expandir no modo amostral; (2) documentar a escolha de `orbitas`
  com varredura em sementes fora do benchmark (o implementador usou 5, 7, 9, 13: 1 órbita → 18930 nós,
  2 → 6774, 3 → 6560, 4–12 → 6560–6656); (3) passar pela confirmação com sementes sorteadas.
  Com o mesmo número de nós, a expansão + checagem lex-leader deixa a variante mais lenta que h4
  (0 órbitas: 1,61 s contra 0,90 s).

## Iteração 4 — 2026-11-04 — H1b: H1 com medida de escala honesta
- Mecanismo: o mesmo lex-leader D₄ da H1 sobre h4_bitset_trail, com S = as 3 órbitas de arestas dos
  vizinhos de canto na borda, D₄·(0,1), escolhidas por argumento estrutural: grau 3 e ação livre de D₄.
  A expansão em 8 imagens foi mantida no caminho do harness, que é a opção (b) da H1b. A expansão ficou
  mais barata (a sequência de vértices sai permutada uma vez por folha). Foi acrescentada
  `resolver_instrumentado(..., expandir=False)` para medir nós por folha de busca.
- Referência: lex-leader (Crawford, Ginsberg, Luks, Roy 1996); lema de Burnside.
- Variante: `h1b_simetria_escala` (`variantes/h1b_simetria_escala.py`), commit aa63e15
- Correção: 6×6 = 9862 (sementes: 0, 1, 2, 42), 8×8 válidos: sim (sementes 0–4, K=4000, distintos)
- Nós 6×6: 155788 → 27422 (−82,4%; por semente 6828/6846/6874/6874)
- Tempo 6×6 mediana [mín, máx]: 2,422 [2,400, 2,481] s → 0,845 [0,841, 0,857] s (−65,1%)
- Nós/tour 8×8: 3,9447 → 0,4377 no harness, inflado pela expansão. Em nós por folha, com
  `expandir=False`: 3,9447 → 3,5891 (−9,0%), por semente 3,59/3,67/3,54/3,49/3,66. A semente 4
  piora 6,6%.
- Referências verificadas: hipótese já estava na fila (não passou pelo verificador)
- Revisor independente: não chamado (auditor rejeitou)
- Veredito: REJEITADO. O harness deu `CRITERIOS: ATENDIDOS` e não há regressão medida, mas falta
  evidência de escala. Nas 5 sementes do 8×8 as 4000 folhas têm um único padrão em S, o lex poda 0
  folhas e a fase S gasta 16 nós. A busca amostral não sai do primeiro sub-ramo de S, então os −9% vêm
  de qual sub-ramo foi amostrado, não da quebra de simetria. O número do harness segue inflado por
  construção.
- Comando: harness/bench.sh h1b_simetria_escala (JSON: resultados/20261104_062419_h1b_simetria_escala.json)
- Lição: no 8×8 amostral (K=4000), a quebra de simetria em DFS é inócua: todas as K folhas caem num só
  padrão de S. O ganho de H1 é exaustivo (6×6: −82% de nós, −65% de tempo) e o critério de escala, do
  jeito que está, não consegue medi-lo de forma honesta. Para reabrir, precisa de: (1) amostra 8×8 que
  atravesse vários padrões de S (reiniciar por padrão, ou sortear o padrão), com o número de padrões e
  de folhas rejeitadas reportado; (2) decidir com o mantenedor se o modo amostral pode devolver só
  representantes (opção (a)), porque isso muda o comportamento conforme K; (3) justificar 3 contra 4
  órbitas: com 4, a varredura fora do benchmark deu 26312 nós contra 27018. É uma decisão de critério,
  não de implementação, e o loop não deve tentar H1 de novo sem ela.

## Iteração 5 — 2026-11-04 — H5: ordem de ramificação de Chalaturnyk 2008
- Mecanismo: em h4_bitset_trail, só a seleção de ramificação foi trocada (`_escolher`). A âncora vem de
  uma lista fixa de vértices em grau decrescente no grafo original, como na tese, §6.2 "Vertex Selection",
  p. 49–50, que é o padrão dela (coluna t_desc da Tabela 11.2). A âncora é mantida até atingir grau 2.
  Ramifica na primeira aresta livre da adjacência da âncora, ordenada por rótulo (§6.1.1, p. 41; §11.1,
  p. 85), com valor "incluir" antes de "excluir" (Apêndice A.3). Empate de grau desempatado por rótulo
  crescente, porque a tese não especifica. A regra é determinística e ignora a semente.
- Referência: Chalaturnyk 2008, §6.1.1, §6.2, Apêndice A.3, Tabela 11.2.
- Variante: `h5_ordem_chalaturnyk` (`variantes/h5_ordem_chalaturnyk.py`), commit 9a2092f
- Correção: 6×6 = 9862 (sementes: 0, 1, 2, 42), 8×8 válidos: sim
- Nós 6×6: 155788 → 194160 (+24,6%; 48540 em cada semente)
- Tempo 6×6 mediana [mín, máx]: 2,418 [2,406, 2,497] s → 2,533 [2,520, 2,560] s (+4,7%)
- Nós/tour 8×8: 3,9447 → 4,0875 (+3,6%)
- Referências verificadas: hipótese já estava na fila (não passou pelo verificador). O auditor também
  não conferiu as páginas citadas.
- Revisor independente: não chamado (auditor rejeitou)
- Veredito: REJEITADO — a ordem estática por grau com âncora persistente gera uma árvore maior que
  MRV + f∞. Piora nós (+24,6%), tempo (+4,7%) e escala 8×8 (+3,6%, acima do limite de 2%).
- Comando: harness/bench.sh h5_ordem_chalaturnyk (JSON: resultados/20261104_063730_h5_ordem_chalaturnyk.json)
- Lição: o resultado não contradiz a tese. Na Tabela 11.2, a ordem fixa por grau ganha da ordem dinâmica
  por maior grau (t_max, Kocay 1992), não de uma regra MRV com desempate f∞. No grafo do cavalo, que é
  quase regular (graus 2–8), a ordem por grau decrescente começa pelo centro do tabuleiro, enquanto o MRV
  começa pelos cantos, que são os pontos de restrição. A variante `ordem='asc'` (t_asc) não foi medida,
  para não escolher olhando o benchmark. Uma heurística de seleção nova precisa vencer MRV + f∞, não a
  ordem do Kocay.

## Iteração 6 — 2026-11-04 — H2: contração de caminhos forçados (super-aresta)
- Mecanismo: sobre h4_bitset_trail, o union-find foi trocado por um mapa de pontas `outro[]` (cada ponta
  de caminho fixado aponta para a outra), desfeito pelo trail. A regra nova: quando um caminho é criado ou
  estendido, a aresta livre entre as suas duas pontas é desligada na propagação, sem contar nó, a menos que
  o caminho já tenha V−1 arestas. No h4 essa aresta ficava livre até alguém fixá-la em 1. Enquanto isso,
  inflava a disponibilidade das pontas, atrasava a R2 e podia ser escolhida para ramificar, gastando um nó
  só para descobrir o subciclo. A "contração" no sentido de grafo reduzido já existia no h4, porque a R2
  desliga as arestas livres de vértices de grau 2. Com `simples=False` (controle: só a troca do union-find,
  sem a regra) os nós são idênticos aos do h4, segundo o implementador; o revisor não reconfirmou.
- Referência: Chalaturnyk 2008, §3.4 (p. 14–17), §3.5.1 (p. 18–20), §6.1.1 (p. 36–42); Kocay 1992 via
  tese. Citações não conferidas pelo verificador-referencias, porque a hipótese já estava na fila.
- Variante: `h2_contracao_caminhos` (`variantes/h2_contracao_caminhos.py`, sobre h4), commit 131b3a8
- Correção: 6×6 = 9862 (sementes: 0, 1, 2, 42), 8×8 válidos: sim (sementes 0–4, K=4000, 4000/4000 distintos)
- Nós 6×6: 155788 → 102266 (−34,4%; por semente 25438/25610/25600/25618)
- Tempo 6×6 mediana [mín, máx]: 2,914 [2,911, 2,933] s → 2,677 [2,672, 2,697] s (−8,1%, sem sobreposição)
- Nós/tour 8×8: 3,9447 → 2,5030 (−36,5%; as 5 sementes melhoram)
- Referências verificadas: hipótese já estava na fila (não passou pelo verificador)
- Revisor independente: VETO: NAO. A leitura de código confirmou a contagem de nós igual à do h4, o
  desfazer de `outro[]` em LIFO e a poda sólida: a aresta fecharia um ciclo com menos de V vértices. O
  teste dinâmico do revisor (6×6 com semente 7, 7×7) não terminou a tempo.
- Veredito: ACEITO — a regra da super-aresta corta um terço da árvore no 6×6 e no 8×8. Atende a (a) e a
  (b), com os intervalos de tempo separados.
- Comando: harness/bench.sh h2_contracao_caminhos (JSON: resultados/20261104_070148_h2_contracao_caminhos.json)
- Lição: −34% de nós rendeu só −8% de tempo. Os nós cortados eram baratos (ramos que morriam logo no
  subciclo), e a checagem nova custa em todo nó. O custo por nó segue sendo o gargalo: a próxima
  hipótese de custo por nó (numba/arrays fixos sobre h2) tem margem. Falta a confirmação com sementes
  sorteadas do `loop.sh`.
- Correção (fora do loop, 2026-11-04): as iterações que aceitaram H2 (3 vezes, commits 527bfd4, fe2f766,
  af165c5) foram revertidas pelo `loop.sh` porque o orquestrador encerrou sem gravar
  `ultimo_resultado.txt`. A última versão (131b3a8 + af165c5) foi restaurada por cherry-pick e verificada
  com sementes sorteadas: `BENCH_SEMENTES_6="472022 823122 470520 878120" BENCH_SEMENTES_8="261418 744880
  298945 648870 490130" harness/bench.sh h2_contracao_caminhos --ref h4_bitset_trail` → CORRECAO: OK,
  CRITERIOS: ATENDIDOS; nós 6×6 156348 → 101726 (−34,9%), tempo 2,607 → 2,320 s (−11,0%), nós/tour 8×8
  3,876 → 2,393 (−38,3%). JSON: resultados/20261104_113840_h2_contracao_caminhos.json.
  O `loop.sh` agora deduz o resultado dos commits quando o arquivo falta.

## Iteração 7 — 2026-11-04 — H7: candidatos do MRV em buckets de pontuação
- Mecanismo: sobre h2_contracao_caminhos, `grau[]`/`disp[]` viraram uma chave `ch[v] = 16·grau + disp`
  com um bitmask de vértices por chave (`bk[]`), atualizado com dois XOR por extremo em cada fixação
  (inclusive as remoções da super-aresta do H2) e desfeito no trail. `_escolher` percorre só os 14 buckets
  com grau ∈ {0,1} e disp ∈ 2..8 em ordem decrescente de s e sorteia no primeiro não vazio, com o mesmo
  `rng.integers` do h2. Árvore e consumo do RNG idênticos ao h2.
- Referência: Briggs & Torczon 1993 (ACM LOPLAS 2:59–69); le Clément de Saint-Marcq, Schaus, Solnon,
  Lecoutre 2013 (TRICS). Adaptação de técnica padrão de CP: nenhuma das duas trata de MRV.
- Variante: `h7_buckets_mrv` (`variantes/h7_buckets_mrv.py`), commit 9394493
- Correção: 6×6 = 9862 (sementes: 0, 1, 2, 42), 8×8 válidos: sim (sementes 0–4, K=4000)
- Nós 6×6: 102266 → 102266 (0,00%; idênticos por semente 25438/25610/25600/25618)
- Tempo 6×6 mediana [mín, máx]: 2,264 [2,215, 2,315] s → 3,058 [3,028, 3,105] s (+35,0%)
- Nós/tour 8×8: 2,5030 → 2,5030 (0,00%)
- Referências verificadas: PARCIAL (nome do primeiro autor de 2013 corrigido; uso para MRV declarado
  como adaptação). H8 e H9, propostas na mesma rodada, também PARCIAL; entraram na fila como abertas.
- Revisor independente: não chamado (auditor rejeitou)
- Veredito: REJEITADO — mesma árvore e +35% de tempo: manter os buckets em toda fixação e desfazer custa
  mais do que a varredura que eles substituem.
- Comando: harness/bench.sh h7_buckets_mrv (JSON: resultados/20261104_114718_h7_buckets_mrv.json)
- Lição: a premissa da hipótese estava errada. Pelo cProfile do implementador (6×6, semente 0), o
  `_escolher` do h2 pesa só ~5% do tempo (0,086 s de 1,75 s, 12.719 chamadas), enquanto `_propagar` +
  `_desfazer` somam ~70% e processam muito mais eventos que nós. Qualquer estrutura incremental que
  acrescente trabalho por fixação para baratear a escolha perde. O custo por nó, em Python puro, está na
  propagação e no desfazer: o próximo ataque de custo por nó deve mirar ali (port numba da propagação,
  como a primeira etapa da H9), e o perfil deve ser medido antes de propor.
