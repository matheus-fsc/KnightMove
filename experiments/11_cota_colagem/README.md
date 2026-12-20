# 11 — Cota inferior por colagem de blocos exatos

Pergunta: dá para melhorar a cota N(n) = Ω(1,3535^{n²}) de Kyek–Parberry–Wegener (1997) colando ciclos
hamiltonianos de blocos h×L contados **exatamente**?

- `README_cota.md`: tabela dos D(6×L) exatos, L = 10…100, e do D(7×60).
- `README_reproducao.md`: comando que gera cada número da nota.
- `segunda_maquina.md`: reprodução das rodadas simples em outra máquina.
- `revisao_literatura_scopus.md`: buscas no Scopus e no Web of Science.
- `faixas_R7/`: estimativa numérica λ₇^{1/7} ≈ 2,0987 (evidência, não teorema).
- A parte combinatória (lema de colagem e instância no grafo do cavalo, altura h ≥ 6) está em
  `formalization/lean/KnightTour/Gluing/`, com as auditorias em `formalization/lean/audit_logs/`.
- Binários (`tmE`, `enum`, `enumR`) e o `t6.bin` não são versionados: `gcc -O3 -o tmE tmE.c` etc.;
  `./enum 6 t6.bin` regenera o `t6.bin` usado por `lema.py` e `lema4.py`.

## Veredito
**Positivo.** N(n) ≥ 1,942605^{n²} para 300 | n (blocos 6×100) e **N(n) ≥ 2,001846^{n²} para 420 | n**
(blocos 7×60), com D exato (CRT + cota de Brégman–Minc, comparações em inteiros) e colagem provada em Lean
só com os axiomas padrão. Não encontramos melhora da cota de 1997 na literatura; não afirmamos mais que isso.
Limite da construção com h = 6: ≈ 2,0004 por casa; com h = 7 o teto numérico é ≈ 2,0987.
