// cert_intNB.c — variante do cert_int64.c com inteiros de NB bytes (NB=9 ou 10, padrão 10) nos vetores de passo,
// para caber a faixa dinâmica de w em m=9 (com W em 32 bits, K=30, estados com w < 2^-30 viravam W=1 e o checador
// falhava por resolução: kaggle_v2/cert_int64_m9.log). Mudanças em relação ao cert_int64.c:
//   (1) W(x) = ceil(w(x)·2^K) não é guardado: é recalculado do float quando preciso (conversão exata em double);
//   (2) os vetores de passo A, B guardam inteiros sem sinal de NB bytes (little-endian), aritmética em __int128;
//   (3) K = 8·NB − bits(λ) − 4 − expoente(max w), de modo que todos os valores caibam em NB bytes; estouro de NB
//       bytes em qualquer passo é ERRO (não é tratado como violação).
// Memória: float w (4 B) + 2·NB B por estado. m=9, NB=10: 27,9 GB.  O resto (G, cortes, checagem) é idêntico.
//
// --- texto original do cert_int64.c ---
// cert_int64.c — checador INDEPENDENTE do certificado da cota superior, em ponto fixo int64.
// Escrito a partir da Definição def:G e da prova do Teorema thm:upper da nota (seção "An upper bound"),
// SEM consultar cotasup.c / cotasup_omp.c / verifica_inteiro.c. (Mesmo autor, Claude, dos outros programas.)
//
// Formato do vetor de teste (definido AQUI; o exportador é que se adapta):
//   arquivo binário de 3^(2m+1) float32 little-endian, sem cabeçalho. Estado x = (x_1..x_{2m+1}) ∈ {0,1,2}^(2m+1),
//   x_j = grau atual da casa j posições atrás da PRÓXIMA casa nova, na fronteira de coluna (a próxima casa nova é a
//   da linha 0). Índice idx(x) = Σ_j x_j 3^(j-1).
//
// O que faz: W = ceil(w · 2^K) (inteiro, K escolhido para max W < 2^32; W=0 sse w=0), aplica G = G_{v_{m-1}}∘…∘G_{v_0}
// uma vez, com cada passo de vértice arredondado PARA CIMA para inteiro (G é monótono, logo o resultado é ≥ G(W)
// exato), e verifica com inteiros  Q·G↑(W)(x) ≤ P·W(x)  para todo x, onde λ = P/Q é o decimal dado; além de
// W(x0) > 0 (x0 = todas as casas saturadas) — a condição W=0 ⇒ G(W)=0 está contida na desigualdade.
// Memória: W uint32 + 2 vetores int64.
// Uso: ./cert_int64 m na nb ng lambda_decimal w.f32      (Θ = (na,nb,ng)/64)
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
#include <omp.h>
typedef __int128 i128;
#ifndef NB
#define NB 10
#endif
static inline i128 ld(const uint8_t *v, long long i){ i128 x = 0; memcpy(&x, v + (size_t)i * NB, NB); return x; }
static inline void st(uint8_t *v, long long i, i128 x){ memcpy(v + (size_t)i * NB, &x, NB); }
static int KK; static const float *WF;
static inline i128 Wof(long long i){ double t = ceil(ldexp((double)WF[i], KK)); return (i128)t; }   // exato: t < 2^(8NB) < 2^128
static int m, NJ; static int64_t N3[64]; static long long NS;
static int64_t ea[3];              // e_d dos numeradores de b_0 e b_1
static void falha(const char *s, long long i){ fprintf(stderr, "ESTOURO/ERRO: %s (estado %lld)\n", s, i); exit(2); }

int main(int argc, char **argv){
  if (argc < 7) { fprintf(stderr, "uso: m na nb ng lambda w.f32\n"); return 1; }
  m = atoi(argv[1]); int na = atoi(argv[2]), nb = atoi(argv[3]), ng = atoi(argv[4]);
  int n = 2 * m + 1; N3[0] = 1; for (int i = 1; i <= n; i++) N3[i] = N3[i - 1] * 3; NS = N3[n];
  // λ = P/Q exato a partir do decimal
  const char *ls = argv[5]; i128 P = 0, Q = 1; int frac = 0;
  for (const char *c = ls; *c; c++) { if (*c == '.') { frac = 1; continue; } P = P * 10 + (*c - '0'); if (frac) Q *= 10; }
  // w
  FILE *f = fopen(argv[6], "rb"); if (!f) { perror("w"); return 1; }
  float *wf = malloc(NS * sizeof(float)); if (fread(wf, sizeof(float), NS, f) != (size_t)NS) falha("arquivo curto", 0);
  fgetc(f); if (!feof(f)) falha("arquivo maior que 3^(2m+1) float32", 0); fclose(f);
  double wmax = 0; long long npos = 0;
  for (long long i = 0; i < NS; i++) { if (!(wf[i] >= 0)) falha("w negativo ou NaN", i); if (wf[i] > wmax) wmax = wf[i]; if (wf[i] > 0) npos++; }
  int ew = 0; frexp(wmax, &ew);                               // wmax < 2^ew
  double wminp = INFINITY; for (long long i = 0; i < NS; i++) if (wf[i] > 0 && wf[i] < wminp) wminp = wf[i];
  int ewmin = 0; frexp(wminp, &ewmin);
  double lam_d = (double)P / (double)Q; int bl = 0; frexp(lam_d, &bl);   // λ < 2^bl
  int K = 8 * NB - bl - 4 - ew; KK = K; WF = wf;
  if (8 * NB - 4 > 126) falha("NB grande demais", 0);
  uint8_t *A = malloc((size_t)NS * NB), *B = malloc((size_t)NS * NB); if (!A || !B) falha("memória", 0);
  // pesos (numeradores sobre 64)
  int b0[4] = {na, na, nb, nb}, b1[2] = {ng, ng};
  // e_d de b_0 e b_1 (numeradores): d = 0,1,2
  int64_t e0[3] = {1, 0, 0}, e1[3] = {1, 0, 0};
  for (int i = 0; i < 4; i++) { e0[1] += b0[i]; for (int j = i + 1; j < 4; j++) e0[2] += (int64_t)b0[i] * b0[j]; }
  for (int i = 0; i < 2; i++) { e1[1] += b1[i]; for (int j = i + 1; j < 2; j++) e1[2] += (int64_t)b1[i] * b1[j]; }
  // T(δ) = 64^δ / (produto dos δ MENORES numeradores) ; a_{m-1} = (1/α,1/α,1/γ,1/γ), a_{m-2} = (1/β,1/β)
  int am1[4] = {na, na, ng, ng}, am2[2] = {nb, nb};
  for (int i = 0; i < 4; i++) for (int j = i + 1; j < 4; j++) if (am1[j] < am1[i]) { int t = am1[i]; am1[i] = am1[j]; am1[j] = t; }
  int64_t Tden1[3] = {1, am1[0], (int64_t)am1[0] * am1[1]}, Tden2[3] = {1, am2[0], (int64_t)am2[0] * am2[1]};
  int64_t p64[3] = {1, 64, 4096};
  printf("m=%d Θ=(%d,%d,%d)/64 λ=%s estados=%lld w>0: %lld  NB=%d K=%d  faixa de w: 2^%d .. 2^%d (%d bits)  min W>0 ≈ 2^%d\n",
         m, na, nb, ng, ls, NS, npos, NB, K, ewmin - 1, ew, ew - ewmin + 1, ewmin - 1 + K); fflush(stdout);
  double t0 = omp_get_wtime();
  for (int r = 0; r < m; r++) {                           // casa nova na linha r; sai a casa da linha ru
    int ru = (r - 1 + m) % m;
    int J[4], nJ = 0;                                     // distâncias dos vizinhos anteriores dentro das linhas
    if (r + 2 <= m - 1) J[nJ++] = m - 2;
    if (r - 2 >= 0)     J[nJ++] = m + 2;
    if (r + 1 <= m - 1) J[nJ++] = 2 * m - 1;
    if (r - 1 >= 0)     J[nJ++] = 2 * m + 1;
    // subconjuntos S de J com |S| <= 2: máscaras
    int nsub = 0, Sm[16], Sz[16];
    for (int mask = 0; mask < (1 << nJ); mask++) { int c = __builtin_popcount(mask); if (c <= 2) { Sm[nsub] = mask; Sz[nsub] = c; nsub++; } }
    uint8_t *out = (r % 2 == 0) ? A : B, *in = (r % 2 == 0) ? B : A;   // r=0 lê W
    int erro = 0; long long ierro = -1;
    #pragma omp parallel for schedule(static) reduction(|:erro)
    for (long long sp = 0; sp < NS; sp++) {
      int s1 = (int)(sp % 3);                             // |S| = s'_1
      int64_t base = (sp - s1) / 3;                       // Σ_{j=1}^{2m} s'_{j+1} 3^{j-1}
      i128 Sk[3] = {0, 0, 0};
      for (int q = 0; q < nsub; q++) {
        if (Sz[q] != s1) continue;
        int64_t idx = base; int ok = 1, tem2m1 = 0;
        for (int t = 0; t < nJ; t++) if (Sm[q] >> t & 1) {
          int j = J[t];
          if (j == 2 * m + 1) { tem2m1 = 1; continue; }
          int dig = (int)((sp / N3[j]) % 3);              // s'_{j+1} = x^S_j
          if (dig == 0) { ok = 0; break; }
          idx -= N3[j - 1];
        }
        if (!ok) continue;
        for (int k = tem2m1; k <= 2; k++) {               // k = x^S_{2m+1} (grau interno da casa que sai)
          int64_t id2 = idx + (int64_t)(k - tem2m1) * N3[2 * m];
          Sk[k] += (r == 0) ? Wof(id2) : ld(in, id2);
        }
      }
      i128 y;
      if (ru == 0 || ru == 1) {                           // corte t somado: y = Σ_k e_{2-k}(b)·S_k, denominador 64^(2-k)
        const int64_t *e = (ru == 0) ? e0 : e1;
        i128 num = 0;
        for (int k = 0; k <= 2; k++) num += Sk[k] * e[2 - k] * p64[k];      // tudo sobre 64^2
        y = (num + 4095) / 4096;
      } else if (ru == m - 1 || ru == m - 2) {            // corte s maximizado: y = max_δ T(δ)·S_{2-δ}
        const int64_t *Td = (ru == m - 1) ? Tden1 : Tden2;
        y = 0;
        for (int d = 0; d <= 2; d++) { i128 v = (Sk[2 - d] * p64[d] + Td[d] - 1) / Td[d]; if (v > y) y = v; }
      } else y = Sk[2];
      if (y >> (8 * NB)) { erro = 1; }
      st(out, sp, y);
    }
    if (erro) falha("estouro de NB bytes no passo", r);
    printf("passo linha %d ok (%.1f s)\n", r, omp_get_wtime() - t0); fflush(stdout);
  }
  uint8_t *G = ((m - 1) % 2 == 0) ? A : B;
  long long viol = 0, prim = -1; double rmax = 0; long long imax = -1;
  #pragma omp parallel for reduction(+:viol) reduction(max:rmax)
  for (long long i = 0; i < NS; i++) {
    i128 g = ld(G, i), w = Wof(i);
    if (g * Q > P * w) { viol++; }                          // g < 2^80, Q ≤ 10^9 < 2^30, P·w < 2^(bl+30+80): cabe em i128
    if (w > 0) { double t = (double)g / (double)w; if (t > rmax) rmax = t; }
  }
  if (viol) for (long long i = 0; i < NS; i++) if (ld(G, i) * Q > P * Wof(i)) { prim = i; break; }
  int x0ok = Wof(NS - 1) > 0;
  printf("max G↑(W)/W = %.9f   violações de Q·G↑(W) ≤ P·W: %lld (primeira %lld)   W(x0) > 0: %s\n", rmax, viol, prim, x0ok ? "sim" : "NÃO");
  printf("%s   (%.1f s)\n", (viol == 0 && x0ok) ? "CERTIFICADO OK" : "FALHOU", omp_get_wtime() - t0);
  return (viol == 0 && x0ok) ? 0 : 3;
}
