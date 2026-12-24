# Déficit exato em todos os retângulos

**Teorema 1.** Para a,b ≥ 6 com ab par: rank Ham(a×b) = β₁ − 3.
**Teorema 2.** Para L ≥ 8 par: rank Ham(5×L) = β₁ − 9.
**Corolário.** A conjectura de geração por hexágonos vale: para todo n par ≥ 8, os hexágonos que são diferença de
dois passeios geram Z_bulk(n).

Status: prova escrita + verificações finitas. Sem revisão externa, sem Lean. Usa os Lemas 0, 1, MV e a 2-troca de
`tightness_inducao/prova_passo.md`.

## O porquê do 9 em 5×L (o gadget local)
Em altura 5 os cantos (0,0) e (4,0) têm um vizinho COMUM, a casa (2,1). As duas arestas forçadas a saturam, então as
outras 4 arestas de (2,1) não aparecem em passeio nenhum. O mesmo ocorre em (2,L−2).
Seja P(5×L) o tabuleiro sem os 4 cantos e sem essas 2 casas. Toda diferença T+T' vive em Z(P). Como P é conexo,
dim Z(P) = (E−16) − (V−6) + 1 = β₁ − 10, logo rank Ham ≤ β₁ − 9. Cantos sem vizinho comum (lados ≥ 6) dão só o 3.

## Núcleos
N(a×b) = bulk(a×b) se a,b ≥ 6; N(5×L) = P(5×L). O enunciado é D = Z(N), com D = span{T+T'}.

**Conexidade.** Núcleo de comprimento k = união dos núcleos em [0,k−2) e [2,k), que têm casas em comum e, para k ≥ 8,
cobrem todas as casas do núcleo. Indução em k, com base finita. (Dispensa o `bulkR_connected`.)

## Passo (comprimento b, passo w; w = 6 para a ≥ 6, w = 8 para a = 5)
m = b − w, A = colunas [0,m), B = colunas [w,b).
1. *Colagem.* A faixa a×w tem um passeio que contém q = (3,0)–(1,1). O Lema 1 leva todo passeio de A num passeio do
   tabuleiro, preservando diferenças: D(a×b) ⊇ D(A). Para B, use a reflexão. Para a×6, o passeio existe para todo
   a ≥ 6: blocos B_r (r = 6..11) seguidos de cópias de M, com o padrão de colagem do certificado_L.json.
2. *Cobertura.* N(A) ∪ N(B) = N(a×b): uma aresta ocupa ≤ 3 colunas, e não alcança ao mesmo tempo as casas retiradas
   no lado interno de A e no de B. Vale para b ≥ 18 (a ≥ 6) e b ≥ 22 (a = 5).
3. *Interseção.* N(A) ∩ N(B) = N(a×(m−w)), conexo. Mayer–Vietoris: Z(N(A)) + Z(N(B)) = Z(N(a×b)).
4. Por hipótese D(A) = Z(N(A)) e D(B) = Z(N(B)). Logo D(a×b) = Z(N(a×b)). ∎

**Ordem.** Teorema 1: para a ∈ [6,17], indução em b a partir de b ∈ [6,17]; depois, com b fixo, indução em a.
Teorema 2: base L = 8, 10, …, 20.

**Corolário.** A colagem preserva diferenças: se um hexágono de A é T+T', ele é g(T)+g(T') no tabuleiro maior. A base
(n = 8, 10, 12, 14 por flips só de hexágonos) dá posto cheio de Z_bulk, e o passo quadrado n−6 → n o propaga.

## Verificado aqui
- `bases.txt`: posto igual ao previsto nos 57 pares de [6,17]² com área par e em 5×18, 5×20, 5×22;
  5×8 a 5×16 em rodada anterior do mesmo programa.
- `faixas.py`: B_r para r = 6..11, faixas a×6 para a = 6..79, 5×8 com q, núcleos conexos, cobertura e interseção.
