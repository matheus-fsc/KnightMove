# 19. Reencaixe: Gibbs por bloco sobre tours do cavalo (resultado NEGATIVO)

**Pergunta.** A cadeia de flips (`KnightMove-cadeia/experiments/10_cadeia_flips/cadeia_numba.py`)
troca 2 ou 3 arestas por flip aceito, e o 10/VALIDOS.md concluiu que o ganho só pode vir de
movimentos maiores. Um movimento de **reencaixe** mistura mais barato, em segundos por amostra
efetivamente independente? Nele se congela o tour fora de uma janela W e se reamostra
**uniformemente**, entre todos os preenchimentos de W que dão um tour só, um preenchimento novo.

**Resposta: não, em nenhum dos tamanhos medidos; entre as rotas testadas, os flips seguem como a melhor navegação local.** O reencaixe está correto: ele bate com a
uniforme exata no 6×6 e com as marginais exatas no 6×40. Mas fica **20 a 150 vezes mais lento
que os flips** na melhor janela, e mais lento ainda nas janelas maiores. No 6×L, para muitas
amostras, o sorteador exato do 15 é melhor que as duas cadeias.

## O movimento

- **Janela e arestas livres.** A janela W é escolhida uniformemente, sem olhar o estado. Pode ser
  uma faixa de c colunas com todas as linhas, no 6×L, ou um quadrado k×k, no n×n. São livres
  todas as arestas do grafo do cavalo com pelo menos uma ponta em W. As outras ficam congeladas.
- **Contorno.** As arestas congeladas do tour formam caminhos cujas pontas são as casas de grau
  menor que 2. O pareamento dessas pontas sai de uma caminhada pelo tour.
- **Sorteio.** Sorteia-se uniformemente um conjunto de arestas livres que dá grau 2 em toda casa e
  fecha os caminhos num ciclo só.
- **Estacionariedade.** Cada janela é uma projeção sobre a uniforme condicionada (heat bath), e a
  janela não depende do estado. Por isso a uniforme é estacionária e a cadeia é reversível.

### Duas implementações

- **Primeira, por matriz de transferência local** (`reencaixe.c`). Os estados e transições de
  `15_amostrador_exato/amostrador.c` foram copiados para um arquivo novo. O amostrador não aceita
  arestas forçadas, e o `tmE.c` aceita. As condições de contorno são novas:
  - estado inicial com os graus e o pareamento dos caminhos congelados à esquerda;
  - arestas forçadas entre as colunas a+c e a+c+1;
  - poda pela capacidade de grau das casas da fronteira final;
  - teste final: o estado, alternado com o pareamento dos caminhos da direita, tem de dar um só
    ciclo.

  Ela é correta (`VERIFICA=1`, tour conferido após cada movimento), mas é **inviável**. A passada
  para frente parte de um estado só e não enxerga o contorno da direita. Por isso expande quase
  tanto quanto o amostrador global, e cada movimento repete esse custo sem amortizar:

  | 6×L, c | estados por movimento | tempo por movimento |
  |---|---|---|
  | 6×6, c = 2 | 1,06 M | 210 ms |
  | 6×20, c = 2 | 2,4 M | 0,29 s |
  | 6×20, c = 4 | 18,6 M | 2,4 s |
  | 6×20, c = 6 | 43–62 M | 5,6–8,4 s (≈ 10^9 preenchimentos) |
  | 6×20, c = 8 | não coube em 4 GB | n/a |

- **Segunda, por busca** (`reencaixe_busca.c`). É a usada nas medições. Enumera todos os
  preenchimentos por busca com retrocesso: o *multi-path method* de Rubin e Kocay, o mesmo de
  `core/knight_tours.py`. A cada nó escolhe a casa com menor folga e ramifica em incluir ou excluir
  uma aresta. O vetor de pontas `mate[]` proíbe fechar um ciclo antes da hora. Entre as soluções,
  escolhe uma por **amostragem de reservatório**: a k-ésima substitui a escolhida com
  probabilidade 1/k, com inteiro uniforme exato. O custo é proporcional ao número de
  preenchimentos, que cresce exponencialmente com a área da janela: log(preenchimentos) é cerca de
  4,4 com c = 2 no 6×20, 8,2 com c = 3 e 12,2 com c = 4. A mesma implementação serve para faixas e
  para janelas k×k em n×n.

## Validação

**6×6, contra a uniforme exata sobre os 9862 tours** (`valida_6x6.py`, `valida_6x6_c2.json`).
Foram usadas 4 cadeias com c = 2 e 1,2 M movimentos cada, com um registro a cada 60 movimentos
(≈ 3 t_rel), num total de 80 000 amostras:

| | reencaixe c = 2 | i.i.d. ideal / exato |
|---|---|---|
| amostras fora dos 9862 | 0 | |
| χ² por tour (9861 gl) | 9945,6 (p = 0,27) | |
| TV | 0,1403 | 0,1393 ± 0,0009 |
| marginais por aresta | max \|z\| = 2,94; 2,8 % com \|z\| > 2 | |
| cruzamentos X | 57,830 (z = +0,50) | 57,826 |

**Mistura exata no 6×6** (`analise_exata_6x6.py` e `analise_janelas_kxk_6x6.py`). Sem
amostragem: lacuna espectral e τ_int exatos (por CG) da matriz de transição completa nos 9862
tours.

| movimento | componentes | t_rel | pior τ_int | custo por passo | **por amostra independente** |
|---|---|---|---|---|---|
| flips (proposta) | 1 | 1120,5 propostas | 1030 propostas | 0,023 µs (VALIDOS.md) | **24 µs** |
| faixa c = 1 | **3814 (redutível)** | n/a | n/a | 1,4 µs | n/a |
| faixa c = 2 | 1 | 18,6 mov. | 11,9 mov. | 50 µs | 600 µs |
| faixa c = 3 | 1 | 5,0 | 3,96 | 794 µs | 3,1 ms |
| faixa c = 4 | 1 | 2,0 | 2,06 | > 2,5 ms | > 5 ms |
| janela 2×2 | **5957 (redutível)** | n/a | n/a | n/a | n/a |
| janela 3×3 | 1 | 40,9 | 34,5 | 14 µs | 480 µs |
| janela 4×4 | 1 | 3,5 | 4,19 | 505 µs | 2,1 ms |

O t_rel dos flips, 1120,5, reproduz o 1121 de `14_geometria_flips`. Janelas pequenas demais não
ligam os tours: c = 1 e 2×2 são redutíveis.

**6×20 e 6×40, contra o sorteador exato** (`valida_marginais.py`, `resultados/valida_marginais_*`).
As marginais exatas de todas as arestas saem do `amostrador.c`. O erro vem de médias por lotes, 40
lotes. Com c = 2:

| | 6×20 | 6×40 |
|---|---|---|
| χ²/gl das marginais | 0,90 (324 arestas) | 0,98 (684 arestas) |
| \|z\| > 3 | 0,9 % | 0,3 % (max 4,7) |
| deitadas | z = −1,47 | z = +0,01 |
| X vs amostras exatas do 15 | 173,89 vs 173,72 ± 0,19 (z = +0,87) | 339,96 vs 339,95 ± 0,06 (z = +0,12) |

O max |z| = 4,7 entre 684 arestas é compatível com a cauda t de 39 gl das médias por lotes. A
cadeia de flips, avaliada do mesmo jeito, deu max |z| = 3,85 e χ²/gl = 1,08.

## Comparação: segundos por amostra efetivamente independente

Condições da medição:

- 1 thread, na mesma máquina (i7-13620H), com outros agentes rodando. Por isso os tempos oscilam
  cerca de 10–20 %, e o amostrador do 6×40 levou quase o dobro do registrado no 15.
- Observáveis iguais nas duas cadeias (`comum.py`): número de arestas deitadas (|Δcoluna| = 2),
  número de cruzamentos X e 6 arestas fixas.
- τ_int pela janela de Sokal, com os 10 % iniciais descartados. O pior observável é multiplicado
  pelo tempo por passo.
- Duas cadeias por linha, começando de tours exatos do 15 (6×L) ou do solver (n×n).
- Arquivos: `resultados/tau_*.json` e `resultados/execucoes.json`.

| tabuleiro | método | custo por passo | pior τ_int (passos) | **s por amostra independente** | vs flips |
|---|---|---|---|---|---|
| 6×20 | flips | 0,033 µs | 3515 propostas | **116 µs** | 1 |
| 6×20 | reencaixe c = 2 | 412 µs | 43,4 | 17,9 ms | 154× |
| 6×20 | reencaixe c = 3 | 22,7 ms | 16,2 (139 τ/cadeia) | 0,37 s | 3200× |
| 6×20 | reencaixe c = 4 | 0,93 s (busca), 2,4 s (TM) | ≥ 1 | ≥ 0,93 s | ≥ 8000× |
| 6×20 | reencaixe c = 6 | 5,6–8,4 s (TM) | ≥ 1 | ≥ 5,6 s | ≥ 5×10⁴× |
| 6×20 | reencaixe c = 8 | não coube em 4 GB | n/a | n/a | n/a |
| 6×20 | sorteio exato (15) | 168 s fixos + 12 µs por amostra | 0 | 16,8 ms (S = 10⁴); 180 µs (10⁶); 29 µs (10⁷) | 0,25× a 145× |
| 6×40 | flips | 0,043 µs | 7799 propostas | **337 µs** | 1 |
| 6×40 | reencaixe c = 2 | 484 µs | 81,5 | 39,5 ms | 117× |
| 6×40 | reencaixe c = 3 | 31,7 ms | ≈ 83 (só 24 τ/cadeia; grosseiro) | ≈ 2,6 s | ≈ 8000× |
| 6×40 | sorteio exato (15) | 552 s fixos (295 s no 15) + 24 µs | 0 | 55 ms (10⁴); 0,58 ms (10⁶); 79 µs (10⁷) | 0,23× a 160× |
| 8×8 | flips | 0,034 µs | 1796 propostas | **62 µs** | 1 |
| 8×8 | reencaixe 3×3 | 24,5 µs | 51,3 | 1,26 ms | 20× |
| 8×8 | reencaixe 4×4 | 2,9 ms | 11,3 | 33 ms | 530× |
| 8×8 | reencaixe 5×5 | > 2,5 s | n/a | > 2,5 s | n/a |
| 8×8 | reencaixe faixa 8×2 | 6,3 ms | não medido | n/a | n/a |
| 10×10 | flips | 0,038 µs | 3598 propostas | **135 µs** | 1 |
| 10×10 | reencaixe 3×3 | 28,7 µs | 92,7 | 2,66 ms | 20× |

**Custo do sorteio exato.**

- A parte fixa são as três passadas medidas nesta sessão.
- O custo marginal é cerca de 0,6 µs por coluna e por amostra. Ele foi medido no 6×10 como a
  diferença entre S = 8 e S = 300 000 na passada 3.
- A memória das amostras é 8·⌈18L/64⌉ bytes cada (96 B no 6×40), então 10⁷ amostras cabem em
  cerca de 1 GB.
- O sorteio exato passa a ganhar dos flips com cerca de 1,5×10⁶ amostras no 6×20 e com
  0,9–1,8×10⁶ no 6×40, conforme a carga da máquina.
- Ele ganha **sempre** do reencaixe, a partir de S ≈ 10⁴.

## Por que o reencaixe perde

1. **Por movimento, mistura como um flip aceito.**
   - No 10×10, τ vale 74 flips aceitos (3598 × 2,05 %), contra 93 movimentos 3×3.
   - No 6×40, vale 190 flips aceitos, contra 82 movimentos com c = 2, cada um trocando 6,9
     arestas.
   - A janela mexe em mais arestas, mas, pelos τ medidos, o efeito equivale a um ou poucos flips
     aceitos. E um flip aceito custa só 1,6–2 µs, contando as ~50 propostas rejeitadas a 30–40 ns
     cada.
2. **O custo cresce exponencialmente com a área da janela, e τ cai devagar.**
   - Na busca, o custo é proporcional ao número de preenchimentos, que vai de e^{4,4} a e^{12}
     quando c vai de 2 a 4 no 6×20.
   - Na matriz de transferência, o custo é proporcional aos estados da fronteira, que chegam a
     10⁶–10⁷ por movimento.
   - Enquanto isso, τ em movimentos cai só de 43 para 16 de c = 2 para c = 3 no 6×20. Em
     varreduras, τ × c / L fica quase constante (≈ 4 com c = 2).
   - Para empatar com os flips no 6×40, um movimento com c = 2 teria de custar ≈ 4 µs, mas
     custa 484 µs e enumera em média e^{4,8} ≈ 120 preenchimentos.
3. **As janelas pequenas, que seriam baratas, são redutíveis.** No 6×6, faixas de 1 coluna dão
   3814 componentes e janelas 2×2 dão 5957. A menor janela que liga tudo no 6×6 (faixa de 2 ou
   quadrado 3×3) já custa 14–50 µs.
4. **A matriz de transferência local não amortiza.** Uma janela de c colunas custa quase o mesmo
   que c colunas do amostrador global, que faz uma vez só e depois sorteia cada amostra
   independente por cerca de 0,6 µs por coluna. Dentro da faixa, o próprio reencaixe é um
   amostrador exato pior.

## n×n: viabilidade

- **Funciona**, com prova de conceito no 8×8 e no 10×10. A busca não depende da altura da faixa,
  então janelas k×k dentro de um n×n rodam sem mudança, e o 8×8, onde o sorteador global não cabe,
  não é obstáculo. As médias dos observáveis concordam com as dos flips: deitadas 31,97 contra
  32,00 e X 94,61 contra 94,60 no 8×8; 49,99 contra 50,00 e 142,10 contra 142,10 no 10×10.
- **Mas não vale a pena:**
  - janelas 3×3 ficam 20× atrás dos flips no 8×8 e no 10×10;
  - janelas 4×4 ficam 530× atrás;
  - janelas 5×5 passam de 2,5 s por movimento.
- **A ergodicidade das janelas 3×3 no 8×8 e no 10×10 não está provada.** Só no 6×6 ela foi
  verificada exatamente. As duas cadeias concordarem é evidência, não prova.
- **Única vantagem qualitativa possível, não testada.** Uma janela grande ocasional pode ligar
  componentes que os flips não ligam: o 5×6 tem 8 tours em 2 grupos sob flips. Como movimento de
  manutenção raro, misturado aos flips, o reencaixe custaria pouco no total. Isso é sugestão, não
  resultado.

## Prior art

- **Gibbs por bloco (heat bath em bloco) é técnica padrão de MCMC.** Ver, por exemplo, Sokal,
  *Monte Carlo methods in statistical mechanics* (notas de 1989/1996), e Liu, *Monte Carlo
  Strategies in Scientific Computing* (2001). Também é padrão reamostrar um bloco exatamente por
  enumeração ou por matriz de transferência local, como em modelos de laços e dímeros.
  **Não há novidade no método.**
- **Ciclos e caminhos hamiltonianos em redes como polímeros compactos:**
  - Mansfield (1982) introduziu o movimento *backbite* para caminhos hamiltonianos (cadeias
    compactas) na rede quadrada;
  - Oberdorf, Ferguson, Jacobsen e Kondev (2006), *Secondary structures in long compact polymers*
    (Phys. Rev. E), usaram backbite em grande escala;
  - Jacobsen e colaboradores contaram ciclos e caminhos hamiltonianos por matriz de transferência
    (por exemplo Jacobsen, J. Phys. A 2007).

  Nesses trabalhos o grafo é a rede quadrada, não o grafo do cavalo. As referências foram citadas
  de memória, sem conferir texto ou números, e nenhuma delas aparece em `docs/prior-art.md`. As
  outras peças são do repositório e já são prior art: os flips por face (Sheffield 2000), o
  multi-path method (Rubin 1974, Kocay 1992) e o sorteio recursivo de Nijenhuis–Wilf (15).
- **Não procurei** um trabalho específico de reencaixe em tours do cavalo. O resultado aqui é uma
  medição de custo, não uma reivindicação.

## Arquivos

| arquivo | o que é |
|---|---|
| `reencaixe_busca.c` | reencaixe por busca e reservatório; faixas c e janelas k×k; `VERIFICA=1` confere o ciclo a cada movimento |
| `reencaixe.c` | reencaixe por matriz de transferência local (6×L); correto e inviável, mantido como registro do negativo |
| `comum.py` | numeração de arestas, leitura das máscaras, observáveis e τ_int (Sokal) |
| `flips_ret.py` | a cadeia de flips atual em R×L, importando `Cadeias` e `_corre_mascaras` de `cadeia_numba.py` sem alterá-lo |
| `analise_exata_6x6.py` → `analise_exata_6x6.json` | t_rel e τ_int exatos no 6×6: faixas c = 1..5 e flips |
| `analise_janelas_kxk_6x6.py` → `analise_janelas_kxk_6x6.json` | o mesmo para janelas k×k, k = 2..5 |
| `valida_6x6.py` → `valida_6x6_c2.json` | χ² por tour, TV e marginais no 6×6 |
| `valida_marginais.py` → `resultados/valida_marginais_*.json` | marginais exatas do 6×20 e do 6×40 |
| `mede_tau.py` → `resultados/tau_*.json` | τ_int e segundos por amostra independente |
| `resultados/execucoes.json` | saídas de tempo de todas as execuções, incluindo as que não terminaram |

Binários, máscaras e tours iniciais ficaram em `/tmp/claude-1000/s/148765434146/scratchpad/r19/`.

```sh
gcc -O3 -march=native -o rb reencaixe_busca.c -lm
./rb 6 40 6 2 0 0 1 x arestas.txt                          # tabela de arestas
./rb 6 40 6 2 120000 2 71 tour_inicial.txt saida.bin       # R L k c movimentos a_cada semente
python mede_tau.py 6 40 rotulo 4.84e-4 2 saida.bin
```

## Limitações

- **Carga da máquina.** Os tempos foram medidos com outros agentes rodando, com oscilação de 10–20 %
  entre execuções iguais. As razões de 20× a 150× são muito maiores que esse ruído.
- **Estimativas fracas.** O τ do c = 3 no 6×40 tem só 24 τ por cadeia. Para c ≥ 4 no 6×L e 5×5 no
  8×8, há só cota inferior (τ ≥ 1 movimento).
- **Implementação da matriz de transferência.** Uma versão bidirecional (encontro no meio),
  podando pelos dois contornos, reduziria muito os estados. Não foi feita. Pelo item 2 de "Por que
  o reencaixe perde", ela teria de chegar a ~4 µs por movimento para empatar, o que exigiria
  ~100 estados por movimento. É implausível com ~e^{4,8} preenchimentos.
- **Ergodicidade.** A dos flips no 6×L e no n×n continua sem prova, como no 10. A das janelas 3×3
  no 8×8 e no 10×10 também.

## Veredito

**Negativo.** Os flips seguem como **a melhor navegação local entre as
testadas** (flips, reencaixe por matriz de transferência local e reencaixe por
busca). Isso não quer dizer que sejam a melhor possível: três rotas falharem
não prova que não há outra. (Redação ajustada em 24/12/2026, por sugestão da
auditoria externa.)

- O reencaixe (Gibbs por bloco) está correto: χ² por tour com p = 0,27 e TV igual à do i.i.d. no
  6×6, e marginais exatas no 6×20 e no 6×40.
- Mas custa, por amostra independente, **20× (janela 3×3 no 8×8 e no 10×10) a 150× (c = 2 no
  6×20) mais que os flips**, e milhares de vezes mais com janelas maiores.
- No 6×L, quem precisa de muitas amostras deve usar o **sorteador exato do 15**, que ganha das duas
  cadeias a partir de ~10⁶ amostras e do reencaixe a partir de ~10⁴.
- No n×n o reencaixe é viável, inclusive no 8×8 onde o sorteador global não cabe, mas não compensa.
- O motivo é estrutural:
  - um movimento de reencaixe mistura como um ou poucos flips aceitos;
  - o custo para sortear exatamente dentro da janela cresce exponencialmente com a área dela;
  - a rejeição dos flips custa quase nada (30–40 ns).
- Fica de pé só a sugestão, não testada, de usar janelas grandes raras para garantir conexidade
  onde os flips não ligam os tours.
