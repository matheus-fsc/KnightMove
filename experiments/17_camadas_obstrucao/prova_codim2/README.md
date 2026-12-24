# Prova: os losangos geram codimensão exatamente 2

Prova escrita por um agente teórico externo, durante a revisão da tightness
(24/12/2026), e conferida nesta sessão.

- `losangos_codim2.md`: enunciado e prova. Para todo tabuleiro a×b com
  a, b ≥ 5: (i) o span dos 4-ciclos é exatamente ker φ, com
  φ = (#H⁺, #V⁺) mod 2, logo a codimensão é 2; (ii) 4-ciclos e 6-ciclos
  geram todo o espaço de ciclos.
- `conf.py`: refaz a base (5×5, 5×6, 6×6 e alguns tamanhos maiores) e também
  as partes finitas da tightness (cobertura, interseções conexas para
  n = 16..60, padrão do L). Uso: `../../../venv/bin/python conf.py`.
- `base.cpp`: casos-base da tightness por cadeia de flips mais posto sobre F₂
  (`g++ -O2 base.cpp`; `./a.out n arquivo_com_um_tour`).

## O que foi conferido
- `conf.py` roda limpo: codim [losangos, losangos+hexágonos] = [2, 0] em todos
  os tamanhos testados.
- O hexágono da base, (0,1),(2,2),(1,4),(0,2),(2,1),(1,3), tem φ = (0,1),
  conferido à mão.
- Um script independente (4-ciclos por força bruta e posto sobre F₂) deu
  codimensão 2 em 5×6, 6×6, 5×8, 8×8, 7×9 e 10×10.

## Alcance
É um enunciado linear. Não prova ergodicidade da cadeia de flips: no 5×6
vale (ii), e mesmo assim os 8 passeios ficam em 2 componentes.

## Veredito
Provado, com verificação computacional finita da base. Aguarda revisão
independente e formalização em Lean.
