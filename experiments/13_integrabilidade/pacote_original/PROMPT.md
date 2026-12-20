# O modelo do cavalo é integrável? Testes de comutação e de espectro

## Contexto
Pergunta: a constante de crescimento c dos passeios fechados (provado: 2.0018 ≤ c ≤ 3.1333; estimado ~2.85–3.0)
pode ter fórmula fechada? Na física estatística 2D, fórmulas fechadas para constantes de entropia vêm quase sempre de
**integrabilidade**: uma família de matrizes de transferência que comutam (Yang–Baxter, Bethe ansatz).
Exemplos: 6-vértices, laços totalmente empacotados na rede hexagonal (Batchelor–Suzuki–Yung 1994) e um modelo de laços
COM cruzamentos (Nienhuis–Rietman 1993; Martins–Nienhuis–Rietman, PRL 81, 504, 1998). Logo, cruzamento não proíbe.
Jacobsen–Read–Saleur (PRL 90, 090601, 2003): laços com cruzamento ficam genericamente numa "fase de Goldstone".

O que já foi feito na nuvem (scripts neste pacote):
- gen.c: transições da matriz de transferência de 2-fatores do cavalo num cilindro (linhas mod h, colunas = tempo).
  Estado = graus (0,1,2) das colunas c-1 e c. Direções A,B (Δcol=2, Δlin=±1) e C,D (Δcol=1, Δlin=±2).
  h=5: 59 049 estados, 9,4 M transições. h=6: 531 441 estados, 232 M transições.
  Validação: com pesos 1, 2.941053 por casa em h=5.
- ctrl_lin.py / ctrl6v.py: CONTROLE POSITIVO no 6-vértices (2-fatores da rede quadrada). Com pesos de vértice, o teste
  acha 2 direções nulas (10⁻¹⁶): 1 trivial + a família integrável. Só com pesos de aresta, só a trivial.
- lin2.py: teste infinitesimal no cavalo, h=5. Procura v com Σ v_i [T, T_i] + Σ g_j [T,[G_j,T]] = 0, onde T_i = w_i ∂T/∂w_i
  e G_j são gauges locais diagonais. Espaço: 4 pesos de aresta + 3 pesos de vértice (nº de arestas para trás: 0,1,2).
  Resultado: 3 nulos exatos, TODOS triviais (escala dos vértices; escala das arestas + gauge; identidade
  Σk = n1+2n2), e o menor valor singular não trivial entre 0,20 e 0,35 em 5 pontos (incluindo pesos todos 1).
  Conclusão provisória: sem família comutante NESSE espaço, para 2-fatores (peso de laço 1), em h=5.

## O que falta (e a pergunta do Matheus: "e se a comutação não for entre 2 matrizes, mas várias?")
A integrabilidade pode estar escondida de três formas que o teste acima não vê:
(i) o peso de laço certo é outro (passeios = limite n→0; 2-fatores = n=1);
(ii) a matriz que comuta é um PRODUTO de camadas (célula de 2 colunas, pesos alternados, transferência diagonal),
    ou o parceiro não é outra matriz de transferência, e sim cargas conservadas locais;
(iii) pesos de vértice completos (cada casa escolhe 2 de 8 direções: 28 tipos).
O Teste C (espectro) é o mais importante, porque NÃO precisa adivinhar o parceiro: um sistema integrável tem infinitas
quantidades conservadas, e isso deixa uma impressão digital na estatística dos autovalores de T sozinha.

## Regras
- Não rode nada pesado junto com outra rodada pesada (Kaggle/m=9, 7×60). Uma de cada vez.
- Toda conclusão precisa do controle correspondente rodado com o MESMO código: positivo (6-vértices, integrável) e,
  no Teste C, também um controle negativo (não integrável). Sem controle, sem conclusão.
- Critérios de decisão fixados ANTES de olhar o resultado do cavalo (abaixo). Não mude depois.
- Nada disso entra na nota. Vai para experiments/13_integrabilidade/ com README, logs e o placar final.
- Não chame nada de "prova de não integrabilidade". O máximo honesto é "sem evidência de integrabilidade nas famílias
  testadas" ou "evidência de caos espectral".

## Teste A — comutação, em espaços maiores
A1. Reproduza lin2.py em h=5 (deve dar os 3 nulos triviais e menor sv não trivial ~0,2–0,35).
A2. h=6: porte gen.c + lin2.py para C (232 M transições ≈ 2,8 GB em registros de 12 bytes; agregue por (s,s',k) antes).
A3. Peso de laço n (o caso que importa). Novo gerador com estados de conectividade (rótulos como no tmE.c, sem a
    bandeira de "fechou"), cada laço fechado ganha fator n. Rode o teste infinitesimal com n ∈ {0.0, 0.5, 1, 1.5, √2, √3}
    e também com n como PARÂMETRO livre (coluna extra ∂T/∂n). Atenção: em n=0 a matriz tem parte nilpotente. Use
    n pequeno (10⁻³) e confira a estabilidade. Comece em h=5.
A4. Pesos de vértice completos: o estado precisa lembrar a direção da 1ª aresta de cada casa ainda aberta. Reduza por
    simetria: com reflexão em linhas e em colunas, conte os tipos de par de direções (são poucos) e use um parâmetro por
    tipo. Se o espaço de estados estourar em h=5, use faixa aberta h=4 com pesos de borda livres (documente).
A5. "Várias matrizes": célula de 2 colunas. T₂(a,a') = T(a)·T(a'), com pesos independentes nas colunas pares e ímpares
    (8 parâmetros + vértice). Pergunta: existe família (a(u),a'(u)) com [T₂(u),T₂(v)] = 0? Teste infinitesimal com
    16+ colunas. Controle: 6-vértices escalonado (pesos alternados), que continua integrável.
Critério A: candidato SÓ se aparecer direção nula com valor singular < 10⁻¹⁰ que NÃO seja combinação das triviais
(verifique projetando nos vetores triviais conhecidos e em qualquer novo que você identificar e explicar).
Se aparecer: rode a versão não infinitesimal (ctrl6v.py adaptado) ao longo da curva e confira em h=5 e h=6.

## Teste B — cargas conservadas locais
Integrável ⇒ existem operadores Q = Σ_r q(janela local na linha r) (soma sobre translações no cilindro), diferentes de
funções de T, com [T,Q]=0. Monte a base de operadores diagonais locais de suporte ≤ 2 linhas × 2 colunas do estado e
resolva [T,Q]=0 (sistema linear). Faça o mesmo no 6-vértices (deve achar algo além das conservações óbvias: no 6-vértices
há o número de setas/"carga" conservada) e no cavalo. Liste o que achar e explique cada solução (simetria? conservação
óbvia de grau?).

## Teste C — estatística espectral (não precisa adivinhar parceiro)
Ideia: integrável → autovalores sem repulsão (Poisson); genérico → repulsão (matrizes aleatórias). T não é simétrica, os
autovalores são complexos, então use a razão complexa de espaçamentos de Sá–Ribeiro–Prosen (PRX 10, 021019, 2020):
z_k = (λ_NN − λ_k)/(λ_NNN − λ_k), com NN e NNN os vizinhos mais próximos no plano complexo. Reporte ⟨|z|⟩ e ⟨cos arg z⟩.
Valores de referência (calibre com os controles, não confie só neles): Poisson 2D ⟨|z|⟩≈0,50, ⟨cos θ⟩≈0;
Ginibre ⟨|z|⟩≈0,74, ⟨cos θ⟩≈−0,24. Se o espectro for real (T simétrizável), use a razão real r de Oganesyan–Huse
(Poisson 0,386, GOE 0,531).
C1. RESOLVA AS SIMETRIAS antes, senão setores diferentes se misturam e tudo parece Poisson: momento na translação
    r→r+1 do cilindro (h setores), reflexão r→−r, e conservações achadas no Teste B. Trabalhe num único setor.
C2. Use matrizes densas pequenas o bastante para diagonalizar (setor de momento em h=5 ou 6, alguns milhares de
    estados). Descarte as bordas do espectro (10% maiores/menores em módulo) e os autovalores nulos/degenerados exatos.
C3. Controles com o MESMO código: 6-vértices em ponto genérico (integrável → deve dar Poisson) e 6-vértices com uma
    perturbação que quebra Yang–Baxter (por exemplo, pesos que dependem da coluna de forma não periódica, ou um termo de
    segundos vizinhos) → deve dar Ginibre/GOE. Se os controles não se separarem, o teste não serve.
C4. Cavalo: 2-fatores (n=1) e laços com n ∈ {0.001, 0.5, 1, √2}, em h=5 e h=6, nos pesos todos 1.
Critério C: Poisson nos controles integráveis e repulsão nos não integráveis, e o cavalo do lado da repulsão em todos
os h e n testados → evidência forte de não integrabilidade (para essa transferência). Cavalo do lado Poisson em algum n
→ candidato sério; parar e reportar antes de qualquer outra coisa.

## Relatório que eu quero de volta
Tabela por teste: modelo (controle+/controle−/cavalo), h, n, setor, dimensão, resultado (valores singulares; soluções Q;
⟨|z|⟩, ⟨cos θ⟩, nº de autovalores usados), tempo, memória. Depois um placar de uma linha por teste: "a favor /
contra / inconclusivo", com o motivo.
