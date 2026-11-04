# 11. Loop automático de otimização do solver

Iterações headless do Claude Code (`~/Dev/knight_tour/plan/loop.sh`), uma hipótese por vez,
com implementação e auditoria por agentes separados.

- `harness/`: benchmark oficial, congelado por checksum. `harness/bench.sh <variante>` mede a
  candidata contra a variante de `BASELINE.json` na mesma execução, num núcleo fixo (CPU 2),
  cada medição num processo novo. Verificação de correção própria (não usa `core/`).
- `variantes/`: uma variante por arquivo, `resolver(n, K, seed) -> (tours, nos)`.
- `BASELINE.json`: números do melhor motor aceito. Começa em `baseline` = `core/knight_tours.py`.
- `JOURNAL.md` e `CANDIDATOS.md`: memória do loop.
- `resultados/`: JSON de cada execução do harness.

Veredito: em andamento. Ver `JOURNAL.md`.
