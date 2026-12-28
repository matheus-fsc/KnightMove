# 26. Cota inferior por faixas infinitas

Pergunta: o Teorema B do experimento 22 dá c = sup_{h,L≥6} N(h×L)^{1/(hL)}. Fixando a altura h e
deixando L → ∞, isso vira c ≥ (crescimento por coluna da faixa h×L)^{1/h}, sem contagem exata, sem
CRT e sem Brégman. Quanto disso dá para **certificar em inteiros**, e em que altura?

O prompt original está em `PROMPT.md`. O lema e a prova estão em `lema.md`.

## Arquivos

| arquivo | papel |
|---|---|
| `lb.c` | programa de cota em ponto flutuante recebido (cópia intacta) |
| `lbx.c` | `lb.c` + máximo de xT²/x impresso + 6º argumento que grava x e S1 em disco (diff pequeno) |
| `checador.c` | checador inteiro **separado**, escrito do zero (ver abaixo) |
| `arredonda.py` | x double → inteiros u64 (fabrica o certificado; o checador só lê inteiros) |
| `teorema_A.md` | Teorema A (limsup ≥ 2,098698 sem hipótese): prova, conferências, leitura adversarial |
| `portas.c` | inclui `checador.c` sem alterá-lo; modos `reflete`, `sigma`, `camadas`, `passeio` com arestas exigidas |
| `testa_reflexao.py` | teste geométrico da reflexão de `portas.c` contra estados recalculados das arestas |
| `resultados/teorema_A/` | logs e passeios das conferências do Teorema A |
| `confere_passeio.py` | terceira implementação, em Python, que confere o passeio explícito da condição (c) e o estado de fronteira do prefixo |
| `cota_decimal.py` | decimal certificado de (P/Q)^{1/(2h)}, conferido em inteiros exatos |
| `kaggle/pipeline.py`, `kaggle/gera_kernel.py` | pipeline completo (medir, arredondar, certificar, passeio, alcançabilidade) e gerador de kernel Kaggle |
| `curva_local.sh`, `cert_local.sh`, `mede.py` | rodadas locais (MemoryMax, uma por vez) |
| `resultados/local/`, `resultados/kaggle/` | logs de texto de todas as rodadas |
| `logs_nuvem/` | logs recebidos (a5, a6, a6f, a7) e `mold.py` |

## Tarefa 1: revisão de lb.c contra tmR.c

`tmR.c` existe (`~/Dev/knight_tour/experiments/faixas_R7/tmR.c`, idêntico ao de
`KnightMove-nota-colagem/experiments/11_cota_colagem/faixas_R7/`). A função de coluna de `lb.c` é a do
`tmR.c` com três mudanças, todas corretas para o lema:

1. o fechamento do ciclo é proibido (`continue`), em vez de marcar o bit 127; isso é a matriz T do lema;
2. `corta` no aquecimento (mantém ~K maiores pesos) e, com M > 0, também no meio da coluna; cortar
   só remove termos, então só diminui xT²;
3. depois do aquecimento, o vetor é restrito ao conjunto S da sua paridade (S0 nas colunas pares,
   S1 nas ímpares). A razão impressa ("CERT min") é min_s (x T_S T_S)(s)/x(s) com a normalização
   desfeita corretamente (`ls[0]*tot` = total da coluna ímpar × total da coluna par).

Achados menores: `Mapa S`, `temS`, `buf`, `cmp` são lixo sem uso; o campo `x` (contagem mod 2^64) não é
usado; o ramo `else if(fin[e]!=a) continue;` nunca dispara (fin[e], quando definido, é sempre ea[e]).
Nada disso afeta o resultado. O rótulo "CERT" do `lb.c` é enganoso: é ponto flutuante, não
certificado.

Reprodução: h=5 dá 1,78498 (μ = 328,345618 = 18,12031², bate com o autovalor do exp. 21);
h=6 completo dá 2,00043 (μ = 4106,49996 = 64,08198²); h=6 cortado (K=10⁵, M=3·10⁵) dá 1,87265.
Os logs da nuvem (a5, a6f, a6) batem.

## Tarefa 2: o checador inteiro

`checador.c` não copia nada de `lb.c`. Diferenças de projeto, de propósito:

- a coluna nova é processada **casa por casa** (cada casa nova escolhe 0, 1 ou 2 arestas para trás),
  não aresta por aresta;
- o estado guarda o **índice da outra ponta** de cada caminho ("mate"), não rótulos;
- pesos u128 com teste de estouro em **toda** soma e todo produto (`__builtin_*_overflow`, aborta);
- a entrada é processada em blocos, então a memória fica no tamanho do vetor;
- nenhum ponto flutuante na conferência (só em linhas marcadas "informativo").

A conferência é: z = ((x T) ∩ S1) T ∩ S, e Q·z(s) ≥ P·x(s) para todo s ∈ S, com μ = P/Q. A restrição
a S1 na coluna do meio só diminui z (observação 1 do lema). Para faixas completas, S1 = sem restrição.

Validação da dinâmica do checador (modo `conta`, com fechamento só na última casa): N(3×10)=16,
N(3×12)=176, N(5×6)=8, N(5×8)=44202, N(5×10)=13311268, N(5×12)=4557702762, N(6×5)=8, N(6×6)=9862,
N(6×7)=1067638, N(6×8)=55488142, N(6×9)=3374967940, todos iguais ao `tmR.c`. Teste negativo: com
P/Q acima do autovalor (h=5, 328,3457), o checador reprova os 38819 estados.

Conversão de formato: o checador lê os estados no formato do `lb.c`, converte para "mate" e confere que
a conversão de volta dá a mesma chave (rótulo canônico). O `confere_passeio.py` recalcula o estado a
partir das arestas, de forma independente, e também bate.

## Tarefa 3: condições (a) e (c)

- (a) Por construção: S é o conjunto de estados mantidos pelo `lb.c` na coluna `quente`, a partir do
  estado inicial, e o vetor depois só é restrito a S; logo todo s ∈ S é alcançável em exatamente
  `quente` colunas. Além disso o checador confere (a) sozinho: a partir do estado-semente s* do
  passeio explícito (alcançado na coluna a*), as camadas A_{j+1} = ((A_j T) ∩ S1) T ∩ S cobrem S
  inteiro depois de 6 a 10 colunas em todas as rodadas; para h=6 completo também por BFS sem
  restrição até a coluna 20.
- (c) O modo `passeio` acha um passeio fechado explícito cujo prefixo de a colunas termina num estado
  de S, e `confere_passeio.py` confere: ciclo hamiltoniano de saltos de cavalo, estado do prefixo igual
  ao anunciado, estado presente no certificado. Exemplos: 7×24 (a=20, b=4), 8×23 (a=20, b=3), 6×24,
  6×19, 5×26.

## Tarefas 4 e 5: resultados

"Medido" = ponto flutuante do `lbx.c`, μ^{1/(2h)} com μ = mínimo de xT²/x. "Certificado" = o checador
inteiro separado passou com μ = P/Q (Q = 10⁶) e `cota_decimal.py` conferiu o decimal em inteiros.
As cotas para c dependiam do Teorema B (exp. 22), que vale para h ≥ 6 e depende do Lema 6 da moldura,
ainda sem revisão externa; para h = 7 completo isso deixou de ser necessário (Teorema A, `teorema_A.md`,
dá o limsup sem hipótese). h = 5 só valida o código.

| h | estados em S | corte (K, M) | cota medida | cota certificada (P/Q; decimal) | checador | onde |
|---|---|---|---|---|---|---|
| 5 | 38.819 (todos) | sem corte | 1,784979 | 328343976/10⁶; 1,784978 | PASSOU | local |
| 6 | 99.191 | 10⁵, 3·10⁵ | 1,872650 | 1859841850/10⁶; 1,872648 | PASSOU | local |
| 6 | 788.219 (todos) | sem corte | 2,000427 | 4106479427/10⁶; 2,000425 | PASSOU | local |
| 7 | 99.080 | 10⁵, 4,5·10⁵ | 1,767487 | 2903912230/10⁶; 1,767485 | PASSOU | local |
| 7 | 299.755 | 3·10⁵, 1,35·10⁶ | 1,867919 | 6295232023/10⁶; 1,867918 | PASSOU | local |
| 7 | 986.356 | 10⁶, 4,5·10⁶ | 1,971716 | 13422054989/10⁶; 1,971715 | PASSOU | local |
| 7 | 1.991.270 | 2·10⁶, 9·10⁶ | 2,024489 | 19427331062/10⁶; 2,024488 | PASSOU | local |
| 7 | 7.968.473 | 8·10⁶, 3,6·10⁷ | 2,091754 | não concluído (limite de 12 h do Kaggle no passo 2) | – | Kaggle |
| **7** | **16.126.879 (todos)** | **sem corte** | **2,098700** | **32158956904/10⁶; 2,098698** | **PASSOU** | Kaggle |
| 8 | 97.160 | 10⁵, 4,5·10⁵ | 1,660598 | 3343709621/10⁶; 1,660597 | PASSOU | local |
| 8 | 293.719 | 3·10⁵, 1,35·10⁶ | 1,747735 | 7578906265/10⁶; 1,747734 | PASSOU | local |
| 8 | 986.831 | 10⁶, 4,5·10⁶ | 1,844543 (*) | 17956395000/10⁶; 1,844542 | PASSOU | local |
| 8 | 2.990.188 | 3·10⁶, 1,35·10⁷ | 1,925261 (*) | 35631275542/10⁶; 1,925260 | PASSOU | Kaggle |
| 8 | 9.957.920 | 10⁷, 4,5·10⁷ | 2,021847 (*) | não certificado: checador morto por memória (30 GB, bloco 2²⁰) | – | Kaggle |

(*) iteração não convergida em h = 8 (min/máx de xT²/x diferem 4·10⁻⁴ a 6·10⁻²); o mínimo continua
cota válida, só não é o melhor valor daquele S. Em h = 8 com 3·10⁶ estados o checador, que não corta o
meio da coluna, achou mínimo exato z/x = 38034,69 contra 35631,45 do `lb.c` cortado: a cota daquele S
seria 1,9333 por casa, mas o certificado foi emitido com o P/Q menor.

Para h = 7 completo, a iteração foi até min/máx < 1,5·10⁻¹² (pedido: < 10⁻⁵) e μ = 32159,1177 =
179,32963² bate com λ₇ = 179,3298 do `tmR.c` (faixas_R7). O certificado passou nos 16.126.879 estados,
com mínimo exato z/x = 32159,1165 (num estado de peso pequeno, efeito do arredondamento); o passeio
explícito é 7×34 (a = 30, b = 4) e S inteiro foi alcançado 8 colunas depois da semente. O modo `conta`
reproduziu N(7×6) = 1067638 e N(7×8) = 34524432316 no mesmo kernel.
O certificado (188 MB comprimido, sha256 do .gz 14517e6e...5bccfd, do .bin 9367fd6d...61433c) não
está no git; está na saída do kernel `matheusfsc/knight-cota-faixa-h7`. Tentei repetir a conferência
localmente e parei: com 5 GB de teto a máquina ficou sem a metade de RAM livre exigida para os outros
agentes. A repetição local fica pendente (precisa de ~4 a 5 GB e ~1 h).

### Curva K × cota (medida)

| K (estados mantidos) | h = 7 | h = 8 |
|---|---|---|
| 10⁵ | 1,7675 | 1,6606 |
| 3·10⁵ | 1,8679 | 1,7477 |
| 10⁶ | 1,9717 | 1,8445 (*) |
| 2·10⁶ | 2,0245 | – |
| 3·10⁶ | – | 1,9253 (*) |
| 8·10⁶ | 2,0918 | – |
| 10⁷ | – | 2,0218 (*) (crescimento do total: 2,0272) |
| todos (16,1·10⁶ em h=7; ~3·10⁸ em h=8, estimado) | 2,0987 | ~2,189 (extrapolação do Knuth, não medido) |

**Critério de parada da tarefa 5 atingido.** Com K = 10⁷, a altura 8 dá 2,022 (2,027 contando o
crescimento do total, ainda sem convergir), abaixo da cota completa de h = 7 (2,0987). Cada fator ~3
em K soma ~0,09 em h = 8; passar de 2,0987 pede algo como K ≈ 3·10⁷ a 10⁸ estados, com meio de coluna
de 10⁸ a 4·10⁸ entradas. Isso é máquina grande (e o checador precisa de blocos menores ou de
paralelismo para caber). h = 8 fica parado aqui.

### Tempos e memória

| rodada | onde | tempo | memória |
|---|---|---|---|
| lbx h=6 completo (44 colunas) | local, 1 núcleo | 457 s | 770 MB |
| lbx h=7, K=2·10⁶ | local | 686 s | 1,5 GB |
| checador h=7, K=2·10⁶ (verifica) | local, bloco 2¹⁶ | 615 s | < 4 GB (com bloco 2¹⁹ estourou 4 GB) |
| checador h=8, K=10⁶ (verifica) | local, bloco 2¹⁴ | 959 s | ~1 GB (com 2¹⁷ estourou 4 GB) |
| lbx h=7 completo (60 colunas) | Kaggle, 4 núcleos, 32 GB | 9614 s | (não medido; estimado ~8 GB) |
| checador h=7 completo (verifica) | Kaggle | 4252 s | – |
| checador h=7 completo (alcança, 4 passos duplos) | Kaggle | 12905 s | – |
| checador conta 7 8 | Kaggle | 10457 s | – |
| lbx h=8, K=10⁷ | Kaggle | 12738 s | – |
| lbx h=8, K=3·10⁶ / verifica / alcança | Kaggle | 3899 / 1864 / 1935 s | – |

O tamanho do bloco do checador (variável BLOCO, padrão 2²⁰) não muda o resultado (a conta é linear),
só tempo e memória; em h = 8 use BLOCO=16384.

## Tarefa 6: enunciado proposto para a nota (revisto em 25/12/2026)

A versão anterior desta seção enunciava a cota condicionada ao Teorema B do exp. 22 (logo ao Lema 6 da
moldura). Depois da revisão externa (`REVISAO_E_PROMPT.md`, §2) a cota não depende mais disso: basta a
colagem por quatro portas do Lean e o certificado. Prova completa, conferências e leitura adversarial em
**`teorema_A.md`**. Enunciado para a nota:

> **Teorema A (cota inferior).** limsup_{n→∞} N(n)^{1/n²} ≥ μ^{1/14} ≥ 2,098698, μ = 32158956904/10⁶.
> Sem hipótese.
>
> *Prova (resumo).* (1) Lema da faixa (`lema.md`) com a porta esquerda forçada no prefixo e a direita no
> completamento: LR(42+2k) ≥ 0,228·μ^k, onde LR(a) conta passeios de 7×a com as duas portas laterais.
> Usa (b) do certificado (checador inteiro), (a') "todo s ∈ S é alcançável por prefixos com a porta
> esquerda" (pela reflexão das linhas: σ(S) = S conferido nos 16.126.879 estados, mais a alcançabilidade
> a partir da semente do passeio 7×34) e (c') um passeio 7×34 conferido cujo completamento, a partir do
> mesmo estado s* ∈ S, contém a porta direita. (2) Bloco composto 7×a | 7×60 | 7×a com duas fusões:
> D(7×(2a+60)) ≥ LR(a)²·D(7×60), com as portas de cima e de baixo do bloco do meio em κ = a+30, e
> D(7×60) ≥ 1 por um passeio explícito conferido. (3) `knight_gluing_bound_square_H` (Lean):
> N(n) ≥ D(7×L)^{n²/(7L)} para 7 ∣ n, L ∣ n. (4) k → ∞. ∎
>
> **Teorema B (existência do limite).** lim_{n par} N(n)^{1/n²} existe e é sup_{h,L≥6} N(h×L)^{1/(hL)}.
> Prova pela moldura (exp. 22, Lema 6; adendo com três observações implícitas em
> `../22_limite_moldura/adendo_lema6.md`). Sem revisão humana externa.
>
> **Teorema C (cota superior).** limsup N(n)^{1/n²} ≤ 3,133317 (exp. 12).

Com o Teorema B, o limsup do Teorema A vira limite sobre n par; o Teorema A não usa o B.

## O que é provado, medido e conjectura

- **Provado, sem hipótese (texto + Lean + certificado):** Teorema A, limsup ≥ 2,098698. Partes:
  colagem e fusão em Lean (main, sem sorry); lema da faixa com portas e bloco composto por escrito
  (`teorema_A.md`, sem revisão externa); (b) e a alcançabilidade a partir de s* pelo checador inteiro
  (Kaggle); σ(S) = S, a semântica de σ, o passeio com a porta direita e a testemunha de D(7×60) ≥ 1
  conferidos localmente em 25/12/2026 (`portas.c`, `testa_reflexao.py`, `confere_passeio.py`, logs em
  `resultados/teorema_A/`). Melhora 2,001846 (Corolário C do exp. 22) e 2,01466 (N(7×60), empírico).
- **Provado (com certificado inteiro):** o lema da faixa; as desigualdades (b) dos certificados da
  tabela; as condições (a) e (c) de cada rodada certificada; portanto N(h×L) cresce pelo menos como
  μ^{L/2} nas faixas h = 6, 7, 8 com os μ da tabela.
- **Provado pela moldura (Teorema B, formalizado em Lean em 28/12/2026):** o limite sobre n par existe; com ele
  c = lim ≥ 2,098698.
- **Não conferido localmente:** a alcançabilidade de S a partir de uma semente com a porta esquerda sem
  passar pela reflexão (tentada: morta por memória no 3º passo duplo com 5 GB). Não é necessária.
- **Medido (double, não certificado):** h = 7 com K = 8·10⁶ (2,0918); h = 8 com K = 10⁷ (≥ 2,0218).
- **Conjectura/extrapolação:** h = 8 completo ≈ 2,189 (Knuth, 526,46 por coluna); não medido aqui.
- **Prior art:** o método é a cota de Collatz–Wielandt para o raio espectral de uma matriz de
  transferência; nada de novo no método. `docs/prior-art.md` não lista cotas inferiores por matriz de
  transferência para a constante dos passeios; não fiz busca bibliográfica além disso, então não
  reivindico novidade do número.

## Veredito

A faixa infinita funciona e é muito mais barata que a contagem exata: em h = 7, com todos os estados,
o certificado inteiro passou e dá **limsup N(n)^{1/n²} ≥ 2,098698 sem hipótese** (Teorema A,
`teorema_A.md`): a cota não depende mais do Lema 6 da moldura, só da colagem do Lean e do certificado,
mais três conferências novas (reflexão de S, porta direita, D(7×60) ≥ 1), todas passaram. O Teorema B
(limite, pela moldura) e o Teorema C (cota superior 3,133317) completam o enunciado. Falta revisão humana
da redação de `teorema_A.md` (passos 1 e 2) e do modelo de T no `checador.c`. A altura 8 cortada **não**
passa de 2,0987 com 10⁷ estados (2,022): é resultado negativo para esta máquina, e h = 8 pede máquina
grande.

**Versão da faixa em Lean (28/12/2026).** `formalization/lean/KnightTour/TeoremaA/` prova que um certificado
(`Certificado`) de altura h ≥ 6 dá c ≥ μ^{1/(2h)}, pelo Teorema B. O certificado é hipótese. `testa_T.py` transcreve as
definições do Lean em Python e reproduz N(3×10), N(3×12), N(3×14), N(5×6) e N(5×8)
(`python3 testa_T.py 5 6 1 8`; o 5×8 leva alguns minutos).
