# V7 — m=9 com o vetor teste exportado e dois checadores independentes (preparação; roda no Kaggle depois do 7×60)

- Exportação: `cotasup_omp.c` (inalterado) já grava w com `WOUT=arquivo` (float32, ordem idx(x) = Σ x_j 3^(j-1),
  x_j = grau da casa j posições atrás, fronteira de coluna). Em m=6 e m=7 o λ_cert é idêntico com e sem WOUT
  (`valida_cert_int64.log`, fim).
- `cert_dbl.c`: escrito a partir da Definição def:G da nota (sem consultar cotasup*.c / verifica_inteiro.c; mesmo
  autor), double com FE_UPWARD em cada thread, w lido exatamente. gcc -O2 -march=native -frounding-math -fopenmp.
- `cert_int64.c`: mesmo código em ponto fixo (W = ceil(w·2^K) em uint32, passo arredondado para cima, comparação
  exata com λ = P/Q). Por causa da faixa dinâmica de w (25 bits em m=6, 31 em m=7) o erro relativo é 1,3·10⁻⁵ (m=6)
  e 1,3·10⁻⁴ (m=7): com alvo λ_cert + 1e-9 FALHA (`valida_cert_int64.log`); com alvo λ·(1+10⁻³) passa.
  Em m=9 o objetivo dele é só λ^(1/9) < π (alvo π⁹↓ = 29809.099333, margem ≈ 2,4% sobre 29109.708).

Validação com o MESMO w do V5 (`valida_cert_v2.log`), w de `cotasup_omp m 60 Θ 1e-7`:

| m | V5 exato | cert_dbl (alvo λ_cert) | cert_int64 (alvo λ·(1+1e-3)) |
|---|---|---|---|
| 6 | 1113.6006112108 | OK, 1113.600611211 | OK, 1113.615158 |
| 7 | 3301.9329709928 | OK, 3301.932970993 | OK, 3302.361582 |

(Esses w vêm de rodadas novas; seus λ_cert diferem nos últimos dígitos dos da Tabela da nota, que vêm do cotasup.c.)
Notebook da fila: `../kaggle/cotasup_m9_cert.ipynb` (fontes embutidas com SHA-256 conferido; valida m=6,7 antes do m=9).

## Resultado no Kaggle (21/12/2026)

| checador | alvo | resultado | log |
|---|---|---|---|
| cert_dbl | λ_cert = 29109.708078411 e 29109.708079 | OK, OK | `kaggle_v2/cert_dbl_m9.log` |
| cert_int64 (32 bits) | λ·(1+10⁻³), π⁹↓ | FALHOU (resolução) | `kaggle_v2/cert_int64_m9.log` |
| cert_intNB (80 bits) | λ·(1+10⁻³), π⁹↓, λ·(1+10⁻⁶), λ_cert, 29109.708079 | OK nos 5 | `kaggle_intNB/cert_intNB_m9.log` |

`kaggle_v1/` é a primeira tentativa (notebook com a última célula quebrada; cotasup_omp e cert_dbl iguais aos da v2).
