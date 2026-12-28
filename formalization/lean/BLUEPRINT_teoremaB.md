# Blueprint: Teorema B em Lean (existência do limite)

Fase 0, 28/12/2026. Branch `lean/teoremaB`, criado de `main` (14abd34).

> **Atualização:** a opção A foi escolhida e concluída no mesmo dia. Ver `audit_logs/RELATORIO_TEOREMA_B.md`.
> O texto abaixo é o plano original, mantido como estava.

Fontes lidas: `prova.md`, `construcao.py` e `moldura.py` (exp. 22, commit 19d4883), `adendo_lema6.md` (07774cd),
`REVISAO_E_PROMPT.md`, e a seção "Existence of the limit" da nota v2 (branch `nota/v2`, bbfe4f5). A nota v2 é o texto
mais revisado, e é a referência de enunciado.

## 1. Resultado da leitura

1. **Não encontrei erro no Lema 6.** Refiz os seis itens de ligação, para h par e h ímpar. Também reexecutei a
   construção em 784 casos (h = 6..19, L = 6..20 par, n = 120..132 par): conexa, com portas distintas, sem falha.
   Isso é leitura de IA e checagem finita. Não substitui o kernel nem um revisor humano.
2. **Há passos que o texto não detalha o bastante para o Lean** (§3). O maior é o teorema de Schwenk, que é citado e
   não existe no projeto. Só um é uma imprecisão na própria prova (L3), e ela se corrige em uma linha.
3. **Há uma construção mais simples** (§5), que prova o mesmo Teorema B sem escadas e sem casos de resíduo.
   Ela troca a prova do texto, então **a escolha é do Matheus** (§7).

## 2. Enunciado proposto

Compila com o Lean/Mathlib do projeto (`blueprint_teoremaB/Enunciado.lean`):

```lean
noncomputable def rate (h w : ℕ) : ℝ := (Nham h w : ℝ) ^ (1 / ((h : ℝ) * (w : ℝ)))
abbrev Rect6 := {p : ℕ × ℕ // 6 ≤ p.1 ∧ 6 ≤ p.2}
abbrev Even6 := {m : ℕ // 6 ≤ m ∧ Even m}

theorem teoremaB :
  BddAbove (Set.range fun p : Rect6 => rate p.1.1 p.1.2) ∧
  Tendsto (fun k : ℕ => rate (2 * k) (2 * k)) atTop (𝓝 (⨆ p : Rect6, rate p.1.1 p.1.2)) ∧
  (⨆ p : Rect6, rate p.1.1 p.1.2) = ⨆ m : Even6, rate m.1 m.1
```

Diferenças em relação ao enunciado sugerido no pedido:

- **O sup é sobre h, L ≥ 6**, como na nota, e não sobre todos. A prova não cobre lados 3, 4 e 5.
- **`Nham` é a contagem sem portas**: todos os ciclos hamiltonianos não orientados, como conjuntos de arestas.
- **`BddAbove` faz parte do enunciado.** Em Lean, o `⨆` de um conjunto ilimitado de reais vale 0 por convenção. Sem essa
  cláusula, o leitor teria de confiar que o sup é o de verdade.
- "n par" é `n = 2k`. O termo k = 0 não afeta o limite.
- A terceira cláusula é o "= sup sobre quadrados pares" da nota.

## 3. Lacunas do texto

| # | Onde | Lacuna | Gravidade | Como fechar |
|---|---|---|---|---|
| L1 | "each has a closed tour by Schwenk's theorem" | O teorema é citado. Em Lean, é preciso N(a×b) ≥ 1 para **infinitos** tamanhos: a altura h e a largura da última peça são arbitrárias. | A maior em trabalho; matematicamente correta | Lema próprio, só para a ≥ 6 e b ≥ 6 par, por indução a partir de 18 testemunhas (§4, F1–F4) |
| L2 | Definição da construção | Que as peças **particionam** o tabuleiro é afirmado e checado por programa, mas não provado. | Média | Lema próprio |
| L3 | Lema 6, item 1 | "The cut used is at least u₁+4 and at most W−6 […] neither the first nor the last one". No subcaso jL ≡ 4, a peça de T₂ **começa** no corte. Uma peça que começa em W−6 é a última, então o limite W−6 não basta. | Imprecisão; a conclusão é verdadeira | Nesse subcaso o corte é ≤ x_J − 2 ≤ W−12. O `prova.md` tinha esse limite; a nota o perdeu. |
| L4 | Lema "gluing a partition" | A forma produto do teorema abstrato não está enunciada em Lean (a nota diz isso). | Trivial | Duas linhas; já compila no protótipo |
| L5 | Mesmo lema | "Take a spanning tree, number in BFS order": falta o lema "grafo conexo finito ⇒ numeração em que cada peça tem vizinha anterior". | Pequena | Lema genérico; só necessário na opção A |
| L6 | Prova do Teorema B | "If hL is odd, N(h×L) = 0" usa que o grafo é bipartido. Não está no projeto. | Pequena | Lema de contagem por cor |
| L7 | `prova.md`, §5 | "s ≤ 4 (cota trivial)" sem argumento. | Já corrigida na nota (28^{hL}) | Em Lean basta uma cota mais folgada |
| L8 | Adendo e revisão | As três observações implícitas (s₂ ≥ 6; W−6 ≡ u₁−2; a peça de F₂ nunca é ponta) | Já estão na nota | Viram lemas na opção A |

Correção ao plano do pedido: **nenhuma peça tem comprimento proporcional a n**. O que cresce com n é o *número* de peças.
Os tamanhos são limitados por h e L, mas h e L são arbitrários, então a indução em comprimento da Fase 2 continua
necessária, pelo motivo L1.

## 4. Lemas comuns às duas opções

Tipo: C = combinatória, F = finito, A = análise. Linhas de Lean são estimativas, não medições.

| Id | Lema | Tipo | Vale para todo n por | Linhas |
|---|---|---|---|---|
| C1 | `card_ham_ge_prod`: ∏ᵢ #Cyc i ≤ #ciclos de G; `card_ham_ge` sai como caso particular | C | geral | 10 (**já compila**) |
| C2 | Cada canto tem exatamente 2 vizinhos ⇒ as 8 arestas de canto estão em todo ciclo | C | geral, `omega` | 80 |
| C3 | `Nham` invariante por reflexão e transposição | C | geral | 50 |
| F1 | Checador de lista ⇒ `IsHamOn` (correção do checador) | C | geral | 130 |
| F2 | 18 testemunhas a×b, a ∈ {6,…,11}, b ∈ {6,8,10}, com as arestas *direita* (1,b−2)–(3,b−1) e *baixo* (a−2,1)–(a−1,3) | F | **checagem finita** | 40 (**já passa no kernel**) |
| F3 | Colar X\|Y e X/Y preserva "direita" e "baixo" | C | geral | 130 |
| F4 | Existe passeio com "direita" e "baixo" em a×b, para todo a ≥ 6 e b ≥ 6 par | C | **indução** a → a+6, b → b+6 | 40 |
| A1 | h, L ímpares ⇒ `Nham h L = 0` | C | geral | 80 |
| A2 | `Nham h L ≤ C^{hL}`, logo `BddAbove` | C | geral | 60 |
| A3 | N(n) ≥ N(h×L)^{e(n)} com e(n)·hL/n² → 1 ⇒ liminf ≥ `rate h L` | A | limite | 120 |
| A4 | Fechamento: limsup ≤ sup é imediato; as duas igualdades | A | limite | 60 |

Sobre F2: `blueprint_teoremaB/TestemunhasKernel.lean` checa as 18 listas com `decide +kernel`. A execução inteira levou 16 s,
e a maior (11×10) depende só de `propext`. **Previsão de lemas `*_native`: zero.** O que falta é F1, que liga o checador
a `IsHamOn`.

F3 usa uma observação que não está no texto: *uma aresta de canto livre funde também com uma peça alinhada, se esta tiver a
aresta prescrita certa.* Por exemplo, a aresta (1,b−2)–(3,b−1) de X e a aresta de canto (0,0)–(2,1) da peça à direita formam um losango.
A nota só diz, corretamente, que duas arestas **de canto** nunca fundem peças alinhadas.

## 5. A moldura: duas opções

### Opção A: formalizar a construção do texto (escadas de largura 12)

| Id | Lema | Todo n por | Linhas |
|---|---|---|---|
| M1 | Regra dos cortes, 4 orientações | geral, `omega` | 100 |
| M2 | Unicidade das portas | geral | 120 |
| M3 | Grafo conexo ⇒ `GluingData` (L5) e lema da partição | indução | 250 |
| M4 | Escada | indução no número de degraus | 120 |
| M5 | Construção: cortes, tamanhos, partição (L2), h par e h ímpar | progressões mod 6 e mod 2h | 350 |
| M6 | Conexidade: cadeias e itens 1–6 | casos de resíduo mod 6 | 600 |
| M7 | N(n) ≥ N(h×L)^{KJ}, KJ·hL ≥ (n−28−2h)(n−46−2L), n₀ | geral | 80 |

Total com o §4: cerca de 2400 linhas. Ponto difícil: para h ímpar, os cortes com lacunas 6/8 só têm definição por algoritmo.

### Opção B: construção alinhada, sem escadas (proposta nova)

Sejam h ≥ 6, L ≥ 6 par e n par com n ≥ h+6 e n ≥ L+14. Defina

- K = ⌊(n−6)/h⌋ ≥ 1, J = ⌊(n−14)/L⌋ ≥ 1;
- t = n − Kh, logo 6 ≤ t < h+6; z = n − 6 − JL, par, logo 8 ≤ z < L+8.

**Peças.** Faixa de topo de altura t, cortada nas colunas 6, 6+L, …, 6+JL. Abaixo, K faixas de altura h: as pares cortadas
nesses mesmos pontos, as ímpares nos mesmos pontos mais 2. Faixa par: larguras 6, L (J vezes), z. Faixa ímpar: 8, L (J vezes), z−2.
Todas as larguras são pares e ≥ 6, e todas as alturas são ≥ 6. Logo F4 dá um passeio para cada enchimento.

**Árvore de fusões**, com raiz no primeiro ladrilho do topo:

| Filho | Pai | Aresta do pai | Aresta do filho |
|---|---|---|---|
| ladrilho i+1 do topo | ladrilho i do topo | *direita* (prescrita) | canto sup. esq., íngreme |
| P_j da faixa 0 (começa em 6+jL) | ladrilho do topo que começa em 6+jL | *baixo* (prescrita) | canto sup. esq., deitada |
| Q_{j−1}, faixa ímpar (termina em 8+jL) | P_j da faixa de cima | canto inf. esq., deitada | canto sup. dir., deitada |
| P_j, faixa par k ≥ 2 | Q_{j−1} da faixa de cima | canto inf. dir., deitada | canto sup. esq., deitada |
| primeira peça de uma faixa par | P_0 da mesma faixa | canto sup. esq., íngreme | *direita* (prescrita) |
| última peça de uma faixa ímpar | Q_{J−1} da mesma faixa | canto sup. dir., íngreme | *direita* espelhada (prescrita) |

Toda peça aparece uma vez como filho, exceto a raiz. **Os blocos h×L só usam arestas de canto**, então entram com todos os
N(h×L) passeios; só os enchimentos têm arestas prescritas, e deles basta um passeio. Em cada peça as portas são distintas:

- P_j usa no máximo sup. esq. deitada, inf. esq. deitada e, se j = 0, sup. esq. íngreme;
- Q_{j−1} usa no máximo sup. dir. deitada, inf. dir. deitada e, se j = J, sup. dir. íngreme;
- cada ladrilho do topo usa no máximo sup. esq. íngreme, *direita* e *baixo*.

**Conclusão:** N(n) ≥ N(h×L)^{KJ}, com KJ·hL ≥ (n−6−h)(n−14−L). ∎

Não há resíduo mod 6, distinção de paridade de h, nem n₀ implícito. O conteúdo que sobra é a tabela acima, cujas adjacências são
contas de `omega`, e a árvore é explícita, como a de `KnightH.lean`.

| Id | Lema | Todo n por | Linhas |
|---|---|---|---|
| B1 | Peças: índice, posição, tamanho; cada casa em exatamente uma peça | divisão com resto | 180 |
| B2 | `GluingData`: pai, 6 tipos de fusão, adjacências, portas distintas | geral, `omega` | 250 |
| B3 | #Cyc ≥ N(h×L) nos blocos e ≥ 1 nos enchimentos | geral (usa C2, C3, F4) | 150 |
| B4 | N(n) ≥ N(h×L)^{KJ} | geral | 50 |

Total com o §4: cerca de 1450 linhas.

**Evidência** (não é premissa): `blueprint_teoremaB/simula_construcao_B.py` monta passeios de verdade, com passeios aleatórios nos
blocos, e confere que o resultado é um ciclo hamiltoniano n×n. Foram 180 colagens: 15 tamanhos de bloco com n a partir de n₀ e
7×60 com n = 74, 80, 146 e 150. Nenhuma falha. Também conferiu F4 para a = 6..39 e b = 6..38.

**Limites.** A opção B foi escrita e testada só por mim, nesta sessão. Ninguém a revisou, e não fiz busca de literatura.
Se ela entrar em Lean, o kernel resolve a correção, mas a prova formal deixa de ser a do texto: ou a nota troca de prova, ou diz
que a formalização usa outra construção. O Lema 6 em si ficaria **sem** verificação formal.

## 6. Esforço

Tempo meu de trabalho (escrita mais ciclos de compilação), com incerteza de pelo menos 2×:

| Bloco | Opção A | Opção B | Risco |
|---|---|---|---|
| C1–C3 | 15 min | 15 min | baixo |
| F1–F4 | 30–45 min | 30–45 min | médio: F1 e transporte entre `Fin` |
| Moldura | 2–5 h (M1–M7) | 40–90 min (B1–B4) | A: alto em M5 e M6; B: médio em B1 e B2 |
| A1–A4 | 20–30 min | 20–30 min | baixo |
| Fase 4 | 15 min | 15 min | baixo |
| **Total** | **3,5–7 h** | **2–3,5 h** | |

**Ambiente.** `/home` tem 1,7 GB livres (99% cheio). Não cabe outra cópia do Mathlib: o worktree teria de reutilizar, por link simbólico,
o `.lake/packages` de `KnightMove/formalization/lean`, que está no commit certo (a6276f4). A memória registra que um programa de
limpeza apaga `.lake`; se isso ocorrer, será preciso liberar espaço antes de baixar o cache de novo.

## 7. Decisões pendentes

1. **Opção A ou B?** Recomendo B: prova o mesmo enunciado com muito menos casos, e o kernel confere tudo. A opção A só se
   justifica se o objetivo for certificar o Lema 6 como está escrito.
2. **O enunciado do §2 está bom?** É a única parte que a revisão humana terá de conferir no fim.
