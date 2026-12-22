# 12 — Cota SUPERIOR para c = limsup N(n)^{1/n²}

Pacote recebido em `~/Downloads/cota_superior.tar.gz` (19/12/2026); instruções em `PROMPT.md`.
Fontes originais sem alteração: `SHA256SUMS.orig` (cotasup.c = `065ac9f7a1de9feb9bf775c63e118987c90612ff47ed488f6e6453e61b434afe`).

Compilação (gcc 16.2.1):
```
gcc -O3 -march=native -frounding-math -o cotasup cotasup.c -lm   # nunca -ffast-math
gcc -O3 -o fmaxtest fmaxtest.c -lm
gcc -O3 -march=native -o fmaxw fmaxw.c -lm
```

## Validações
| teste | comando | resultado | log |
|---|---|---|---|
| V1 (exato, cortes vazios) | `./fmaxtest m n 2` para 5×6, 6×6, 6×8, 5×10 | ln = 5.783825, 10.497808, 18.962351, 17.540518 (batem com o PROMPT) | este README |
| V1 independente | `python3 -I conta2f.py m n` (inteiros, outra implementação) | #2F = 325, 36236, 171887538, 41471560 | `V1_conta2f.log` |
| sanduíche força bruta | `python3 -I sanduiche_bruto.py m n θ` | Bglob ≤ DP_max ≤ DP_sum = Bsum em 4×3 e 5×3 (4×4 excede 600 s em Python) | `sanduiche_bruto.log` |
| V2 | `./cotasup 6 60 0.765625 0.6875 0.765625` | λ_cert = 1133.359240468, 3.228950/casa, fantasma>0, 0 violações, 17 s, 51 MB | `V2_V3.log` |
| V3 | `./cotasup 6 60 1 1 1` | λ_cert = 1508.302265369 (≥ 1508), 3.386476/casa | `V2_V3.log` |
| V4 (implementação independente) | `python3 -I cotasup_indep.py m cols θ --exato` (Python + scipy, sem código do cotasup.c) | mesmos suportes e λ_float em m=4,5,6; certificado em **frações exatas**: λ ≤ 132.927104 / 379.192524 / 1113.609311 → 3.395498 / 3.279231 / 3.219503 por casa. m=7,8 não cabem (memória) | `cotasup_indep.log` |

## Certificados
| m | θ | λ_float | λ_cert | por casa | estados | tempo | pico RSS | log |
|---|---|---|---|---|---|---|---|---|
| 4 | (43,46,43)/64 | 132.927104 | 132.927138880 | 3.395498 | 14 784 | 1.5 s | 12 MB | `cert_m4_m5.log` |
| 5 | (42,44,42)/64 | 379.192526 | 379.192629432 | 3.279231 | 130 763 | 18.9 s | 12 MB | `cert_m4_m5.log` |
| 6 | (49,44,49)/64 | 1133.358747 | 1133.359240468 | 3.228950 | 1 205 595 | 17.2 s | 51 MB | `V2_V3.log` |
| 6 | (42,43,42)/64 (opt.py 6 40) | 1113.600168 | 1113.600592582 | **3.219499** | 1 205 595 | 101 s | 51 MB | `cert_m6_opt.log`, `opt_m6.log` |
| 7 | (41,44,41)/64 (opt.py 7 20) | 3301.925383 | 3301.926655350 | 3.181860 | 10 902 452 | 224 s | 440 MB | `T1_T2.log`, `cert_m7_c80.out`, `opt_m7.log` |
| 8 | (41,44,41)/64 (θ de m=7) | 9802.423739 | 9802.431078388 | **3.154400** | 98 119 397 | 2028 s | 3.9 GB | `T1_T2.log`, `cert_m8_c60.out` |

m=4 e m=5: θ otimizados aqui (`opt_m4_m5.log`), melhores que os da tabela da nuvem (3.423901 e 3.308292).

`roda_T1_T2.sh` espera o fim da cadeia h=7 L=60 (pid 206124 = extende_rigor H=7) e então roda
T1 (otimiza m=7, certifica com θ diádicos, repete com 400 colunas se λ_cert > 1.001·λ_float) e
T2 (m=8, só se houver ≥ 7.5 GB livres). Saída em `T1_T2.log`, `cert_m7_*.out`, `cert_m8_*.out`.

## Cotas genéricas (T3)
`python3 -I cotas_genericas.py` → `cotas_genericas.log`.
- Feder–Subi, ECCC TR07-063 (2007), **Teorema 3** (também no TR08-087; publicado em Inform. Process. Lett. 109 (2009) 267–272,
  doi:10.1016/j.ipl.2008.10.015): grafo bipartido **d-regular** com n vértices, #ciclos hamiltonianos ≤ (d!)^{n/2d}((d−1)!)^{n/(2(d−1))}/2.
  O mesmo argumento vale com graus d_v (Brégman por vértice), que é o que a nota usa.
  O Teorema 2 deles dá ainda H ≤ M²/4 se |U| é par (melhora por 2 a cota M²/2 de Clark 2000).
- Constante para d=8: **3.567010…** (verificado em inteiros: 3.5670 < c < 3.5671).
  **O PROMPT diz 3.5669: está errado na 4ª casa.**
- n=8: Feder–Subi com graus reais 4.54e23; Brégman 1.28e26; KPW 1.148e26; Schröer–Wegener 2.544e17.
- Nenhuma cota superior específica para passeios do cavalo melhor que 4^{n²} encontrada (Scopus 19/12, WoS 18–19/12, busca web 19/12).

Cota por casa: o `por_casa_cert` que o programa imprime é arredondado ao mais próximo (em m=4 dá 3.395497 < valor real).
Os valores da tabela vêm de `python3 -I arredonda_por_casa.py` (frações exatas, arredondado para cima) → `arredonda_por_casa.log`.

## V5 — certificado em aritmética inteira (2026-12-19)

- `cotasup_exportw.c` = `cotasup.c` + 1 linha que grava o w (variável `WOUT`); reproduz o λ_cert exatamente.
- `verifica_inteiro.c` (gcc -O3 -march=native, -lgmp): lê w, representa cada float EXATAMENTE como inteiro w·2^E (E=0 → automático),
  pesos por linha multiplicados por denominador comum (64, 41, 11), aplica G uma vez em `__int128` com guardas de estouro,
  compara G(w)·Q ≤ P·Ktot·w com GMP. Sem ponto flutuante na prova.
- Resultado (`verifica_inteiro_alvo.log`): G(w) ≤ (λ_cert + 1e-9)·w em todos os estados, w(fantasma)>0, 0 violações, para m=4,5,6,7,8
  com os Θ da tabela. m=8: 270 s, 6,4 GB.
- Atenção: com E=36 fixo (`ceil`), o arredondamento das entradas pequenas de w dá λ um pouco maior (m=8: 9804.35) — não é erro, é perturbação do w.
- Ressalva: o checador foi escrito pelo mesmo assistente depois de ler o cotasup.c; código separado, mas não leitura independente do método.
- Reprodução em 2ª máquina (revisor, nuvem): m=7 λ_cert=3301.926845, mesmo suporte e por casa; m=8 pendente.

## V6: m = 9 com cotasup_omp.c no Kaggle (19 a 20/12/2026)

- `cotasup_omp.c` (SHA-256 3e3051a4…f6a8): mesmo operador do cotasup.c em forma de "puxar" (gather), OpenMP,
  ~23 GB para m = 9. Validação local m = 4..8 (`valida_omp.log`): mesmo suporte e λ_float do cotasup.c, e todos os
  certificados aprovados no checador inteiro V5.
- Kaggle (4 núcleos, 31 GB, notebook `kaggle/cotasup_m9.ipynb`): m = 6 e 8 idênticos aos locais; m = 9 com
  Θ = (41,44,41)/64: λ_cert = 29109.708078411, suporte 883 196 190, 0 violações, w(fantasma) > 0, 3,8 h
  (`resultado_m9_kaggle.log`). Por casa, arredondado para cima: **3.133317 < π**.
- Ressalva (superada pelo V7): o w desta rodada não foi exportado e o V5 não cabe na memória para m = 9.
- Curiosidade (não usada na nota): `faixa2f.c` dá a taxa dos 2-fatores em faixas sem cortes, cota inferior para a
  constante dos 2-fatores F: 2.219546 em m = 8 (`faixa2f.log`). Junto com a cota superior, 2.22 ≤ F ≤ 3.1333.

## V7: m = 9 checado em inteiros (21/12/2026) — pasta `v7_m9/`

- `cotasup_omp.c` (inalterado) rodado de novo no Kaggle com `WOUT=w9.f32`: mesmo suporte, mesmo
  λ_cert = 29109.708078411 (`v7_m9/kaggle_v2/resultado_m9.log`); SHA-256 do w: `6cde20d0…d0db` (`w9.sha256`).
  O w9.f32 (4,65 GB) não está no repositório; o notebook `kaggle/cotasup_m9_cert.ipynb` o regenera (~4 h).
- Dois checadores escritos a partir da Definição def:G, sem ler cotasup*.c nem verifica_inteiro.c (README de `v7_m9/`):
  - `cert_dbl.c` (double, FE_UPWARD por thread): CERTIFICADO OK com λ = 29109.708078411 e com 29109.708079
    (`v7_m9/kaggle_v2/cert_dbl_m9.log`).
  - `cert_intNB.c` (inteiros exatos: W = ⌈w·2^60⌉, passos arredondados para cima em inteiros de 80 bits, Q·G(W) ≤ P·W):
    CERTIFICADO OK nos 5 alvos, inclusive λ_cert exato e 29109.708079 (`v7_m9/kaggle_intNB/cert_intNB_m9.log`;
    notebook `kaggle/m9_intNB/`). A faixa de w em m = 9 é de 51 bits.
  - `cert_int64.c` (W em 32 bits, K = 30) FALHA em m = 8 e m = 9 por resolução (`v7_m9/kaggle_v2/cert_int64_m9.log`);
    por isso o cert_intNB.
- Validação do cert_intNB com w novos: m = 6, 7 no λ_cert exato; m = 8 em λ_cert·(1+10⁻⁶) (no λ_cert exato do m = 8,
  ele e o cert_dbl acusam os mesmos 2 estados no limite da 13ª casa) — `v7_m9/valida_cert_intNB*.log`.
- Com isso a linha m = 9 da Tabela fica checada em inteiros como m ≤ 8: **limsup N(n)^{1/n²} ≤ 3.133317 < π**.
