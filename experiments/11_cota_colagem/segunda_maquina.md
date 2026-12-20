# Reprodução em segunda máquina (rodadas simples: D mod 2^64 e ln D)

Máquina: contêiner Linux na nuvem, Intel Xeon @ 2,10 GHz, 2 núcleos, gcc 13.3.0 (Ubuntu 24.04), kernel 6.18.
Programa: L = 10–60 rodados em 13/12/2026 com tmF.c (o predecessor direto do tmE.c: mesma lógica de
arestas forçadas, sem a opção PMOD); L = 100 rodado em 18/12/2026 com tmE.c, sem PMOD.
Portas: as mesmas do crt.py (κ = L/2). Compilação: gcc -O3 -march=native.
Não foram repetidas as rodadas modulares; só a rodada simples (contagem mod 2^64 e log em ponto flutuante).

| L | ln D (nuvem) | ln D (exato) | D mod 2^64 (nuvem) | confere com o D exato |
|---|---|---|---|---|
| 10 | 24.052332479231 | 24.052332479231 | 27912277402 | sim |
| 14 | 40.670100838137 | 40.670100838137 | 460045060928616576 | sim |
| 20 | 65.599612051551 | 65.599612051551 | 10853788340180082699 | sim |
| 30 | 107.206801661414 | 107.206801661414 | 5729339738517036774 | sim |
| 40 | 148.808091256417 | 148.808091256417 | 6574804760712348765 | sim |
| 60 | 232.011386306478 | 232.011386306478 | 8702519366751118032 | sim |
| 100 | 398.417913533100 | 398.417913533100 | 6749748537941569283 | sim |
