# Reprodução da cota superior em uma segunda máquina (19/12/2026)

Máquina: contêiner Linux na nuvem, Intel Xeon @ 2.10 GHz, 2 núcleos, 7 GB de RAM, gcc 13.3.0 (Ubuntu 24.04).
Código: cotasup.c, SHA-256 065ac9f7a1de9feb9bf775c63e118987c90612ff47ed488f6e6453e61b434afe (o mesmo da nota).
Compilação: gcc -O3 -march=native -frounding-math -o cotasup cotasup.c -lm

| comando | colunas até parar | estados no suporte | λ_float | λ_cert | λ_cert^(1/m) | violações | w(x0)>0 |
|---|---|---|---|---|---|---|---|
| ./cotasup 7 60 0.640625 0.6875 0.640625 1e-7 | 37 | 10 902 452 | 3301.925267 | 3301.926844994 | 3.18185998 | 0 | sim |
| ./cotasup 8 60 0.640625 0.6875 0.640625 1e-7 | 37 | 98 119 397 | 9802.423739 | 9802.431078388 | 3.15439971 | 0 | sim |

Comparação com a Tabela 2 da nota:
- m=8: o λ_cert bate com 9802.431079 (a nota arredonda para cima na última casa); o suporte é idêntico.
- m=7: suporte idêntico; λ_cert difere na 7ª casa significativa (3301.926845 aqui, 3301.926656 na nota) porque a
  iteração parou com outro w. Os dois são certificados válidos e dão 3.181860 por casa (arredondado para cima).

Tempo: m=7 ≈ 8 min; m=8 ≈ 95 min (parte disso rodando em paralelo com o m=7, nos 2 núcleos).

Limite desta checagem: é o MESMO programa em outro hardware e compilador. Ela confere a compilação, o arredondamento
dirigido nessa plataforma e o determinismo, não o algoritmo. A checagem algorítmica independente continua sendo a V4
(cotasup_indep.py, até m=6).
