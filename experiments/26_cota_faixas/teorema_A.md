# Teorema A: limsup N(n)^{1/n²} ≥ 2,098698, sem hipótese

Data: 25/12/2026. Origem: revisão externa `REVISAO_E_PROMPT.md` (§2), que propôs tirar a dependência do
Teorema B (e portanto do Lema 6 da moldura) da cota 2,098698. Este arquivo escreve a prova, lista o que foi
conferido e como, e relê tudo como adversário (§6).

Numeração da nota proposta: **Teorema A** = esta cota; **Teorema B** = existência do limite, pela moldura
(exp. 22, onde o mesmo resultado se chama "Teorema B" e o "Teorema A (moldura)" de lá é o passo
N(n) ≥ N(h×L)^{KJ}); **Teorema C** = limsup ≤ 3,133317 (exp. 12). Não há colisão de conteúdo, só de
nomes; ao levar para a nota, usar a numeração nova.

## 1. Enunciado

> **Teorema A.** Seja N(n) o número de passeios fechados do cavalo no tabuleiro n×n. Então
>
>   limsup_{n→∞} N(n)^{1/n²} ≥ μ^{1/14} ≥ 2,098698,  com μ = 32158956904/10⁶.
>
> Mais precisamente, para todo k ≥ 0, com L = 144 + 4k, vale N(n)^{1/n²} ≥ D(7×L)^{1/(7L)} para todo
> n > 0 múltiplo de 7 e de L, e D(7×L)^{1/(7L)} → valor ≥ μ^{1/14} quando k → ∞.

Insumos, e só estes:

1. a colagem por quatro portas, `knight_gluing_bound_square_H` em
   `formalization/lean/KnightTour/Gluing/KnightH.lean` (main, sem sorry, sem axioma próprio desde
   `14abd34`), e o lema de fusão `fuse_isHamOn` de `Gluing/Fuse.lean`;
2. o certificado inteiro da faixa de altura 7 (16.126.879 estados, sha256 do .bin
   `9367fd6d...61433c`), conferido pelo `checador.c` (desigualdade (b) do `lema.md`) e pela
   alcançabilidade `alcanca_semente`, logs em `resultados/kaggle_h7/`;
3. as conferências novas deste arquivo (§5): reflexão de S, passeio com a porta direita, passeio de 7×60
   com as quatro portas.

Não usa o Lema 6, a moldura, nem o Teorema B.

## 2. Definições

Coordenadas (linha, coluna), as duas a partir de 0, tabuleiro H×L com H linhas e L colunas, L = 2l. Portas
(as de `fourDoorsH`, com κ = l):

- esquerda (1,0)–(3,1); direita (2,L−2)–(4,L−1);
- cima (0,l−1)–(1,l+1); baixo (H−2,l)–(H−1,l+2).

D(H×L) = número de passeios fechados de H×L que contêm as quatro portas (`DblockH`).
LR(a) = número de passeios fechados de 7×a que contêm a porta esquerda e a direita.

Nos arquivos de passeio (`checador passeio`, `portas passeio`) cada aresta é "col linha col linha" com
**colunas a partir de 1**. Assim a porta esquerda é `1,1,2,3`, a direita de 7×L é `L−1,2,L,4`, e em 7×60 a
de cima é `30,0,32,1` e a de baixo `31,5,33,6`.

## 3. A prova

### Passo 1: LR(a) cresce como μ^{a/2}

Notação do `lema.md`: v_m(s) conta configurações parciais até a coluna m com estado s, e v_{m+1} = v_m T.
Seja v'_m(s) o mesmo, contando só as configurações que contêm a porta esquerda. Para m ≥ 2 a porta já
está decidida (as suas casas estão nas colunas 1 e 2, em numeração a partir de 1) e as transições só
acrescentam arestas que tocam a coluna nova; logo v'_{m+1} = v'_m T para m ≥ 2, com a mesma T.

**(a') Todo s ∈ S tem v'_{38}(s) ≥ 1.** Seja σ a reflexão das linhas, r ↦ 6−r. Ela é automorfismo do
grafo do cavalo em 7×m que preserva colunas, então age nos estados de fronteira e T(σs, σt) = T(s, t).

- O passeio 7×34 do certificado (`resultados/kaggle_h7/h7_completa_passeio.txt`) tem a aresta
  (linha 3, col 1)–(linha 5, col 0) (linha "2 3 1 5" do arquivo) no prefixo de 30 colunas, que termina
  na semente s* = `0003132001111112`. Refletido, o prefixo contém (1,0)–(3,1), a porta esquerda, e
  termina em σ(s*) = `0000231302111111`. Logo v'_{30}(σ(s*)) ≥ 1.
- O log `h7_completa_alcanca.txt` (Kaggle) mostra que as camadas A_0 = {s*},
  A_{j+1} = (A_j T) T ∩ S (sem restrição na coluna intermediária, S1 = nenhum) cobrem S em j = 4, isto é, 8 colunas.
- **σ(S) = S** (conferido, §5.1). Por indução, σ(A_j) é a camada A'_j que começa em σ(s*):
  σ(X T) = σ(X) T e σ(X ∩ S) = σ(X) ∩ σ(S) = σ(X) ∩ S. Logo A'_4 = σ(S) = S.
- Todo estado de A'_j é alcançado a partir de σ(s*) em exatamente 2j colunas, acrescentando arestas a
  uma configuração com estado σ(s*); a porta esquerda continua lá. Logo v'_{30+8}(s) ≥ 1 para todo s ∈ S.

**(b)** é a do certificado: Q·(xT²)(s) ≥ P·x(s) para todo s ∈ S (inteiros, checador). Como no lema,
v'_{38} ≥ x / max x e, por indução, v'_{38+2k} ≥ μ^k · x / max x, com max x = 2⁴⁰.

**(c') Completamento com a porta direita.** O passeio `resultados/teorema_A/h7_porta_direita_passeio.txt`
é um passeio fechado de 7×34 cujo prefixo de 30 colunas termina no **mesmo** s* (x(s*) = 250762907416 > 0)
e cujo completamento (as arestas que tocam as colunas 31 a 34) contém a porta direita
(col 33, linha 2)–(col 34, linha 4). Pelo argumento do `lema.md` (o completamento só vê o estado), o
mesmo conjunto de arestas, transladado, completa toda configuração de estado s* até a coluna m num
passeio fechado de 7×(m+4) que contém a porta direita; se a configuração contém a porta esquerda, o
passeio também contém. A aplicação F ↦ F ∪ C é injetiva. Com m = 38 + 2k:

  **LR(42 + 2k) ≥ v'_{38+2k}(s*) ≥ μ^k · 250762907416 / 2⁴⁰ ≥ 0,228 · μ^k.**

### Passo 2: bloco composto

Seja a = 42 + 2k (par) e L = 2a + 60 = 144 + 4k, l = L/2 = a + 30. Ponha lado a lado, nas colunas
[0, a), [a, a+60), [a+60, L), um passeio F₁ contado por LR(a), um passeio F₂ contado por D(7×60) e um
passeio F₃ contado por LR(a). Faça duas fusões (2-trocas), na ordem:

1. entre F₁ e F₂: tira a porta direita de F₁, (2,a−2)–(4,a−1), e a porta esquerda de F₂,
   (1,a)–(3,a+1); põe (2,a−2)–(1,a) e (4,a−1)–(3,a+1). As duas são saltos de cavalo (Δ = (1,2)).
2. entre o ciclo obtido e F₃: tira a porta direita de F₂, (2,a+58)–(4,a+59), e a porta esquerda de
   F₃, (1,a+60)–(3,a+61); põe (2,a+58)–(1,a+60) e (4,a+59)–(3,a+61).

Cada fusão junta dois ciclos hamiltonianos de conjuntos de casas disjuntos num ciclo hamiltoniano da
união: é exatamente o `fuse_isHamOn` do Lean (hipóteses: ciclos em S e T disjuntos, a₁a₂ ∈ C₁,
b₁b₂ ∈ C₂, a₁b₁ e a₂b₂ arestas). A aresta tirada na fusão 2 está no ciclo da fusão 1 porque a fusão 1 só
tirou a porta esquerda de F₂, que é outra aresta.

O resultado é um passeio fechado de 7×L que contém as quatro portas de 7×L:

- esquerda (1,0)–(3,1): é a porta esquerda de F₁, não tirada;
- direita (2,L−2)–(4,L−1): é a porta direita de F₃ (colunas locais a−2, a−1), não tirada;
- cima (0,l−1)–(1,l+1) = (0,a+29)–(1,a+31): é a porta de cima de F₂ (colunas locais 29, 31 = κ−1, κ+1
  com κ = 30); baixo (5,l)–(6,l+2) = (5,a+30)–(6,a+32): a de baixo de F₂. Nenhuma foi tirada.

A aplicação (F₁, F₂, F₃) ↦ resultado é injetiva: as quatro arestas novas ligam blocos diferentes e não
estão em nenhum F_i; tirando-as e repondo as quatro portas recupera-se a tripla. Logo

  **D(7×(2a+60)) ≥ LR(a)² · D(7×60).**

### Passo 3: colagem (Lean)

`knight_gluing_bound_square_H n H l hH hl hn hHn hL : DblockH H l hH hl ^ (n*n/(H*(2*l))) ≤ Nham n n`,
com hipóteses `6 ≤ H`, `3 ≤ l`, `0 < n`, `H ∣ n`, `2*l ∣ n`. Aqui H = 7, l = a + 30 ≥ 72. Para todo n > 0
múltiplo de 7 e de L:

  N(n) ≥ D(7×L)^{n²/(7L)}.

### Passo 4: limite

D(7×60) ≥ 1 (§5.3). Com os passos 1 a 3, para n múltiplo de 7L:

  N(n)^{1/n²} ≥ D(7×L)^{1/(7L)} ≥ (0,228² · μ^{2k})^{1/(7(144+4k))}.

Para k fixo isso vale para infinitos n, logo limsup N(n)^{1/n²} ≥ (0,228² μ^{2k})^{1/(7(144+4k))}.
Quando k → ∞ o lado direito tende a μ^{2k/(28k)} = μ^{1/14}. E μ^{1/14} ≥ 2,098698 porque
2098698¹⁴ · 10⁶ ≤ 32158956904 · 10⁸⁴ (inteiros, `cota_decimal.py`, `resultados/decimais.txt`;
reconferido aqui com `fractions`). ∎

## 4. O que é provado, medido, conjectura

- **Provado (Lean):** a colagem N(n) ≥ D(H×L)^{n²/(HL)} e a fusão de dois ciclos.
- **Provado (texto, este arquivo):** passo 1 (lema da faixa com portas), passo 2 (injetividade, posição
  das portas), passo 4. Sem revisão externa.
- **Conferido em inteiros/por programa:** (b) do certificado (checador, Kaggle); alcançabilidade a
  partir de s* (checador, Kaggle); σ(S) = S, a semântica de σ, (c') e D(7×60) ≥ 1 (aqui, §5).
- **Não formalizado:** o passo 1, o passo 2 (a parte de portas e injetividade; a fusão em si é o Lean), o
  certificado. Ver §6, item 9.

## 5. Conferências feitas aqui (25/12/2026)

Programa novo: `portas.c` (inclui o `checador.c` sem alterá-lo e acrescenta os modos `reflete`, `sigma`,
`camadas` e `passeio` com arestas exigidas). `confere_passeio.py` ganhou só uma extensão (argumento
`nenhum` no lugar do certificado e arestas exigidas no fim); os passos 1 a 3 que ele já conferia não
mudaram. Logs em `resultados/teorema_A/`.

### 5.1 Reflexão (T1)

| conferência | resultado | log |
|---|---|---|
| semântica de σ: para o passeio 7×34 e o refletido, em todo prefixo a = 2..33, `portas sigma` do estado do prefixo = estado do prefixo refletido (recalculado em Python a partir das arestas) | 64 de 64, todos com estado não simétrico (descarta σ = identidade) | `testa_reflexao.txt` (`testa_reflexao.py`) |
| h = 5, camadas exatas colunas 1..16 | todas invariantes por σ; camada final 38.819 estados (= S do README) | `camadas_h5_h6.txt` |
| h = 6, camadas exatas colunas 1..16 | todas invariantes por σ; 788.219 estados a partir da coluna 10 (= S completo do README) | idem |
| (a') por força bruta em h = 5 e 6: camada das configurações com a porta esquerda contra a camada sem exigência | iguais a partir da coluna 7 (h = 5) e da coluna 10 (h = 6); antes faltam estados (128 de 256 na coluna 2 em h = 6), nunca sobram | idem |
| **h = 7, certificado inteiro (sha256 do .bin conferido)** | **σ(s) ∈ S para os 16.126.879 estados; 4.883 pontos fixos; σ(s*) = `0000231302111111` ∈ S** | `reflete_h7.txt` |

Resultado: **σ(S) = S**, e (a') vale com a = 38 pelo argumento do passo 1.

Tentativa de conferir (a') sem a reflexão, rodando `checador alcanca_semente` a partir da semente
`0004131204311112` (prefixo com a porta esquerda, do passeio de §5.2): os passos duplos 1 e 2 rodaram
(9.459 e 4.812.962 estados), o 3º foi morto por memória com teto de 5 GB (rc = 137,
`alcanca_semente_porta_esquerda_OOM.txt`). No Kaggle a rodada equivalente a partir de s* levou 3,6 h com
32 GB. Não é necessária para a prova (a reflexão basta), fica como conferência redundante opcional.

### 5.2 Porta direita (T2)

`portas passeio 7 cert 30 4 1 50 33,2,34,4` achou na 1ª tentativa o passeio
`h7_porta_direita_passeio.txt`; `confere_passeio.py` (com o certificado): ciclo hamiltoniano de 7×34,
prefixo de 30 colunas termina em s* = `0003132001111112`, s* ∈ S com x = 250762907416, porta direita
presente **no completamento** (`h7_porta_direita_confere.txt`). O passeio antigo de 7×34 não tem a
porta direita (nem refletido), como dizia a revisão; com b = 6 também saiu um (7×36, mesmo s*).

Extra: `h7_duas_portas_passeio.txt` é um 7×34 com as **duas** portas (esquerda no prefixo, direita no
completamento) e prefixo em S (`0004131204311112`, x = 288468928950); conferido
(`h7_duas_portas_confere.txt`). Ele dá (c') e o começo de (a') num passeio só, mas a prova acima não
precisa dele.

### 5.3 D(7×60) ≥ 1

Testemunha explícita: `d7x60_quatro_portas_passeio.txt`, passeio fechado de 7×60 com as quatro portas de
`fourDoorsH 7 30` (`1,1,2,3`, `59,2,60,4`, `30,0,32,1`, `31,5,33,6`), conferido por `confere_passeio.py`
(`d7x60_quatro_portas_confere.txt`). Também existe o valor exato de 127 dígitos (exp. 11,
`D7x60_exato.json`, contagem mod primos), que não está na main; a testemunha basta para D ≥ 1.

Reprodução:

```sh
gcc -O2 -march=native -o portas portas.c
python -I testa_reflexao.py resultados/kaggle_h7/h7_completa_passeio.txt ./portas
./portas camadas 5 16 porta; ./portas camadas 6 16 porta
./portas reflete 7 h7_completa_cert.bin 0000000000000000 0003132001111112      # ~2 GB, 40 s
./portas passeio 7 h7_completa_cert.bin 30 4 1 50 33,2,34,4 > p.txt
python -I confere_passeio.py p.txt h7_completa_cert.bin 33,2,34,4
./portas passeio 7 nenhum 56 4 1 50 1,1,2,3 59,2,60,4 30,0,32,1 31,5,33,6 > d.txt
python -I confere_passeio.py d.txt nenhum 1,1,2,3 59,2,60,4 30,0,32,1 31,5,33,6
```

## 6. Leitura adversarial

1. **Portas depois das duas colagens.** As quatro arestas tiradas são: direita de F₁, esquerda e direita
   de F₂, esquerda de F₃. As quatro portas do bloco composto são: esquerda de F₁, direita de F₃, cima e
   baixo de F₂. Os dois conjuntos são disjuntos (posições diferentes: as de F₂ tiradas estão nas colunas
   a, a+1, a+58, a+59; as que ficam, nas colunas a+29 a a+32). Nenhuma porta que fica é tirada. ✓
2. **A 2ª fusão usa uma aresta que ainda existe.** A porta direita de F₂ não é tocada pela 1ª fusão. ✓
3. **Paridade.** h = 7 é ímpar: 7×a só tem passeio com a par, e o vetor da faixa vive em colunas pares
   (S é a camada da coluna 30). a' = 38, m = 38 + 2k, a = m + 4 = 42 + 2k: todos pares. L = 2a + 60 é par,
   l = a + 30 é inteiro, n múltiplo de L é par. ✓
4. **Posição κ.** Lean pede as portas de cima e de baixo na coluna κ = l = L/2 do bloco: cima
   (0,l−1)–(1,l+1), baixo (H−2,l)–(H−1,l+2). Com l = a + 30, isso é (0,a+29)–(1,a+31) e
   (5,a+30)–(6,a+32), que são as portas de 7×60 (κ = 30) transladadas de a. ✓ Lado esquerdo e direito do
   bloco têm larguras iguais (a); com larguras diferentes κ não cairia no meio.
5. **Enunciado do Lean contra o uso.** `knight_gluing_bound_square_H (n H l) (hH : 6 ≤ H) (hl : 3 ≤ l)
   (hn : 0 < n) (hHn : H ∣ n) (hL : 2*l ∣ n) : DblockH H l hH hl ^ (n*n/(H*(2*l))) ≤ Nham n n`. Blocos
   H × 2l (H linhas, `Fin H × Fin (2*l)`), portas de `fourDoorsH` iguais às do §2, `DblockH` conta
   conjuntos de arestas F com `IsHamOn (board H (2l)) univ F` (arestas de cavalo, grau 2 em toda casa,
   conexo) contendo as quatro portas. `board` usa `KMove`: |Δlinha|, |Δcoluna| = {1, 2}. Uso: H = 7 ≥ 6,
   l = a + 30 ≥ 3, n > 0 com 7 ∣ n e L ∣ n. **Casa**, sem ressalva. O que o Lean **não** contém: a
   desigualdade do bloco composto (passo 2) nem o lema da faixa (passo 1); só a fusão de dois ciclos
   (`fuse_isHamOn`) usada dentro do passo 2.
6. **D(7×60) > 0.** Testemunha explícita conferida (§5.3). Sem ela o passo 2 seria vazio. ✓
7. **T comuta com σ; S fechado.** σ preserva colunas e o grafo, e o estado inicial e₀ (colunas fictícias
   cheias) é simétrico, logo a camada exata de qualquer coluna é σ-invariante; S é a camada completa da
   coluna 30 (`lbx` com K = 2·10⁷ > 16,1·10⁶ e M = 0, nenhum corte; `arredonda`: 0 zerados, 0 excluídos).
   Mesmo assim a invariância foi conferida diretamente no certificado, não deduzida. ✓
8. **Semântica de σ no formato do lb.c.** O formato tem rótulos canônicos por ordem de aparição, que a
   reflexão embaralha. `portas.c` reflete no formato "mate" (sem rótulos) e só depois converte, e o teste
   geométrico (§5.1, 64 prefixos) confere contra estados recalculados a partir das arestas. ✓
9. **O que depende de código.** (b) e a alcançabilidade a partir de s* são saídas do `checador.c` no
   Kaggle (não repetidas localmente: precisam de mais de 5 GB). σ(S) = S, (c') e D ≥ 1 rodaram aqui. A
   dinâmica do checador foi validada contra contagens conhecidas (README). Um revisor humano deve olhar a
   função `escolhas` do checador, que é o modelo de T.
10. **limsup, não lim.** O Teorema A dá limsup (ao longo de n múltiplo de 7L). Com o Teorema B (moldura),
    vira limite sobre n par; o Teorema A não precisa dele.
11. **Constante.** x(s*)/max x = 0,228; entra só como C^{2/(7L)} → 1. ✓

Não achei furo. O que resta para revisão humana: a redação do passo 1 (adaptação do lema com a porta
forçada) e do passo 2 (injetividade), e a leitura do `checador.c`.
