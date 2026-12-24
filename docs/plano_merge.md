# Plano de merge dos experimentos 10 a 26 na main

Data: 24/12/2026. **Plano, não executado.** Nada aqui foi mesclado nem
publicado; push só com o ok do Matheus.

## Situação

Todos os branches de trabalho saem de `563a368` (a main antes da correção do
Lean), exceto `nota-release`, que tem história própria (pacote enxuto da
nota, sem base comum com a main).

| branch | worktree | experimentos | fora de `experiments/` |
|---|---|---|---|
| `experimento/dnc-blocos` | `KnightMove` | 14 a 24, `06_invariante_Q/tightness_inducao/`, `08_heuristicas/` (DnC em C, MRV) | `core/knight_tours.py`, `core/knight_tours_hybrid.py` (MRV), `docs/paper-status.md`, `solvers/knight_tours_optimized/core.py` |
| `experimento/cadeia-flips-numba` | `KnightMove-cadeia` | 10 | nada |
| `nota-colagem` | `KnightMove-nota-colagem` | 11 (`11_cota_colagem`), 12 | `.gitignore`, `experiments/README.md`, `formalization/lean/` (Gluing, já na main desde `14abd34`, idêntico) |
| `nota-release` | `KnightMove-nota-release` | 11, 12 (cópia enxuta) | `README.md`, `.gitignore`, `SHA256SUMS` próprios |
| `integrabilidade` | `KnightMove-integrabilidade` | 13 | `.gitignore` |
| `loop/otimizacao` | `KnightMove-loop` | 11 (`11_loop_otimizacao`), `08_heuristicas/` (mesmos commits do dnc-blocos) | `.claude/agents/` (5 agents), os mesmos `core/` e `docs/` do dnc-blocos |
| `auditoria/correcoes` | `KnightMove-auditoria-correcoes` | correções desta auditoria (06, 07, 08, 19, docs) | README, docs, wiki |
| sem commit | `KnightMove` (não rastreados) | 25 (`25_n7x60_exato`), 26 (`26_cota_faixas`) | |

## Conflitos previstos

Conferido com `git merge-tree --write-tree` (só leitura, não mexe em refs
nem em arquivos):

- cada branch contra a main: **sem conflito** (dnc-blocos, cadeia, nota-colagem,
  integrabilidade, loop);
- entre pares de branches: **um conflito só**, em `.gitignore`, entre
  `nota-colagem` e `integrabilidade` (os dois acrescentam um bloco no fim).
  Resolver mantendo os dois blocos;
- `loop/otimizacao` e `experimento/dnc-blocos` compartilham os commits do
  `08_heuristicas` e do MRV; os arquivos em comum têm conteúdo idêntico, sem
  conflito;
- `nota-release` contra a main: conflitos add/add em `README.md`,
  `.gitignore` e `KnightTour.lean`. **Não mesclar** (ver abaixo).

## O número 11 duplicado

`11_cota_colagem` (nota-colagem) e `11_loop_otimizacao` (loop) usam o mesmo
número. Proposta: **manter `11_cota_colagem`** (citada no README, na nota, no
`SHA256SUMS` do nota-release e nos logs do Kaggle) e renomear a outra para
**`11b_loop_otimizacao`**, o que preserva a ordem cronológica das ideias. A
renomeação deve ser feita **no branch `loop/otimizacao`, antes do merge**,
porque o nome aparece em 6 arquivos dele: os 4 agents em `.claude/agents/`,
`PROMPT_LOOP.md` e `harness/bench.py`. Depois: `git grep 11_loop_otimizacao`
na main deve voltar vazio, exceto o histórico.

## Ordem proposta

Cada passo num branch de integração (`integracao/experimentos`, saindo da
main), com a regressão `benchmarks/benchmark_exhaustive_6x6.py` (9862) depois
dos passos que mexem em `core/`.

1. `experimento/cadeia-flips-numba` (só acrescenta `10_cadeia_flips/`).
2. `nota-colagem` (11, 12). O `Gluing` do Lean já está na main com o mesmo
   conteúdo; conferir com `git diff main nota-colagem -- formalization/lean/KnightTour/Gluing`
   vazio antes, e rodar `lake build` depois por causa do `import` em
   `KnightTour.lean`.
3. `integrabilidade` (13). Resolver o `.gitignore` mantendo os dois blocos.
4. `loop/otimizacao` depois da renomeação para `11b_loop_otimizacao`. Traz
   o MRV em `core/` (rodar a regressão 9862) e os agents em `.claude/agents/`
   (decidir se vão para a main ou ficam só no branch).
5. `experimento/dnc-blocos` (14 a 24 e `tightness_inducao/`). Os commits do
   MRV/DnC já terão entrado pelo passo 4.
6. 25 e 26: hoje só existem como pastas não rastreadas no worktree
   `KnightMove`. Precisam de commit no `experimento/dnc-blocos` (ou num branch
   próprio) antes de qualquer merge. Não incluir arquivos grandes sem passar
   por LFS.
7. `auditoria/correcoes` por último: as correções tocam README e docs que os
   passos acima não mexem, mas o README da main lista "pastas que vivem em
   outros branches" (tabela das etapas 16 a 22 e o bloco "as pastas abaixo
   ainda vivem em outros branches"), e isso precisa ser reescrito no fim.

## O que não mesclar

- **`nota-release`**: é o pacote publicado da nota, com README, licença e
  `SHA256SUMS` próprios e sem base comum com a main. Mesclar quebraria os
  hashes e duplicaria 11 e 12. Mantê-lo como branch de release (e, se for o
  caso, marcar com tag).
- `auditoria/desempenho` (worktree `KnightMove-auditoria`): fora do escopo
  deste plano; os 3 commits dele são do `08_heuristicas` e precisam ser
  comparados com o que o dnc-blocos já tem.

## Depois do merge

- README: remover as referências "no branch X" das tabelas de resultados e do
  mapa de etapas; a árvore de diretórios passa a listar 10 a 26.
- `experiments/README.md` (vem do nota-colagem): conferir se a lista bate com
  as pastas.
- Rodar a regressão 9862 e `lake build` na main integrada.
- Apagar os branches só depois do push e de conferir que nenhum worktree tem
  trabalho sem commit (hoje há pelo menos 25 e 26 no `KnightMove`).
