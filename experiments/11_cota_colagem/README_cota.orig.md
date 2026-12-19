# Cota inferior para o número de tours do cavalo por colagem de blocos 6×L (rascunho)

## Ideia
Um bloco h×L com 4 "portas" (arestas fixas perto de cada lado). Dois blocos vizinhos se fundem trocando
um losango (4-ciclo do cavalo) que cruza a fronteira: saem uma porta de cada bloco e entram as duas
arestas que cruzam. Fundir os blocos ao longo de uma árvore geradora da grade de blocos (cada linha em
cadeia, mais a primeira coluna) dá um único ciclo hamiltoniano. O mapa (ciclos dos blocos) → tour é
injetivo: desfazendo as fusões, que ficam em posições fixas, os ciclos de cada bloco voltam.

Portas (h = 6, ρ = 2, κ = L/2, coordenadas (linha, coluna) do bloco):
- esquerda (1,0)–(3,1)
- direita (2,L−2)–(4,L−1)
- cima (0,κ−1)–(1,κ+1)
- baixo (4,κ)–(5,κ+2)

Losango vertical: (r,c)–(r+1,c+2) no bloco de cima e (r+2,c−1)–(r+3,c+1) no de baixo; as arestas que
cruzam são (r+1,c+2)–(r+3,c+1) e (r+2,c−1)–(r,c). O horizontal é o transposto.

Consequência: para n múltiplo de 6 e de L, N(n×n) ≥ D(6×L)^(n²/(6L)), em que D(6×L) é o número de
ciclos hamiltonianos do bloco 6×L que contêm as 4 portas. Logo c ≥ D(6×L)^(1/(6L)).

## Verificações
- `lema.py`: 2000 de 2000 fusões de tours reais do 6×6 (2×2 blocos → 12×12) deram ciclos
  hamiltonianos válidos, todos distintos.
- `tmF.c` (matriz de transferência com arestas forçadas): bate com a força bruta do 6×6. Sem portas
  9862; porta dir 6195; dir+baixo 3514; esq+dir 4035; 4 portas 1228.

## Resultados (`D6.txt`)

| bloco | D(6×L) | cota por casa |
|---|---|---|
| 6×10 | 27 912 277 402 (exato) | 1,4931 |
| 6×14 | 460 045 060 928 616 576 (exato, < 2⁶⁴) | 1,6228 |
| 6×20 | e^65,600 (ponto flutuante) | 1,7275 |
| 6×30 | e^107,207 | 1,8141 |
| 6×40 | e^148,808 | 1,8590 |
| 6×60 | e^232,011 | 1,9050 |

Referências: Kyek–Parberry–Wegener (1997) provaram Ω(1,3535^(n²)). O limite desta construção com
h = 6 é λ₆^(1/6) = 2,0004.

## O que falta para virar teorema
1. Contagem **exata** de D(6×L) para L grande: inteiros grandes, ou CRT com vários primos. O 6×14 já
   é exato e já dá 1,6228 > 1,3535.
2. Escrever o lema com cuidado: árvore geradora, fusões disjuntas, injetividade, e os bordos do
   tabuleiro, onde blocos sem vizinho simplesmente não usam a porta.
3. Revisar a literatura depois de 1997, incluindo a palestra de Natal do Knuth de 2025.
