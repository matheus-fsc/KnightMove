# Tarefa: contagem EXATA dos blocos com portas, para a cota inferior do número de tours do cavalo

## Contexto (leia antes de começar)

Estamos provando uma cota inferior para o número de tours fechados do cavalo no n×n, colando blocos h×L.
Cada bloco tem 4 "portas" (arestas fixas perto de cada lado). Blocos vizinhos se fundem num ciclo só
trocando um losango que cruza a fronteira. Daí sai:

  N(n×n) ≥ D(h×L)^(n²/(hL))   →   cota por casa  c ≥ D(h×L)^(1/(hL))

em que **D(h×L)** é o número de ciclos hamiltonianos do bloco h×L que contêm as 4 portas. Para isso
virar teorema, D precisa ser **exato** (inteiro grande), não ponto flutuante.

Portas, em coordenadas (linha, coluna) do bloco, com κ = L/2:
- esquerda (1,0)–(3,1)
- direita (2,L−2)–(4,L−1)
- cima (0,κ−1)–(1,κ+1)
- baixo (h−2,κ)–(h−1,κ+2)

Referência a superar: Kyek–Parberry–Wegener (1997), Ω(1,3535^(n²)). Valores em ponto flutuante já
medidos para h = 6 (arquivo `D6.txt`): 6×20 → 1,7275, 6×40 → 1,8590, 6×60 → 1,9050.

## Arquivos do pacote

- `tmE.c`: matriz de transferência com arestas forçadas. Com a variável de ambiente `PMOD=p`, conta
  módulo p; sem ela, conta mod 2⁶⁴ e imprime o log em ponto flutuante.
- `crt.py h L [jobs]`: roda o tmE uma vez em ponto flutuante e depois módulo vários primos de 62 bits
  (`primos.txt`), em `jobs` processos paralelos. Reconstrói D exato pelo teorema chinês dos restos,
  **confere** com a contagem mod 2⁶⁴ e com o log, e grava `D{h}x{L}_exato.json`. Se uma conferência
  falhar, ele aborta.
- `enum.c` e `lema.py`: enumeram os 9862 tours do 6×6 e testam a colagem (2×2 blocos → 12×12).
- `D6.txt`: valores em ponto flutuante já medidos, para comparação.

## Passos

1. **Ambiente.** Registre CPU, RAM livre, versões do gcc e do python. Instale `numpy` se faltar. Não use
   a GPU. No zsh, cuidado com variáveis não divididas em palavras: passe os argumentos explicitamente.

2. **Compilar:** `gcc -O3 -march=native -o tmE tmE.c -lm` e `gcc -O3 -o enum enum.c`.

3. **Validação (obrigatória; se algo divergir, PARE e me reporte):**
   - `./tmE 6 6` → última linha, 4ª coluna = **9862**
   - `./tmE 7 6` → **1067638**
   - `./tmE 6 6 1 0 3 1 2 4 4 5 0 1 1 3 4 2 5 4` → **1228** (6×6 com as 4 portas, κ = 2, conferido por força bruta)
   - `python3 crt.py 6 10 2` → D = **27912277402**, com as duas conferências True
   - `python3 crt.py 6 14 2` → D = **460045060928616576**
   - `./enum 6 t6.bin` (tem que imprimir ciclos=9862) e depois `python3 lema.py` → tem que terminar em
     **2000/2000** fusões viraram ciclo hamiltoniano, com 2000 tours distintos

4. **Altura 6, exata.** Cada processo usa pouca RAM (< 1 GB), então use `jobs = 4`:
   `python3 crt.py 6 L 4` para L = 20, 30, 40, 60, 80 e 100.
   - O valor de c tem que bater com `D6.txt` nos L que existem lá (diferença < 10⁻⁴).
   - L = 100 precisa de 11 primos, e o `primos.txt` tem 12.

5. **Altura 7, exata.** Cada processo usa ~4,2 GB, então **no máximo `jobs = 2`**, para não estourar os
   16 GB. Prefixe com `ulimit -v 6000000` por processo, ou rode o crt.py num shell com esse limite.
   - `python3 crt.py 7 20 2` (rápido, ~20 min no total)
   - `python3 crt.py 7 40 2` (~2,5 h)
   - `python3 crt.py 7 60 2` **só se sobrar a noite** (~5–6 h)
   - Antes de cada L, estime o tempo pela primeira rodada em ponto flutuante, que o script imprime, e
     me avise se passar de 6 h.

## Entregáveis

- Os `D{h}x{L}_exato.json` e a saída completa de cada `crt.py`.
- Uma tabela: h, L, dígitos de D, bits, cota por casa c, conferências (mod 2⁶⁴ e log), tempo total.
- A **maior cota rigorosa** obtida (o maior c com as duas conferências True) e o D exato correspondente.

## Regras

- Não modifique `tmE.c` nem a lógica do `crt.py`. Se precisar mudar algo, descreva e refaça o passo 3.
- Só reporte um D como exato se o crt.py terminou **sem** "FALHA NA CONFERÊNCIA".
- Não rode h = 6 e h = 7 ao mesmo tempo.
- Nenhum número sem o comando que o gerou.
