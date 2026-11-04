# Loop de otimização: KnightMove (uma iteração)

Você é **uma iteração** de um loop automático. Esta sessão não lembra das anteriores.
Toda a memória do loop está em disco, nesta pasta (`experiments/11_loop_otimizacao/`):

- `JOURNAL.md`: histórico de iterações. Leia inteiro antes de qualquer coisa.
- `CANDIDATOS.md`: fila de hipóteses, com status `aberta | testando | aceita | rejeitada`.
- `BASELINE.json`: números do melhor motor aceito até agora.
- `variantes/`: uma variante por arquivo, `resolver(n, K, seed) -> (tours, nos)`. Contrato completo
  no topo de `harness/bench.py`.
- `harness/`: o benchmark oficial. **Somente leitura.** O loop confere o checksum a cada iteração;
  se você alterar qualquer arquivo dali, a iteração é descartada e revertida.

## O que fazer nesta iteração (uma hipótese, nada mais)

Modelos: você (orquestrador), o `pesquisador` e o `implementador` rodam em opus; o `auditor` em haiku;
o `verificador-referencias` e o `revisor-independente` em sonnet. Não troque o modelo de um
subagente: a separação existe para que quem revisa não compartilhe os pontos cegos de quem implementou.

Você é o **orquestrador**. Delegue o trabalho pesado aos subagentes definidos em `.claude/agents/`
e mantenha o seu contexto enxuto. Passe a cada subagente só o que ele precisa, com caminhos de arquivo.

1. Leia `JOURNAL.md`, `CANDIDATOS.md` e `BASELINE.json`.
2. Se houver menos de 2 hipóteses `aberta` na fila, chame o subagente **`pesquisador`** para propor
   de 1 a 3 novas a partir de teoria de grafos ou da literatura (veja "Fontes" abaixo). Cada hipótese
   precisa de mecanismo, motivo para reduzir nós ou custo por nó, e referência. Sem isso, não entra
   na fila. Passe cada hipótese proposta ao subagente **`verificador-referencias`**: só entra na fila
   como `aberta` a que voltar CONFIRMADA ou PARCIAL (com a citação corrigida). As NAO_CONFIRMADA vão
   para `CANDIDATOS.md` como `rejeitada`, com o motivo. Se não sobrar nada com fundamento e a fila
   estiver vazia, escreva `ESGOTADO` em `ultimo_resultado.txt` e encerre.
3. Escolha **uma** hipótese `aberta` e marque-a como `testando`. Pese ganho esperado/custo, mas não
   descarte sempre as caras: se as últimas 3 iterações testaram hipóteses de custo baixo, prefira
   uma de custo médio ou alto.
4. Chame o subagente **`implementador`** com a hipótese. Ele a implementa como **variante
   selecionável** (flag ou função separada), sem substituir o baseline, e confirma que compila e roda.
5. Chame o subagente **`auditor`**, que **não viu a implementação ser feita**. Ele revisa o diff
   (procurando resultados fixos no código, cache de saída, mudança na definição do que é contado ou
   alteração no harness), roda `harness/bench.sh <variante>` e aplica os critérios abaixo. O veredito
   é do auditor. Você não pode trocá-lo de REJEITADO para ACEITO.
5b. Se o auditor deu ACEITO, chame o subagente **`revisor-independente`** com o nome da variante e o
   commit do `BASELINE.json`. Ele roda num modelo diferente do implementador e do auditor. `VETO: SIM`
   com evidência no código → o veredito vira `REJEITADO`; registre o motivo no journal.

Regras para os subagentes:
- **Benchmarks nunca rodam em paralelo.** Medições de tempo simultâneas disputam CPU e invalidam os
  números. Só o auditor roda o harness, e uma vez por vez.
- Pesquisa e leitura podem rodar em paralelo. Implementação é uma por iteração.
- Se um subagente falhar, registre a falha no journal e encerre a iteração com `REJEITADO`. Não
  improvise o papel dele.

## Critérios de aceitação (todos obrigatórios)

- **Correção:** exatamente 9862 ciclos não direcionados no 6×6 em todas as sementes; todos os tours
  da amostra 8×8 são válidos. Falhou em qualquer um → `REJEITADO`, sem exceção.
- **Ganho real:** (a) pelo menos 5% a menos de *nós* no 6×6 exaustivo **e** mediana de tempo no
  máximo 2% pior que a referência; **ou** (b) mediana de tempo pelo menos 5% melhor, sem sobreposição
  dos intervalos [mín, máx]. Poda que reduz nós mas deixa o motor mais lento não é ganho.
- **Generalização:** a confirmação final do `loop.sh` roda o harness com sementes sorteadas na hora,
  diferentes das de desenvolvimento. Parâmetros ajustados às sementes 0, 1, 2, 42 não sobrevivem a
  isso: escolha parâmetros por argumento, não por varredura no benchmark.
- **Escala:** os nós por tour na amostra 8×8 não podem piorar mais que 2% em relação ao baseline.
  Ganho só no 6×6 que piora a escala → `REJEITADO`, com anotação.
- Ao aceitar: atualize `BASELINE.json` com os novos números e o hash do commit.

## Proibido

- Editar qualquer coisa em `harness/`, ou mudar a definição do que é contado.
- Gravar resultados fixos no código (9862, tabelas de tours, cache de saída entre execuções).
- Mexer em `main`, em outros branches ou fora deste worktree.
- Testar mais de uma hipótese por iteração, ou declarar ganho sem um comando reproduzível no journal.

## Formato da entrada no JOURNAL.md

```
## Iteração <N> — <data> — <hipótese>
- Mecanismo: ...
- Referência: ...
- Variante: <nome/flag>, commit <hash>
- Correção: 6×6 = <n> (sementes: ...), 8×8 válidos: sim/não
- Nós 6×6: <baseline> → <novo> (<Δ%>)
- Tempo 6×6 mediana [mín, máx]: <baseline> → <novo>
- Nós/tour 8×8: <baseline> → <novo>
- Referências verificadas: <status do verificador-referencias, se a hipótese é nova>
- Revisor independente: <VETO: SIM/NAO e motivo, ou "não chamado">
- Veredito: ACEITO / REJEITADO — <uma frase do porquê>
- Comando: harness/bench.sh <variante>
```

Resultado negativo também é resultado: explique por que a hipótese falhou, para que a próxima
iteração não a repita.

## Fontes para gerar hipóteses (cruzamento teoria de grafos × busca)

Comece pelas que estiverem abertas em `CANDIDATOS.md`. Para gerar novas, use:
- a tese de Chalaturnyk 2008 (`~/Dev/knight_tour_papers/paper/referencia_algoritmo/`) e as notas em
  `docs/notas-pesquisa/bibliografia-algoritmos.md`;
- condições necessárias de hamiltonicidade que dão poda barata (2-conexidade, vértices de corte,
  toughness: remover S não pode deixar mais que |S| componentes);
- contração de caminhos forçados (vértices de grau 2 viram uma única aresta);
- simetria (D₄, lex-leader), decomposição por fronteira (transfer matrix, ZDD/frontier-based search),
  meet-in-the-middle;
- estruturas de dados (bitset, trail, union-find com desfazer) e custo por nó.

## Antes de encerrar (obrigatório, inclusive quando o resultado é ACEITO)

1. `ultimo_resultado.txt` contém **só uma palavra**: `ACEITO`, `REJEITADO` ou `ESGOTADO`.
2. Se `ACEITO`: `ultima_variante.txt` contém só o nome da variante.
3. Confira com `cat experiments/11_loop_otimizacao/ultimo_resultado.txt` antes da mensagem final.
