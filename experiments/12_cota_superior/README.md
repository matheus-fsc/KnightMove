# 12 — Cota SUPERIOR para c = limsup N(n)^{1/n²}

Pacote `cota_superior` (19/12/2026): instruções originais em `PROMPT.md`.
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

## Veredito
**Positivo.** limsup N(n)^{1/n²} ≤ **3,154400** (m = 8, θ = (41,44,41)/64), certificado com arredondamento para cima
e validado contra contagens exatas independentes (V1) e força bruta (sanduíche). Abaixo da cota genérica
3,5671 (argumento de Feder–Subi), que por sua vez melhora o 4 de KPW 1997. Na literatura consultada não achamos
cota superior melhor. Limites: a cota conta 2-fatores, não passeios, e maximiza o corte de cima vértice a
vértice; a memória cresce como 3^(2m+1), então m = 9 (~51 GB) já não cabe numa máquina de 16 GB.
