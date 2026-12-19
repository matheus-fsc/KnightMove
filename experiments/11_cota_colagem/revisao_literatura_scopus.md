# Revisão de literatura no Scopus (2026-12-18, acesso institucional via Periódicos CAPES)

## 1. Documentos que citam Kyek–Parberry–Wegener (1997)
Consulta `REF(2-s2.0-0041633414)`: 14 documentos.

| ano | documento | trata de cota inferior para N(n)? |
|---|---|---|
| 2022 | Besa, Johnson, Mamano, Osegueda, Williams, Taming the knight's tour, TCS 902, 1–20 | não (curvas e cruzamentos) |
| 2020 | Besa et al., mesmo título, LIPIcs 157 (FUN 2021), 4 | não |
| 2017 | Ghosh, Bhaduri, backtracking no 8×8 (ICACCI) | não |
| 2013 | Bai, Zhu, Huang, passeio generalizado (1,2,2) (CIS) | não |
| 2013 | Yao, Yao, armazenamento em nuvem (CCIS 320) | não |
| 2012 | Xiong et al., localização de falhas em redes (Photonic Netw. Commun.) | não |
| 2010 | Chen et al., ESSA, armazenamento distribuído (China Communications) | não |
| 2010 | Jäger, Zhang, ciclo hamiltoniano direcionado (JAIR 39) | não |
| 2010 | Bai et al., passeio generalizado em 3D (DAM 158) | não |
| 2010 | Jäger, Zhang, ciclo hamiltoniano direcionado via SAT (LNCS 6072) | não |
| 2009 | Huang, Bai, passeios (1,k) generalizados (ETCS) | não |
| 2008 | Delei et al., criptografia de imagens (CSSE) | não |
| 2005 | Chia, Ong, passeios generalizados em tabuleiros retangulares (DAM 150) | não |
| 1998 | Schröer, Wegener, ZBDDs e o número de passeios (FMSD 13) | contagem exata em tabuleiros pequenos; não é cota assintótica |

## 2. Busca por palavra-chave
Consulta `TITLE-ABS-KEY("knight's tour*" AND (number OR count* OR enumerat* OR "lower bound" OR asymptotic*))`:
45 documentos, de 1987 a 2026. Os únicos que tratam de contagem são:
- Löbbing–Wegener 1996;
- Kyek–Parberry–Wegener 1997;
- Schröer–Wegener 1998;
- Hingston–Kendall 2005 (enumeração por colônia de formigas);
- Haanpää–Östergård 2014 (contagem exata de ciclos hamiltonianos em grafos bipartidos, Math. Comp. 83).

Nenhum dos 45 melhora Ω(1,3535^(n²)). Os demais tratam de aplicações (criptografia, esteganografia,
fotovoltaica), de existência ou de algoritmos.

## Conclusão
Pelo Scopus em 2026-12-18, não há melhora da cota inferior de 1997. O Web of Science não foi
consultado. A versão em periódico de Besa et al. existe: TCS 902 (2022) 1–20, com P. Williams como
quinto autor.

## 3. Web of Science Core Collection (2026-12-18, via CAPES/UNIFEI)
- `TS=("knight* tour*") AND TS=(count* OR number OR enumerat* OR "lower bound" OR asymptotic*)`: 11
  registros. Todos são aplicações ou algoritmos; nenhum trata de cota de contagem.
- `TI=(knight* AND tour*)`: 107 registros. Excluindo aplicações (criptografia, imagem, ensino, etc.) e
  resenhas, sobram 71.
  - Li os 25 mais recentes (2017–2026). Tratam de existência em variantes (anéis, tubos, cilindros,
    superfície de caixas, 3D, (a,b)-leapers, 4×n com casas removidas), de algoritmos (QUBO, colônia de
    abelhas, OpenMP, Warnsdorff) e de Besa et al. Nenhum trata de contagem assintótica.
  - Os 46 mais antigos não foram lidos um a um no WoS; o período está coberto pela busca no Scopus.

Conclusão combinada: Scopus + WoS, sem melhora de Ω(1,3535^(n²)) encontrada.
A nota cita o WoS (71 registros de título) e Schröer–Wegener 1998 (relaxação por coberturas de ciclos).

## 4. Cota superior via Brégman (Scopus, 2026-12-19, via CAPES/UNIFEI)
- `TITLE-ABS-KEY(knight* W/3 tour*) AND TITLE-ABS-KEY("upper bound*" OR permanent* OR bregman OR minc)`: 4 registros.
  - KPW 1997: a cota publicada é 4^{n²}, por contagem de arestas (Remark 6).
  - Schröer–Wegener 1998: calculam o permanente exatamente para o 8×8, sem a cota geral.
  - Dois fora do tema: pathfinding multiagente (MIPRO 2026) e a resenha da conferência SEICCGTC 2022.
- `ALL("knight's tour*" OR "knight tour*" OR "knight's graph*") AND ALL(bregman OR brégman OR "minc conjecture" OR "Bregman-Minc")`:
  1 registro (Journal of Biogeography), sem relação com o tema.
- Conclusão: não achamos N(n) ≤ ½∏(d_v!)^{1/d_v} < 3,7644^{n²} publicado para passeios do cavalo. Entrou como
  observação no fim da nota, apresentada como aplicação direta de Brégman.
