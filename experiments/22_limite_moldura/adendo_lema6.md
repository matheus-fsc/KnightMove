# Adendo ao Lema 6 (moldura): três observações que o texto usa sem dizer

Data: 25/12/2026. Adendo a `prova.md` (§3 e §4), que não foi alterado. Origem: revisão externa
(`REVISAO_E_PROMPT.md`, §1), que refez o Lema 6 caso a caso a partir da §3, sem usar `construcao.py`, e
não achou furo, mas pediu que estas três observações ficassem explícitas. A revisão externa não
substitui um revisor humano.

Notação de `prova.md` §3: W = n − 24; u1 ∈ {8, 10, 12} com u1 ≡ n − 4 (mod 6); Y1 = início de B2,
B2 = [Y1, Y1 + s2), B1 = [Y1 + s2, n) de altura s1; F2 = {8, 14, ..., n − s1 − 2}; faixas de blocos nas
linhas [12, Y1).

## Observação 1: s2 ≥ 6

- h par: K = ⌊(n − 18 − s1)/h⌋, então 0 ≤ n − 18 − s1 − Kh < h, e
  s2 = n − 12 − Kh − s1 = (n − 18 − s1 − Kh) + 6 ≥ 6. Se uma faixa é tirada (caso s2 ≡ 2 mod 6), s2 cresce
  de h e continua ≥ 6.
- h ímpar: s2 = 10 por definição.

Consequência usada no item 6: Y1 = n − s1 − s2 ≤ n − s1 − 6.

## Observação 2: W − 6 ≡ u1 − 2 (mod 6)

W − 6 = n − 30 ≡ n (mod 6) e u1 − 2 ≡ n − 6 ≡ n (mod 6). É o que garante que a progressão
T2 = B2 = {u1 − 2, u1 + 4, ...} termina exatamente em W − 6 (e T1 = B1 em W − 10), como `prova.md` §3
afirma ("W − u1 ≡ 4 (mod 6) garante que as pontas caem em W−6 e W−10").

## Observação 3: no item 6, a peça de F2 usada nunca é a primeira nem a última

As peças de F2 são [0, 8), [8, 14), ..., [n − s1 − 2, n). No item 6 o beco A^k ocupa as linhas
[y, y + h) com y ≥ 12 e y + h ≤ Y1, e a ligação usa um corte de F2 em c ∈ {y + 2, y + 4} (ou, se y ≡ 2,
em c ∈ {y + h − 2, y + h − 4}; no caso h ímpar, c = E_i + 2, e para Z^k, c = E_{i+1} − 4). Em todos os
casos:

- c ≥ 14 > 8, então nenhuma das duas peças vizinhas ao corte é [0, 8);
- c ≤ y + h − 2 ≤ Y1 − 2 ≤ n − s1 − 8 < n − s1 − 2 (Observação 1), então nenhuma das duas é a última,
  [n − s1 − 2, n).

Logo a peça de F2 envolvida está em 𝓕 = F1 ∪ (F2 sem 1ª e última peça), como o item 6 precisa. (Para Z^k
e G2 o argumento é o mesmo, por simetria.)

## Status

Três verificações de uma linha cada, feitas à mão. O Lema 6 continua sem revisão humana externa.
O Teorema A do exp. 26 (`../26_cota_faixas/teorema_A.md`) não depende deste lema.
