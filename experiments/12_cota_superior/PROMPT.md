# Cota SUPERIOR para a constante dos passeios fechados do cavalo — máquina local

## Contexto (leia antes de tudo)
Temos a cota inferior certificada c ≥ 1.942605 (h=6) e, se o h=7 L=60 fechar, c ≥ 2.0018.
Aqui, c := limsup N(n)^{1/n²}, com N(n) = número de passeios fechados no tabuleiro n×n.
Cotas superiores conhecidas:
- KPW 1997: 4^{n²}.
- Brégman (a observação da nossa nota): 3.7644^{n²}.
- **Feder–Subi (ECCC TR07-063 / 2008-087)**: em grafo bipartido d-regular, H ≤ (d!)^{n/2d}·((d−1)!)^{n/(2(d−1))}/2.
  O argumento é: escolher um emparelhamento perfeito M₁ e depois um segundo em G−M₁, que é (d−1)-regular.
  Com d=8 isso dá **3.5669^{n²}**. O grafo do cavalo é bipartido, então isso vale para nós (com graus ≤ 8,
  aplicando Brégman com os graus reais). **A observação da nota com 3.7644 fica fraca: precisa ser trocada por isso.**

Este pacote dá uma cota nova, calculada por transfer-matrix e certificada com arredondamento dirigido.
Na nuvem ela já passa de todas as anteriores:

| m (altura da faixa) | c ≤ (por casa) | status |
|---|---|---|
| 4 | 3.423901 | certificado (nuvem) |
| 5 | 3.308292 | certificado (nuvem) |
| 6 | **3.228950** | certificado (nuvem), θ=(0.765625, 0.6875, 0.765625) |
| 7 | ≈ 3.1887 | só em float, convergência lenta e oscilante; **falta certificar** |
| 8 | ≈ 3.15 (previsão) | **a fazer aqui** |

## A matemática (para você conferir o código, não para reescrever)
1. Todo passeio é um 2-fator, então N(n) ≤ #2F(n×n). Na faixa h=6, os 2-fatores crescem só 1.6% acima dos passeios.
2. Corte o tabuleiro em k = n/m faixas horizontais de altura m. O estado de um corte é o conjunto t das arestas
   que o atravessam. Seja W(s,t) = número de preenchimentos de uma faixa com corte de cima s e corte de baixo t.
   Então #2F = uᵀ W^k v, com u e v sendo os indicadores do corte vazio.
3. Para qualquer g > 0, se Σ_t W(s,t) g(t) ≤ Λ g(s) para todo s, então uᵀW^k v ≤ Λ^k.
   Usamos g(t) = Π_{e∈t} θ_{tipo(e)}, com três tipos de aresta relativos ao corte:
   α = (logo abaixo, logo acima), β = (abaixo−1, acima), γ = (abaixo, acima+1).
4. Λ = max_s Σ_t W(s,t) g(t)/g(s). Para 2-fatores só importam os graus, então s age apenas pelo número d_up
   de arestas de cima em cada vértice. Varrendo coluna a coluna, o max sobre s vira um **max elemento a
   elemento** no momento em que cada vértice é finalizado. Isso define um operador F monótono e homogêneo,
   com F ≥ M_a para cada símbolo a, e daí M_{a_n}…M_{a_1}x ≤ Fⁿx.
5. Collatz–Wielandt: se G(w) ≤ λw para o operador de coluna G e w>0 (inclusive no estado inicial fantasma),
   então Λ ≤ C λ^n e c ≤ λ^{1/m}. O programa cotasup calcula G(w) em double com FE_UPWARD; todos os termos são
   ≥ 0, então o resultado é uma cota superior. λ_cert = max G(w)/w também é arredondado para cima.
   O w vem da iteração em float, e **qualquer** w>0 serve: ele só afeta a qualidade da cota, não a validade.
6. Bordas laterais: o programa permite 4/2 arestas de corte em todas as colunas, mesmo perto da borda lateral.
   Isso superconta, o que não invalida uma cota superior. Faixas que sobram quando m∤n custam O(n) no expoente e
   não mudam o limsup.

## Regras
- NÃO rode nada pesado enquanto o h=7 L=60 (CRT + primos extras) ou um build Lean estiver rodando. Uma coisa por vez.
- Não altere cotasup.c sem descrever a mudança e repetir as validações V1–V3. Em especial, **nunca compile com
  -ffast-math** (quebra o arredondamento dirigido). Use `-O3 -march=native -frounding-math`.
- Paralelizar (OpenMP) só se o λ_cert não mudar além da 6ª casa e V1–V3 continuarem passando.
- Nada de commit em main. Não chamar a cota de "a melhor conhecida". Diga "não encontramos cota superior melhor que
  3.567 (Feder–Subi, genérica) na literatura consultada".

## Tarefas
**V1 (validação exata):** `gcc -O3 -o fmaxtest fmaxtest.c -lm`. Com `./fmaxtest m n 2` (cortes forçados vazios),
o "ln(valor final)" tem que bater com ln #2F(m×n) do tm2f/tmR adaptado: 5×6 = 5.783825; 6×6 = ln 36236 = 10.497808;
6×8 = 18.962351; 5×10 = 17.540518. Se o tm2f não estiver na máquina, use a contagem por força bruta que achar
melhor para 6×6.

**V2:** reproduza as linhas m=4,5,6 da tabela:
`./cotasup 6 60 0.765625 0.6875 0.765625` deve dar λ_cert ≈ 1133.3592, por_casa ≈ 3.228950,
"w(fantasma)>0: sim" e violacoes=0.

**V3 (sanidade):** para θ=(1,1,1) e m=6, o λ_cert tem que ficar ≥ 1508 (≈3.386 por casa). Esse é o valor sem pesos.

**T1 (m=7):** otimize θ com `python3 opt.py 7 20` (~1h). Certifique com `./cotasup 7 80 θα θβ θγ 1e-8`, usando
θ arredondados para frações diádicas (k/64). Vá até a convergência: com m ímpar a sequência oscila
(col 4: 1541, col 6: 3736, col 13: 3352). Se λ_cert ficar > 1.001·λ_float, o w não convergiu: rode mais colunas
ou use w ← (x_k + x_{k+1}/λ)/2 e certifique de novo. Esperado: c ≤ ~3.19.

**T2 (m=8):** memória ≈ 5.7 GB (3^17 estados), tempo estimado 1–2 h em uma thread. Use os θ de m=7 como ponto de
partida; otimizar em m=8 é caro, então faça no máximo 10 avaliações com poucas colunas. Certifique. Esperado ≈ 3.15.

**T3 (literatura, rápida):** confirme no PDF do Feder–Subi o enunciado exato do bound para grafos bipartidos
regulares (ou não regulares, com graus d_v). Procure também se alguém já publicou cota superior melhor que 4^{n²}
especificamente para passeios do cavalo. A nossa busca anterior (Scopus/WoS) não achou nenhuma.

**T4 (nota):** adicione uma seção "Upper bound" à nota com:
- Teorema 2: limsup N(n)^{1/n²} ≤ λ_cert(m)^{1/m}, com o melhor m certificado.
- Prova dos itens 1–5 acima, deixando explícito que é assistida por computador (arredondamento dirigido),
  com o comando exato e o hash do cotasup.c.
- A observação Brégman 3.7644 trocada pelo Feder–Subi 3.567 e pela comparação.
- O sanduíche final: 2.0018 (ou 1.9426) ≤ c ≤ 3.1x.
Não formalize em Lean agora. Isso é outro projeto.

## Relatório que eu quero de volta
Uma tabela com m, θ, λ_float, λ_cert, por_casa_cert, estados_suporte, tempo e memória de pico;
o resultado de V1–V3; o que achou em T3; o diff da nota.
