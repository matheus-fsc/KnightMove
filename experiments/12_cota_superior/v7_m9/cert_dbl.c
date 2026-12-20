// cert_dbl.c — checador INDEPENDENTE do certificado da cota superior, em double com arredondamento para +∞.
// Cópia do cert_int64.c (escrito a partir da Definição def:G da nota, sem consultar cotasup*.c nem
// verifica_inteiro.c), trocando o ponto fixo int64 por double com fesetround(FE_UPWARD) em cada thread.
// Todas as quantidades são ≥ 0 e as operações são somas, produtos, divisões e máximos: com FE_UPWARD o valor
// calculado é ≥ o exato. w (float32) é lido e convertido EXATAMENTE para double (sem escala).
// Verifica  G↑(w)(x) ≤ λ↓·w(x)  para todo x (λ↓ = decimal dado arredondado para baixo), e w(x0) > 0.
// Formato de w: o do cert_int64.c (3^(2m+1) float32, idx(x) = Σ x_j 3^(j-1), fronteira de coluna).
// Compilar: gcc -O2 -march=native -frounding-math -fopenmp (NUNCA -ffast-math). Memória: w float + 2 double.
// Uso: ./cert_dbl m na nb ng lambda_decimal w.f32
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <math.h>
#include <fenv.h>
#include <omp.h>
#pragma STDC FENV_ACCESS ON
static int m; static int64_t N3[64]; static long long NS;
static void falha(const char *s, long long i){ fprintf(stderr, "ERRO: %s (%lld)\n", s, i); exit(2); }
int main(int argc, char **argv){
  if (argc < 7) { fprintf(stderr, "uso: m na nb ng lambda w.f32\n"); return 1; }
  m = atoi(argv[1]); int na = atoi(argv[2]), nb = atoi(argv[3]), ng = atoi(argv[4]);
  int n = 2 * m + 1; N3[0] = 1; for (int i = 1; i <= n; i++) N3[i] = N3[i - 1] * 3; NS = N3[n];
  fesetround(FE_DOWNWARD); double lam = strtod(argv[5], 0); fesetround(FE_TONEAREST);   // λ↓
  FILE *f = fopen(argv[6], "rb"); if (!f) { perror("w"); return 1; }
  float *w = malloc(NS * sizeof(float)); if (fread(w, sizeof(float), NS, f) != (size_t)NS) falha("arquivo curto", 0);
  fgetc(f); if (!feof(f)) falha("arquivo maior que 3^(2m+1) float32", 0); fclose(f);
  long long npos = 0;
  for (long long i = 0; i < NS; i++) { if (!(w[i] >= 0) || isinf(w[i])) falha("w negativo/NaN/inf", i); if (w[i] > 0) npos++; }
  double *A = malloc(NS * 8), *B = malloc(NS * 8); if (!A || !B) falha("memória", 0);
  int b0[4] = {na, na, nb, nb}, b1[2] = {ng, ng};
  double e0[3] = {1, 0, 0}, e1[3] = {1, 0, 0};          // inteiros pequenos: exatos em double
  for (int i = 0; i < 4; i++) { e0[1] += b0[i]; for (int j = i + 1; j < 4; j++) e0[2] += (double)b0[i] * b0[j]; }
  for (int i = 0; i < 2; i++) { e1[1] += b1[i]; for (int j = i + 1; j < 2; j++) e1[2] += (double)b1[i] * b1[j]; }
  int am1[4] = {na, na, ng, ng}, am2[2] = {nb, nb};
  for (int i = 0; i < 4; i++) for (int j = i + 1; j < 4; j++) if (am1[j] < am1[i]) { int t = am1[i]; am1[i] = am1[j]; am1[j] = t; }
  double Tden1[3] = {1, am1[0], (double)am1[0] * am1[1]}, Tden2[3] = {1, am2[0], (double)am2[0] * am2[1]};
  double p64[3] = {1, 64, 4096};
  printf("m=%d Θ=(%d,%d,%d)/64 λ=%s estados=%lld w>0: %lld\n", m, na, nb, ng, argv[5], NS, npos); fflush(stdout);
  double t0 = omp_get_wtime();
  for (int r = 0; r < m; r++) {
    int ru = (r - 1 + m) % m;
    int J[4], nJ = 0;
    if (r + 2 <= m - 1) J[nJ++] = m - 2;
    if (r - 2 >= 0)     J[nJ++] = m + 2;
    if (r + 1 <= m - 1) J[nJ++] = 2 * m - 1;
    if (r - 1 >= 0)     J[nJ++] = 2 * m + 1;
    int nsub = 0, Sm[16], Sz[16];
    for (int mask = 0; mask < (1 << nJ); mask++) { int c = __builtin_popcount(mask); if (c <= 2) { Sm[nsub] = mask; Sz[nsub] = c; nsub++; } }
    double *out = (r % 2 == 0) ? A : B, *in = (r % 2 == 0) ? B : A;
    #pragma omp parallel
    { fesetround(FE_UPWARD);
      #pragma omp for schedule(static)
      for (long long sp = 0; sp < NS; sp++) {
        int s1 = (int)(sp % 3); int64_t base = (sp - s1) / 3;
        double Sk[3] = {0, 0, 0};
        for (int q = 0; q < nsub; q++) {
          if (Sz[q] != s1) continue;
          int64_t idx = base; int ok = 1, tem2m1 = 0;
          for (int t = 0; t < nJ; t++) if (Sm[q] >> t & 1) {
            int j = J[t];
            if (j == 2 * m + 1) { tem2m1 = 1; continue; }
            if ((int)((sp / N3[j]) % 3) == 0) { ok = 0; break; }
            idx -= N3[j - 1];
          }
          if (!ok) continue;
          for (int k = tem2m1; k <= 2; k++) {
            int64_t id2 = idx + (int64_t)(k - tem2m1) * N3[2 * m];
            Sk[k] += (r == 0) ? (double)w[id2] : in[id2];
          }
        }
        double y;
        if (ru == 0 || ru == 1) {
          const double *e = (ru == 0) ? e0 : e1; y = 0;
          for (int k = 0; k <= 2; k++) y += Sk[k] * e[2 - k] / p64[2 - k];      // e_{2-k}(b)/64^{2-k}
        } else if (ru == m - 1 || ru == m - 2) {
          const double *Td = (ru == m - 1) ? Tden1 : Tden2; y = 0;
          for (int d = 0; d <= 2; d++) { double v = Sk[2 - d] * p64[d] / Td[d]; if (v > y) y = v; }
        } else y = Sk[2];
        out[sp] = y;
      }
      fesetround(FE_TONEAREST); }
    printf("passo linha %d ok (%.1f s)\n", r, omp_get_wtime() - t0); fflush(stdout);
  }
  double *G = ((m - 1) % 2 == 0) ? A : B;
  long long viol = 0, zero_mas_G = 0; double rmax = 0;
  #pragma omp parallel reduction(+:viol,zero_mas_G) reduction(max:rmax)
  { fesetround(FE_UPWARD);
    #pragma omp for schedule(static)
    for (long long i = 0; i < NS; i++) {
      if (G[i] == 0) continue;
      if (w[i] == 0) { zero_mas_G++; continue; }
      double q = G[i] / (double)w[i]; if (q > rmax) rmax = q; if (q > lam) viol++;
    }
    fesetround(FE_TONEAREST); }
  int x0ok = w[NS - 1] > 0;
  printf("max G↑(w)/w (arredondado p/ cima) = %.9f   violações (G↑/w > λ↓): %lld   w=0 com G>0: %lld   w(x0) > 0: %s\n",
         rmax, viol, zero_mas_G, x0ok ? "sim" : "NÃO");
  int ok = viol == 0 && zero_mas_G == 0 && x0ok;
  printf("%s   (%.1f s)\n", ok ? "CERTIFICADO OK" : "FALHOU", omp_get_wtime() - t0);
  return ok ? 0 : 3;
}
