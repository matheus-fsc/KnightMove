# Reprodução do D(7×60) inteiro numa segunda máquina (Kaggle, dez/2026)

Máquina: notebook Kaggle, Intel Xeon @ 2,20 GHz, 4 núcleos, 31 GB, sem swap, gcc 13.3.0, Python 3.13.
Programa: o mesmo `tmE.c` (SHA-256 `50c1585d…53e1`), compilado com `gcc -O3 -march=native -lm`.
Scripts de reconstrução sem alteração: `crt.py` (`96ae0bcc…`) e `crt_rig.py` (`f0024cef…`).
Pacote: `kaggle/7x60_v2/` (dataset, notebook `kaggle_7x60.ipynb`, células, LEIAME e SHA256SUMS).

| sessão | tarefas | duração | saída |
|---|---|---|---|
| lote 1 | modo simples + 5 primos | 7,2 h | `kaggle/7x60_v2/saida_lote1/` |
| lote 2 | 5 primos restantes + CRT | 6,0 h | `kaggle/7x60_v2/saida_lote2/` |

Resultado (`saida_lote2/log_7x60.txt`):
- os 10 resíduos são iguais aos de `residuos/residuos_7x60.txt`; D mod 2^64 = 14471618962556112732 (modo simples);
- `crt.py` e `crt_rig.py` reconstroem o mesmo D (127 dígitos, 421 bits) de `D7x60_exato.json` e `D7x60_rigor.json`;
- SHA-256 do decimal de D: `0c6104d22f161a47188db5f6b9071e428d130b39766605a0219c9c8d71ee5a70`;
- |ln D − ln do modo simples| = 1,71e-13; Brégman em inteiros, (2M)^lcm > ∏(d!)^(n_d·lcm/d): ok; D < M: ok;
- veredito: `REPRODUÇÃO OK`.

É o mesmo programa em outro hardware e compilador: confere a compilação, a máquina e o determinismo,
não o método.
