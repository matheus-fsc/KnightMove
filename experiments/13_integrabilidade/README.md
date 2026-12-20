# 13 — O modelo do cavalo é integrável? (testes de comutação e de espectro)

## Objetivo
Testar se o modelo do cavalo (2-fatores e, mais geral, o modelo de laços O(n), cujo limite n→0 são os passeios) é
integrável, como pré-condição para uma fórmula fechada da constante de crescimento. Em 2D, fórmula fechada quase sempre
vem de integrabilidade (matrizes de transferência que comutam). Nada disto entra na nota.
Pacote recebido em `pacote_original/` (PROMPT.md com critérios fixados antes dos resultados) e adendos do Matheus.

## Placar final (cada linha com o seu controle, mesmo código)
| teste | cavalo | controle | veredito |
|---|---|---|---|
| A1 — comutação infinitesimal, n=1, h=5 (`A1_lin2_h5.log`) | só os 3 nulos triviais; menor não trivial 0,20–0,35 | MNR (`lacos/a1_mnr.log`): 2 nulos nos pesos integráveis, 1 com w_c×0,8 | contra |
| A3 — comutação com n = 0,001 / 0,5 / √2 (`lacos/A3_cavalo_h5.log`) | só os 3 nulos triviais; menor não trivial 0,28–0,40 | o mesmo controle MNR, nos 4 valores de n | contra |
| C(n=1), base de graus (`C_v2.log`) | cos θ −0,166 (k=1), −0,193 (k=2) | + 6-vértices (r=0,38, Poisson) e ASEP (cos +0,03, Poisson); − triangular (−0,15) | contra |
| C(n→0): n = 0,001 (e 0,5, √2), base de conectividade (`lacos/C_cavalo_lacos.log`) | cos θ −0,179 (−0,198, −0,195) ± 0,009 | MNR linha-a-linha L=14 (`lacos/C_mnr_L14.log`): +0,028 / +0,066 / +0,044 ± 0,02, Poisson | contra |
| Teste de direção (`lacos/C_mnr_diag_L14.log`) | — | MNR pela matriz DIAGONAL (não comutante): +0,022 a +0,057 ± 0,015, Poisson | a estatística vê a integrabilidade do modelo também fora da família comutante |

Referências de calibração (mesma rotina): Poisson 2D ⟨|z|⟩ = 2/3, ⟨cos θ⟩ = 0; Ginibre ⟨cos θ⟩ ≈ −0,22/−0,24;
matriz real no semiplano Im>0: Ginibre real −0,234 ± 0,016, Poisson real +0,039 ± 0,031 (`lacos/calibra_real.log`).

## Alcance
evidência de caos espectral e nenhuma evidência de integrabilidade, no cilindro de largura 5, transferência por colunas,
n ∈ {0,001; 0,5; 1; √2}. Não é prova de não integrabilidade. O teste de direção vale para o controle MNR, cuja matriz
diagonal é feita dos mesmos operadores locais.

Não feitos (secundários pelo adendo): A2 (h=6), A4 (pesos de vértice completos), A5 (células de 2 colunas), B (cargas
locais); C em h=6 (não cabe em diagonalização densa aqui).

## Armadilhas encontradas
- **Mistura de blocos em n=1 na base de conectividade:** a projeção conectividade → graus comuta com T, então o espectro
  é a união de dois blocos e a estatística fica artificialmente perto de Poisson (−0,109 em vez de −0,17/−0,19).
  O C(n=1) válido é o da base de graus.
- **Erro de fase na base de momento do ASEP** (órbitas que não começavam no representante): corrigido e conferido
  contra a matriz completa (L=10, autovalores casam a 9e-14) antes de qualquer conclusão.
- **Referência de Poisson** corrigida para ⟨|z|⟩ = 2/3 (o PROMPT dizia 0,50); a decisão é por ⟨cos θ⟩.
- A matriz diagonal (45°) do MNR NÃO é a família comutante; a comutante é a linha-a-linha com fio auxiliar.
- 6-vértices com torção (real ou imaginária) continua com espectro real: não serve de controle complexo (usado o ASEP).
- numpy do sistema usa BLAS de referência (9,8 h contra 14 min com o venv); OOM no h=16 torcido e no produto esparso
  da matriz diagonal (reescrito sem formar o produto).

## Autovalores reais (no corte de 10%)
controle MNR: milhares (1 800–1 900 em L=14 linha-a-linha, 3 480–3 700 na diagonal); cavalo: 116–215 (de ~10 000);
matriz aleatória real: ≈ √(2N/π) ≈ 90 para N = 12 817. O cavalo está perto do caso aleatório, longe do integrável.

## Referências
- J. Martins, B. Nienhuis, R. Rietman, "An intersecting loop model as a solvable super spin chain", PRL 81, 504 (1998),
  arXiv cond-mat/9709051 — eq. (2), p. 3: w_a = 1−µ, w_b = µ, w_c = (1−q/2)µ(1−µ); eq. (8): L_{Ai}(λ).
- L. Sá, P. Ribeiro, T. Prosen, "Complex spacing ratios: a signature of dissipative quantum chaos", PRX 10, 021019 (2020).
- J. L. Jacobsen, N. Read, H. Saleur, "Dense loops, supersymmetry, and Goldstone phases in two dimensions",
  PRL 90, 090601 (2003).

## Regeneração dos arquivos de transições (`.bin`, `.est`, apagados; `.gitignore`)
Compilar com `gcc -O3 -march=native`. SHA-256 dos arquivos usados nos resultados:

| arquivo | comando | SHA-256 | regenerado hoje |
|---|---|---|---|
| `t5.bin` | `./gen 5 t5.bin` | `218f10662aef80a313b4f0cae4c9ca4ae9516abb71d69e0d9fcc238453df93fb` | idêntico |
| `c5.bin` | `./gen_cil cavalo 5 c5.bin` | `907984ba34a6f33e2fa245073562ae0fc0f1e33f830456f23c9e694b61c32ba7` | idêntico |
| `q8.bin` | `./gen_cil quadrada 8 q8.bin` | `b867d57051c600977fb4654982baa1701626e307bbe43bad325f0e84c4f221e0` | difere: gerado pela versão sem poda (25 889 transições; a atual dá 6 562, só estados mortos saem); usado só no crescimento |
| `q10.bin` | `./gen_cil quadrada 10 q10.bin` | `46ac4a43bc062eb470d2384f2294dc1bcd20cc3738fb9db511756f9ee4ee3b58` | idêntico |
| `q12.bin` | `./gen_cil quadrada 12 q12.bin` | `64d3e05d620403380afb721e3b46b8db05e0e6a76a75cef0a8b8506a7a30e6b6` | idêntico |
| `q14.bin` | `./gen_cil quadrada 14 q14.bin` | `873d3ea1d042f6c03f267c08a3c0c303a26a7213cd66b53de3c105addb5605d7` | idêntico |
| `q16.bin` | `./gen_cil quadrada 16 q16.bin` | `be391adfa2c17eafad8902692ea8bd35740a77b4e8d513ddc6c30bf5b7d9d436` | idêntico |
| `r8.bin` | `./gen_cil rei 8 r8.bin` | `3bd404f594ff886a9880685c1ac08b1f4092908fe5470a0b969ba44c532bc87c` | difere só em k[6],k[7] (contadores de paridade vertical, 0 na versão antiga; lidos só com TWIST) |
| `t8.bin` | `./gen_cil triangular 8 t8.bin` | `bc66411e060fec74386eb02f3cff429746449aa2a5f31ff204b77590ff123449` | difere só em k[6],k[7] (contadores de paridade vertical, 0 na versão antiga; lidos só com TWIST) |
| `t9.bin` | `./gen_cil triangular 9 t9.bin` | `43679e4250885e55af597063defdc3377a07537496539169536aa3a74b71bd63` | difere só em k[6],k[7] (contadores de paridade vertical, 0 na versão antiga; lidos só com TWIST) |
| `t10.bin` | `./gen_cil triangular 10 t10.bin` | `0bb375cae99348196bc21ef401b6ec7b0434de131fc7e4fc3ef6cd0c285d14a7` | difere só em k[6],k[7] (contadores de paridade vertical, 0 na versão antiga; lidos só com TWIST) |
| `cl4.bin` | `cd lacos && ./gen_lacos 4 cl4   (gera cl4.bin e cl4.est)` | `fa6b98c5486aef65b7257aa3b83f75a523a5bd51d8f3fcb4dd5e9b3b112ea0b5` | idêntico |
| `cl4.est` | `(idem)` | `11cf42b5c20d8965cd052783761c835db8611a929e26a7909cd5db043a16f2d8` | idêntico |
| `cl5.bin` | `cd lacos && ./gen_lacos 5 cl5` | `f163f1a14707873b6f67e12b92092ee198499395dac6c66b3c280067bd62abc9` | idêntico |
| `cl5.est` | `(idem)` | `9a560bdef452765276d7d1433ec5fb69d0c4cddbd27c3eed7ac919708116119b` | idêntico |

Os 15 foram regenerados com o código atual em 20/12 (pasta temporária) e comparados: 10 idênticos byte a byte;
r8, t8, t9, t10 diferem só nos dois contadores acrescentados depois (resultados espectrais inalterados, pois `espectro.py`
só os lê com `TWIST`); q8 vem da versão anterior à poda. Os hashes acima são dos arquivos usados nos logs.

---

# Registro detalhado (na ordem em que foi feito)

## Programas
- `gen.c`, `lin2.py` (do pacote): transições do cavalo no cilindro e teste infinitesimal de comutação.
- `gen_cil.c` (novo): gerador genérico de 2-fatores no cilindro para cavalo, quadrada (= 6-vértices, integrável),
  triangular e rei (genéricos). Validado: cavalo h=5 idêntico ao gen.c (9 378 125 transições, 2.941053 por casa);
  quadrada 1.5521 (h=8), 1.5476 (h=10) → 1.5396 = (4/3)^{3/2} (gelo de Lieb). Poda estados que não podem fechar grau 2.
- `espectro.py` (novo): Teste C. CFC maior (separa conservações diagonais e transientes), período, setor de momento k,
  autovalores densos, corte de 10% nas bordas, razão complexa de Sá–Ribeiro–Prosen (ou r de Oganesyan–Huse se real).
- `calibra.py`: referências com a MESMA função de razões.
- Rodar com o numpy do venv (OpenBLAS); o numpy do sistema usa BLAS de referência (35 000 s contra 860 s no cavalo h=5).

## A1 — lin2.py, cavalo h=5 (`A1_lin2_h5.log`)
3 nulos em ~1e-14 (triviais) e menor valor singular não trivial 0,20–0,35 nos 5 pontos. Reproduz o pacote.

## C — estatística espectral (`C_v2.log`, `C_controles_v1.log`, `calibra.log`)

Referências calibradas (atenção: Poisson 2D dá ⟨|z|⟩ ≈ 0,66, não 0,50 como dizia o PROMPT; o discriminante principal é ⟨cos θ⟩):

| referência | ⟨\|z\|⟩ | ⟨cos θ⟩ |
|---|---|---|
| Poisson 2D (pontos uniformes, N=4000) | 0,663 | −0,01 |
| Ginibre complexa (N=1600) | 0,749 | −0,221 |
| espectro real: Poisson r / GOE r | 0,386 / 0,531 | |

| modelo | papel | h | setor | dim | N usados | resultado | tempo |
|---|---|---|---|---|---|---|---|
| quadrada (6-vértices) | controle + | 14 | k=1 (passo 2, período 2) | 429 | 237 | real, r = 0,384 (Poisson) | 5 s |
| quadrada (6-vértices) | controle + | 16 | k=1 | 1 430 | 698 | real, r = 0,381 (Poisson) | 94 s |
| triangular | controle − | 9 | k=1 | 1 092 | 873 | \|z\| 0,727, cos −0,080 | 6 s |
| triangular | controle − | 10 | k=1 | 2 928 | 2 343 | \|z\| 0,727, cos −0,150 | 52 s |
| rei | controle − | 8 | k=1 | 400 | 319 | \|z\| 0,695, cos −0,016 (pequeno) | 14 s |
| **cavalo (2-fatores, n=1)** | teste | 5 | k=1 | 5 904 | 4 499 | **\|z\| 0,707, cos −0,166** | 860 s |
| **cavalo (2-fatores, n=1)** | teste | 5 | k=2 | 5 904 | 4 475 | **\|z\| 0,722, cos −0,193** | 199 s |

O cavalo tem 2 componentes de mesmo tamanho (paridade conservada, separada) e nenhuma degenerescência exata no setor
(o 6-vértices tem centenas). Pesos todos 1.

### Controle integrável com espectro complexo (adendo, item 2)
- 6-vértices com torção de fase φ (`TWIST=φ`) e com torção imaginária (`TWIST_IMAG=1`), h=12 e 14: o espectro
  continua REAL (r = 0,38–0,41, Poisson) — a torção de fase mantém a cadeia hermitiana, e mesmo a imaginária não gerou
  autovalores complexos nesse modelo. Não serve como controle complexo. (h=16 com torção estourou a memória.)
- **ASEP no anel** (`asep.py`, integrável por Bethe ansatz, espectro complexo), mesma estatística, setor k=1.
  Montagem do setor conferida contra a matriz completa (L=10: autovalores casam a 9e-14). `C_asep.log`.

| modelo | L, N | dim | N usados | ⟨\|z\|⟩ | ⟨cos θ⟩ |
|---|---|---|---|---|---|
| ASEP (integrável) | 16, 8 | 800 | 640 | 0,664 | +0,100 |
| ASEP (integrável) | 18, 9 | 2 700 | 2 160 | 0,653 | +0,027 |
| ASEP + 2ºs vizinhos | 16, 8 | 800 | 640 | 0,686 | −0,057 |
| ASEP + 2ºs vizinhos | 18, 9 | 2 700 | 2 160 | 0,694 | −0,049 |

O controle integrável complexo dá Poisson (⟨|z|⟩ ≈ 2/3, ⟨cos θ⟩ ≈ 0): o Teste C está calibrado e o "contra" se mantém.
O ASEP com 2ºs vizinhos se afasta pouco de Poisson nesses tamanhos (perturbação fraca / tamanho pequeno); o controle
negativo que separa bem continua sendo a rede triangular.

## Placar (provisório, superado pelo placar final no topo)
- **A (comutação, A1):** contra — só nulos triviais no espaço de 4 pesos de aresta + 3 de vértice, h=5, n=1.
- **C (espectro):** contra (evidência de caos espectral) — cavalo do lado da repulsão (cos θ −0,17/−0,19, perto de Ginibre),
  igual ao controle não integrável (triangular) e longe do Poisson; controles integráveis dão Poisson, tanto com espectro
  real (6-vértices) quanto complexo (ASEP, cos θ ≈ 0). Falta n ≠ 1 (A3/C4) e h=6 (setor k=0 par ~22 000, não cabe aqui).
- **B, A2–A5:** não feitos ainda.

---

# Item 3 — peso de laço n (base de conectividade) — `lacos/`

## Programas
- `lacos/gen_lacos.c`: cavalo, modelo de laços O(n) (2-fatores, peso n por ciclo), estados = graus + emparelhamento das
  pontas abertas, BFS a partir do vácuo ⇒ setor de 0 defeitos. h=5: 123 109 estados, 45,9 M transições, 1 CFC, período 1.
  Validação: em n=1 dá 2,9410532 por casa (= gerador de graus).
- `lacos/espectro_lacos.py`: setor k=0 + reflexão par (dim 12 817), autovalores densos, `estat()`: matriz real ⇒ só
  o semiplano Im>0, corte de 10% nas bordas, razão complexa. `calibra_real.log`: Ginibre real cos θ = −0,234 ± 0,016;
  Poisson real (blocos 2×2) +0,039 ± 0,031.
- `lacos/mnr.py`, `espectro_mnr.py`: controle positivo, laços COM cruzamento de Martins–Nienhuis–Rietman,
  PRL 81, 504 (1998), arXiv cond-mat/9709051, **eq. (2), p. 3 do PDF do arXiv**:
  `w_a(µ) = 1 − µ,  w_b(µ) = µ,  w_c(µ) = (1 − q/2) µ (1 − µ)` (q = nosso n; w_a, w_b espelhos, w_c passagem livre),
  e eq. (8): `L_{Ai}(λ) = (1 − q/2 − λ) b_i + λ(1 − q/2 − λ) I_i + λ E_i`. Matriz LINHA-A-LINHA com fio auxiliar
  que dá a volta no cilindro, ponto isotrópico λ = k/2 (k = 1 − n/2), base de emparelhamentos (0 defeitos).
- `lacos/espectro_mnr_diag.py`: mesmo modelo e mesmos pesos, matriz DIAGONAL (45°) Π_ímpar Ř · Π_par Ř.
- `lacos/a1_mnr.py`, `lacos/a3_cavalo.py`: teste infinitesimal de comutação (o de lin2.py) com n fixo.

## Checagens do controle ANTES do espectro
- Yang–Baxter de Ř(λ) = (k−λ) Id + λ E + λ(k−λ) P na representação de emparelhamentos: erro 3e-17.
- `teste_mnr_comuta.log`: [t(λ), t(λ')] ≈ 1e-15 (L=6, 8; n ∈ {0,001; 0,5; 1; √2}); com w_c×0,8: 1e-2 a 6e-2.
  A matriz diagonal NÃO comuta (≈ 0,4–3).
- `a1_mnr.log` (A1 no controle, 3 pesos): nos pesos integráveis 2 nulos (escala + tangente da família), fora deles
  (w_c×0,8) só 1 (o 2º valor singular vai a ~1e-3). L=8 e 10, todos os n. O teste enxerga integrabilidade.

## A3 — cavalo, comutação com n (`lacos/A3_cavalo_h5.log`)
11 direções (4 arestas + 3 vértices + 4 gauges). n = 0,001 / 0,5 / √2, 3 ensaios cada: só os 3 nulos triviais
(≤ 3e-14); menor não trivial 0,28–0,40. Nenhuma direção comutante.

## C — espectro com n (setor 0 defeitos, k=0, reflexão par, corte 10%, semiplano Im>0)

| modelo | matriz | dim | n | N | ⟨cos θ⟩ | lado |
|---|---|---|---|---|---|---|
| MNR (integrável) | linha-a-linha (comutante), L=14 | 5 283 | 0,001 | 1 180 | +0,028 ± 0,021 | Poisson |
| | | | 0,5 | 1 168 | +0,066 ± 0,021 | Poisson |
| | | | 1 | 1 212 | +0,037 ± 0,020 | Poisson |
| | | | √2 | 1 209 | +0,044 ± 0,020 | Poisson |
| MNR (integrável) | **diagonal (NÃO comutante)**, L=14 | 10 307 | 0,001 | 2 355 | +0,022 ± 0,015 | Poisson |
| | | | 0,5 | 2 277 | +0,048 ± 0,015 | Poisson |
| | | | 1 | 2 360 | +0,037 ± 0,015 | Poisson |
| | | | √2 | 2 383 | +0,057 ± 0,015 | Poisson |
| **cavalo** | por colunas, h=5 | 12 817 | **0,001** | 5 005 | **−0,179 ± 0,009** | repulsão |
| | | | 0,5 | 5 032 | −0,198 ± 0,009 | repulsão |
| | | | 1 (*) | 4 908 | −0,109 ± 0,010 | (*) |
| | | | √2 | 5 002 | −0,195 ± 0,009 | repulsão |
| referências | Ginibre real / Poisson real | | | 1 580 / 545 | −0,234 / +0,039 | |

(*) Em n=1 a base de conectividade não serve: a projeção conectividade → graus comuta com T, o espectro é a união de
dois blocos (armadilha de setor). O C(n=1) válido é o da base de graus (setores k=1, 2): −0,166 e −0,193.

Observação lateral: no corte, o MNR tem 1 800–3 700 autovalores reais (de ~4 200 / 8 200), o cavalo só 116–215 (de ~10 000).

**Teste de direção (item 2):** a matriz diagonal do MNR, fora da família comutante, nos mesmos pesos integráveis, dá
Poisson nos 4 valores de n, com o mesmo pipeline. A estatística enxerga a integrabilidade do MODELO mesmo por uma matriz
de transferência que não comuta com a família. Alcance honesto: a matriz diagonal é feita dos mesmos Ř integráveis; o teste
mostra que a direção de transferência não importa nesse caso, não que qualquer matriz possível do modelo daria Poisson.

## Placar ao fim do item 3 (resumido no topo)
- **A1 (cavalo, n=1, h=5):** contra — só nulos triviais. Controle (MNR) acusa o nulo extra: o teste funciona.
- **A3 (cavalo, n = 0,001 / 0,5 / √2):** contra — só nulos triviais, gap 0,28–0,40.
- **C(n=1):** contra — repulsão (−0,17 / −0,19, base de graus), controles: 6-vértices e ASEP Poisson, triangular repulsão.
- **C(n→0) (n = 0,001, e 0,5, √2):** contra — repulsão (−0,18 a −0,20 ± 0,009) contra Poisson do controle integrável
  com cruzamento no mesmo tipo de modelo (+0,02 a +0,07).
- **Direção:** o controle dá Poisson também pela matriz diagonal não comutante ⇒ o "contra" vale para o modelo de laços
  do cavalo nas famílias testadas, não só para a formulação por colunas.

Veredito: **evidência de caos espectral; sem evidência de integrabilidade** para o modelo de laços O(n) do cavalo
(2-fatores com peso n por ciclo, n ∈ {0,001; 0,5; 1; √2}) no cilindro de largura 5, nas famílias de pesos testadas.
Não é prova de não integrabilidade. Limites: só h=5 (h=6 não cabe em diagonalização densa aqui), só setor k=0 par para n≠1,
e A4/A5/B não feitos (secundários pelo adendo).
