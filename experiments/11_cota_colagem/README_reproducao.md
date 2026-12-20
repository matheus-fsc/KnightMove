# Como reproduzir cada número da nota (cota 1,942605^(n²))

A nota está em `~/Dev/knight_tour_papers/nota_colagem/nota.tex` (e `nota.pdf`). Este arquivo diz de
onde sai cada número dela. Todos os comandos rodam a partir de
`~/Dev/KnightMove/experiments/11_cota_colagem/`, salvo indicação.

Máquina usada: 16 núcleos, 15 GB de RAM, gcc 16.2.1, Python 3.14.10, Lean 4 v4.16.0 e
Mathlib v4.16.0 (commit `a6276f4c6097`).

> **Não rode build do Lean e as contagens de altura 7 ao mesmo tempo.** Cada processo h = 7 usa
> ~4,2 GB, e o build do Mathlib também é pesado.

## 0. Compilar

```sh
gcc -O3 -march=native -o tmE tmE.c -lm
gcc -O3 -o enum enum.c
```

## 1. Validação do programa (Seção 5 da nota) → `validacao.log`

| número | comando | onde está a saída |
|---|---|---|
| N(6×6) = 9862 | `./tmE 6 6 \| tail -1` (4ª coluna) | `validacao.log` |
| N(7×6) = 1 067 638 | `ulimit -v 6000000; ./tmE 7 6 \| tail -1` | `validacao.log`; = OEIS A175881 a(7). O `tmR.c` é do mesmo código-base, então não conta como independente |
| 6×n sem portas = OEIS A175881, n = 1..19 | `./tmE 6 100 > lambda6_tmE_6_100.txt` e `python3 -I confere_A175881.py` | `confere_A175881.log`: exato até n = 14; mod 2⁶⁴ e ln para n de 15 a 19 |
| 6×8 com as portas em κ = L/2 = 4: 5 385 538 | `./tmE 6 8 1 0 3 1 2 6 4 7 0 3 1 5 4 4 5 6 \| tail -1` | igual à força bruta `./enumR 6 8 1 0 3 1 2 6 4 7 0 3 1 5 4 4 5 6` → `enumR_6x8.log` (esperado: ciclos = 55488142, com as 4 = 5385538). `enumR.c` veio da revisão |
| 1228 (6×6 com as 4 portas, κ = 2) | `./tmE 6 6 1 0 3 1 2 4 4 5 0 1 1 3 4 2 5 4 \| tail -1` | `validacao.log` |
| 1228 por força bruta | `./enum 6 t6.bin` (9862 ciclos) e depois `python3 -I lema4.py` | `lema4.log` |
| colagem 3×3 blocos: 3000/3000, volta 3000/3000, 3000 distintos | `python3 -I lema4.py` | `lema4.log` |
| D(6×10), D(6×14) | `python3 -I crt.py 6 10 2`, `python3 -I crt.py 6 14 2` | `validacao.log`, `D6x10_exato.json`, `D6x14_exato.json` |

Atenção: a validação de 1228 usa κ = 2, não κ = L/2 = 3. É só um teste do programa com outras
portas. As contagens D(6×L) da tabela usam κ = L/2.

## 2. Valores exatos D(6×L) (Tabela 1 da nota)

```sh
for L in 20 30 40 60 80 100; do python3 -I crt.py 6 $L 4; done
```

- **Saída:** `passo4_h6.log` e `D6x{L}_exato.json`.
- **Tempo:** L = 100 levou 1432 s com 4 processos.
- **Conferências:** cada JSON tem `confere_mod64: true` e `erro_log` ≤ 1,2·10⁻¹³. Se alguma falhar, o
  script aborta com "FALHA NA CONFERÊNCIA".
- **Folga do produto dos primos:** de 89 a 127 bits, impressa na linha "folga" de cada rodada.
- **Primos:** os 12 primos de `primos.txt` têm 62 bits e foram testados com Miller–Rabin
  determinístico.

## 2b. Exatidão rigorosa (D < M) pela cota de Brégman–Minc → `extende_rigor.log`, `D6x{L}_rigor.json`

```sh
ulimit -v 1500000; python3 -I extende_rigor.py 10 14 20 30 40 60 80 100
```

- **Cota:** 2·D ≤ ∏_v (d_v!)^(1/d_v) =: B, a cota de Brégman–Minc, comparada só com inteiros.
- **Para L ≤ 40:** 2^64 · (primos do `crt.py`) já passa de B.
- **Para L = 60, 80 e 100:** roda o `tmE` módulo 1, 2 e 3 primos extras e confere X mod q. Esses primos
  são os seguintes abaixo dos de `primos.txt`, os mesmos que o `crt_rig.py` da revisão escolheria.
- **Depois disso:** o ponto flutuante vira só uma conferência extra.

## 3. As cotas c (truncadas) e os SHA-256 → `verifica_c.log`

```sh
python3 -I verifica_c.py
```

O script confere, só com inteiros, que `c^(6L) ≤ D < (c + 10⁻⁶)^(6L)` para o c truncado na 6ª casa.
Ele também imprime o SHA-256 da string decimal de cada D.

| L | dígitos | bits | c ≥ | SHA-256 (início) |
|---|---|---|---|---|
| 10 | 11 | 35 | 1,493126 | 38dafd14a5785270 |
| 14 | 18 | 59 | 1,622824 | 9df8e251d57d8463 |
| 20 | 29 | 95 | 1,727479 | 8caa08d2e495e585 |
| 30 | 47 | 155 | 1,814107 | 78419d559aa6e7cb |
| 40 | 65 | 215 | 1,858990 | 67787716b0095339 |
| 60 | 101 | 335 | 1,904988 | eba8873c995e91fd |
| 80 | 137 | 455 | 1,928412 | a8d4ad3516d35888 |
| **100** | **174** | **575** | **1,942605** | 94770a3fd10c898d |

## 4. Limites da construção (Discussão; evidência, não teorema)

| número | comando / arquivo |
|---|---|
| λ₆^(1/6) ≈ 2,000427 | `./tmE 6 100 > lambda6_tmE_6_100.txt` (13,5 min) e depois `python3 -I lambda6.py lambda6_tmE_6_100.txt` → `lambda6.log` |
| λ₇^(1/7) ≈ 2,098700 | `~/Dev/knight_tour/experiments/faixas_R7/lambda7_final.txt` (ajuste para n de 20 a 60; tabela em `tabela_g7.md`) |
| 8×n ≈ 2,465·10⁻⁹ · 526,46ⁿ (≈ 2,189 por casa) | Knuth, pre-fascicle 8a (versão de 4/12/2025), p. 28: <https://cs.stanford.edu/~knuth/fasc8a.pdf> |

## 5. Prova formal (Lean)

Em `~/Dev/KnightMove/formalization/lean`:

```sh
lake exe cache get
lake build                                         # log: audit_logs/lake_build_final_limpo.log
lake env lean audit_logs/AxiomsFase2.lean          # axiomas dos teoremas de Gluing → audit_logs/axioms_fase2.txt
lake env lean audit_logs/AuditAxioms.lean          # todos os teoremas → audit_logs/axioms_final.tsv
lake env lean audit_logs/PortasL100.lean           # portas para L = 100 → audit_logs/portas_L100_lean.txt
```

- **Axiomas:** todos os teoremas de `KnightTour/Gluing/` dependem só de `propext`,
  `Classical.choice` e `Quot.sound`. Nenhum usa `native_decide`.
- **Portas:** `PortasL100.lean` imprime as 4 portas e prova no kernel (`fourDoors_L100`, por
  `decide`) que elas são exatamente `{(1,0)(3,1), (2,98)(4,99), (0,49)(1,51), (4,50)(5,52)}`. Esses
  são os argumentos que o `crt.py` passa ao `tmE` para L = 100 (`audit_logs/portas_L100_crt.txt`).
- **Fora do Lean:** o valor numérico de D e a comparação final D ≥ c^(6L), que é o passo 3.

## 6. Números da literatura (não reproduzidos aqui)

| número | fonte |
|---|---|
| Ω(1,3535^(n²)), cota superior 4^(n²), (1+ε)^(n²) por Conrad et al. | Kyek–Parberry–Wegener, DAM 74 (1997), p. 172. PDF em `~/Dev/knight_tour_papers/paper/referencia/` |
| N(8) = 13 267 364 410 532 | McKay 1997, TR-CS-97-03 |
| N(10) = 107 102 835 356 258 748 693 851 520 | OEIS A001230, a(5), de Lawrence Li (dez/2026). **Conferir a data antes de submeter.** |

## Segunda máquina (só rodadas simples)
`segunda_maquina.md`: D mod 2^64 e ln D para L = 10, 14, 20, 30, 40, 60 e 100, rodados num contêiner na
nuvem (L ≤ 60 com tmF.c, L = 100 com tmE.c). Conferido em 2026-12-19 contra `D6x{L}_exato.json`: os 7 L
batem nos dois valores. As rodadas modulares não foram repetidas.

## Cota superior via permanente (2026-12-19)
`python3 -I cota_superior_permanente.py > cota_superior_permanente.log` (cerca de 70 s; gera `cota_superior_permanente.json`).
- N(h,L) ≤ pm²/2, e com o refinamento dos cantos de Schröer–Wegener, N ≤ ½ Σ_s m(s)·m(s̄).
- Validação no 8×8: pm = 2 849 759 680 e os 4 valores α₁..α₄ batem com S-W 1998; a cota dá 2,5439·10¹⁷.
- Para 6×L, a taxa por casa é 2,280014 (diferença L=90→100), contra 2,000427 dos passeios. ln(U/N) cresce cerca de 0,785 por coluna.

## Bloco 7×60 (Teorema 1′ da nota: c ≥ 2,001846 para 420 | n)
| número | comando | arquivo |
|---|---|---|
| D(7×60) (127 dígitos, 421 bits), 8 primos + mod 2^64 | `ulimit -v 6000000; python3 -I crt.py 7 60 2` (≈9,3 h, 2 processos de ~4,2 GB) | `passo5_h7_L60.log`, `D7x60_exato.json` |
| exatidão: 2 primos extras, log2 M = 684,0 > log2(B/2) = 655,7 (log2 B = 656,7) | `ulimit -v 6000000; H=7 JOBS=2 python3 -I extende_rigor.py 60` (≈1,6 h) | `extende_rigor_h7.log`, `D7x60_rigor.json` (`rigoroso: true`) |
| c ≥ 2,001846 (truncado, c^420 ≤ D < (c+1e-6)^420, só inteiros) | `python3 -I verifica_c_h7.py` | `verifica_c_h7.log` |
| portas = as do Lean (`DblockH 7 30`), axiomas padrão | `lake env lean audit_logs/PortasH7L60.lean` (em `formalization/lean`) | `audit_logs/PortasH7L60.out` |

SHA-256 da string decimal de D(7×60): `0c6104d22f161a47188db5f6b9071e428d130b39766605a0219c9c8d71ee5a70`.
O `crt.py` imprime "c ≥ 2.001847" (arredondado); o valor certificado (truncado) é 2,001846.

Força bruta 6×8 (`./enumR 6 8 1 0 3 1 2 6 4 7 0 3 1 5 4 4 5 6`, 46146 s): ciclos = 55488142, com as 4 portas = 5385538,
igual ao `tmE` (`enumR_6x8.log`).


## Revisão v1.2 (19/12/2026)

- **log₂ da cota de Brégman.** O campo `log2_bregman` dos `*_rigor.json` (e o valor impresso por `extende_rigor.py`)
  é log₂(B/2), não log₂ B. A comparação exata (2M)^lcm > B^lcm equivale a M > B/2. Valores corretos de log₂ B e
  log₂(B/2) para todos os blocos: `python3 -I log2_bregman.py` → `log2_bregman.log`.
- **Resíduos modulares.** `residuos/residuos_<h>x<L>.txt` lista, para cada bloco, todos os primos usados e o resíduo
  de D. Para os primos do CRT o resíduo é *derivado* do D reconstruído (`crt.py` não grava os resíduos brutos do tmE);
  como D < M, D é o único inteiro em [0, M) com esses resíduos, então a informação é equivalente. Para os primos
  extras o resíduo bruto do tmE está nos `*_rigor.json` (`residuo_tmE`) e o script confere que é igual a D mod q.
  Regenerar: `python3 -I residuos/gera_residuos.py`.
- **Logs.** Até a v1.1-nota o `.gitignore` (`*.log`) excluía todos os logs desta pasta; a partir da v1.2 eles estão
  no repositório (exceção no `.gitignore`). Nenhum passa de 50 kB.
