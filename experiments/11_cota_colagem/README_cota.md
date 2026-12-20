# Cota inferior para o número de tours do cavalo por colagem de blocos 6×L (rascunho)

## Ideia
Um bloco h×L com 4 "portas" (arestas fixas perto de cada lado). Dois blocos vizinhos se fundem trocando
um losango (4-ciclo do cavalo) que cruza a fronteira: saem uma porta de cada bloco e entram as duas
arestas que cruzam. Fundir os blocos ao longo de uma árvore geradora da grade de blocos (cada linha em
cadeia, mais a primeira coluna) dá um único ciclo hamiltoniano. O mapa (ciclos dos blocos) → tour é
injetivo: desfazendo as fusões, que ficam em posições fixas, os ciclos de cada bloco voltam.

Portas (h = 6, ρ = 2, coordenadas (linha, coluna) do bloco). Nas contagens de D com L ≥ 10
(`crt.py`), κ = L/2. Atenção: a validação do 6×6 (1228 tours com as 4 portas) e os testes do
lema (`lema.py`, `lema4.py`) usam blocos 6×6 com **κ = 2**, não κ = L/2 = 3.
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
  hamiltonianos válidos, todos distintos (cada bloco com só algumas portas).
- `lema4.py`: caso exato que D conta. Grade 3×3 de blocos 6×6 (κ = 2), todos com as 4 portas,
  fundidos pela mesma árvore geradora da prova: 3000/3000 viraram ciclo hamiltoniano do 18×18,
  a volta recuperou os 9 blocos em 3000/3000, 3000 tours distintos.
- `tmE.c` (matriz de transferência com arestas forçadas): bate com a força bruta do 6×6. Sem portas
  9862; porta dir 6195; dir+baixo 3514; esq+dir 4035; 4 portas 1228 (κ = 2).

## Resultados exatos (`D6x{L}_exato.json`, gerados por `crt.py`)

D(6×L) foi reconstruído pelo teorema chinês dos restos (primos de 62 bits em `primos.txt`), com folga
de ≥ 64 bits no produto dos primos. Em todos os casos o valor bate com a contagem mod 2⁶⁴ do `tmE`
(`confere_mod64: true`) e com o log em ponto flutuante (|ln D − log| ≤ 1,1·10⁻¹³). A cota por casa
c ≥ D^(1/(6L)) está **truncada para baixo** na 6ª casa. O SHA-256 (abreviado) é do inteiro em
decimal, sem quebra de linha; o hash completo está na nota.

| bloco | D(6×L) exato | dígitos | bits | c ≥ | SHA-256 |
|---|---|---|---|---|---|
| 6×10 | `27912277402` | 11 | 35 | 1,493126 | `38dafd14a5785270…` |
| 6×14 | `460045060928616576` | 18 | 59 | 1,622824 | `9df8e251d57d8463…` |
| 6×20 | `30870916920446580558379999243` | 29 | 95 | 1,727479 | `8caa08d2e495e585…` |
| 6×30 | `36251199727424095399498261416922690197206228710` | 47 | 155 | 1,814107 | `78419d559aa6e7cb…` |
| 6×40 | `42318756243727409467716072227588258838421516582052403202413724765` | 65 | 215 | 1,858990 | `67787716b0095339…` |
| 6×60 | `57711825473765053649037295781713080691119717672782098967483774458716168997050670567444238492733301456` | 101 | 335 | 1,904988 | `eba8873c995e91fd…` |
| 6×80 | `78701516415798174844300892458732543968849084835252633075734251874743854482680832346335834278549026773765007667113433892523280023032370857` | 137 | 455 | 1,928412 | `a8d4ad3516d35888…` |
| 6×100 | `107325109150439566813440936801665234679444821079539832698140316452440347592491015866797467527130997606058480412343499008393146590421817135280770704677919971738509444145229571` | 174 | 575 | 1,942605 | `94770a3fd10c898d…` |

O `D6.txt` antigo tem as colunas L, ln D (ponto flutuante) e a contagem do `tmE` **mod 2⁶⁴**
(exata só para L = 10 e 14); ele fica só como registro.

Referências: Kyek–Parberry–Wegener (1997) provaram Ω(1,3535^(n²)). O limite desta construção com
h = 6 é λ₆^(1/6) = 2,0004.

## O que falta para virar teorema
1. Contagem **exata** de D(6×L) para L grande: inteiros grandes, ou CRT com vários primos. O 6×14 já
   é exato e já dá 1,6228 > 1,3535.
2. Escrever o lema com cuidado: árvore geradora, fusões disjuntas, injetividade, e os bordos do
   tabuleiro, onde blocos sem vizinho simplesmente não usam a porta.
3. Revisar a literatura depois de 1997, incluindo a palestra de Natal do Knuth de 2025.

## Atualização 2026-12-19: bloco 7×60
| bloco | D (início) | dígitos | bits | c ≥ (truncado, verificado em inteiros) | sha256 |
|---|---|---|---|---|---|
| 7×60 | `39898229046566799048363562602697…` | 127 | 421 | **2,001846** | `0c6104d22f161a47…` |

Com isso, N(n) ≥ 2,001846^(n²) para todo n múltiplo de 420 (Teorema 1′ da nota; parte de colagem em
Lean: `knight_gluing_bound_h7_L60`). A lista "O que falta" acima é histórica: os itens 1 a 3 foram feitos.
Comandos em `README_reproducao.md`.
