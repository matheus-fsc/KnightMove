# Reprodução de D(7×60) no Kaggle — instruções

Objetivo: auditoria independente pedida pela revisão. Recalcular D(7×60) num hardware diferente: o modo simples
(ln D e D mod 2^64) e os 10 primos (8 do `crt.py 7 60` + os 2 extras), e comparar com `D7x60_exato.json`.
A reconstrução usa `crt.py` e `crt_rig.py` SEM alterações: um `tmE` substituto devolve as saídas gravadas.

## Arquivos
- `kaggle_7x60_dataset.zip` (dataset privado): `tmE.c`, `crt.py`, `crt_rig.py`, `primos.txt`, `primos_10.txt`,
  `D7x60_exato.json`, `D7x60_rigor.json` (+ `D6x10_*` usados no teste local). SHA-256 em `SHA256SUMS_dataset.txt`;
  a primeira célula do notebook confere e PARA se algum não bater. `tmE.c` = o da tag v1.1-nota (50c1585d…53e1).
- `kaggle_7x60.ipynb`: notebook (células a–e). `celulas/`: o mesmo código em arquivos `.py`.

## Estimativa de tempo (e por que são duas sessões)
Nesta máquina (até 4,9 GHz): um primo 5 696 s e 5 725 s (2 em paralelo, `extende_rigor_h7.log`); modo simples
9 264 s (`passo5_h7_L60.log`); cada processo usa ~4,2 GB. Kaggle (Xeon 2,2 GHz): razão de clock ≈ 2,2 ⇒
≈ 3,5 h por primo e ≈ 5,7 h o modo simples. Total ≈ 41 h-processo; com 3 em paralelo ≈ 14 h > 10 h ⇒ **duas sessões**:
- **Sessão 1 (LOTE='1')**: modo simples + primos 1–5, ≈ 9,2 h.
- **Sessão 2 (LOTE='2')**: primos 6–10 e o que tiver sobrado da sessão 1, ≈ 7 h; no fim, a reconstrução.
Um primo só começa se a estimativa (maior duração já vista, ou 3,6 h no início) couber antes de 11,3 h; o que não
couber passa para a sessão seguinte. Se o Kaggle for mais lento que o estimado, rode uma 3ª sessão com LOTE='2'.

## Passo a passo
1. kaggle.com → Datasets → New Dataset → enviar `kaggle_7x60_dataset.zip` (Kaggle descompacta), nome `knight-7x60`,
   visibilidade **Private**.
2. Code → New Notebook → File → Import Notebook → `kaggle_7x60.ipynb`.
3. Painel direito: **Add Input** → o dataset `knight-7x60`. Settings: **Accelerator: None** (CPU), Internet pode ficar
   desligada. Persistence/“Always save output”: ligado.
4. Na célula de parâmetros deixe `LOTE = '1'`. **Save Version → Save & Run All (Commit)**. Os avisos de
   SyntaxWarning do mistune/nbconvert no começo são inofensivos.
5. Quando terminar: na versão salva, aba **Output** → “New Dataset” com a saída (precisa conter `simples.txt` e
   `residuos/`), nome `knight-7x60-saida1`.
6. Sessão 2: edite o notebook, **Add Input** → `knight-7x60-saida1`, mude `LOTE = '2'`, Save & Run All.
   O notebook pula tudo o que já tem resíduo (em /kaggle/working ou em qualquer dataset de entrada).
7. No fim do log: “REPRODUÇÃO OK” ou “DIVERGÊNCIA: …”. Traga `log_7x60.txt`, `simples.txt`, `residuos/` e
   `D7x60_kaggle.json`.

## Se a sessão cair
Nada se perde do que terminou: cada primo grava `residuos/p_<primo>.txt` ao acabar. Transforme a saída parcial em
dataset (passo 5) e rode de novo com ela como entrada e o mesmo LOTE.

## Teste feito aqui
O notebook inteiro rodou nesta máquina com H=6, L=10, em duas “sessões” (a 2ª lendo a saída da 1ª como entrada):
`crt.py` e `crt_rig.py` reconstruíram D(6×10) = 27 912 277 402, igual a `D6x10_exato.json`/`D6x10_rigor.json`, todas as
checagens “ok” e “REPRODUÇÃO OK”. Com um byte alterado em `crt.py`, a célula (a) parou: “PARE: hash diferente”.
