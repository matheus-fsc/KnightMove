// bm_mod.c -- recorrencia linear minima de a_L = (T^L)[fim, ini] modulo primos (< 2^31), por Berlekamp-Massey.
// Le a matriz de matriz_transf.c. Para cada primo p: calcula a_0..a_M mod p (M = 2n + MARGEM, com n o
// numero de estados vivos, que limita o grau), roda BM e imprime o grau minimo e a_L mod p de controle.
// Opcional: grava o polinomio de conexao C(x) = 1 + c_1 x + ... + c_d x^d (= Q(x), denominador) em
// arquivo "Q_<p>.txt".
//
// Uso: bm_mod matriz.txt M p1 [p2 ...]      (M = 0 -> 2n + 200)
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <time.h>

typedef unsigned __int128 u128;
static uint64_t P;
static inline uint64_t mulm(uint64_t a, uint64_t b) { return (uint64_t)((u128)a * b % P); }
static uint64_t powm(uint64_t a, uint64_t e) { uint64_t r = 1; while (e) { if (e & 1) r = mulm(r, a); a = mulm(a, a); e >>= 1; } return r; }
static double agora(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec + 1e-9 * t.tv_nsec; }

int main(int argc, char **argv) {
    if (argc < 4) { fprintf(stderr, "uso: %s matriz.txt M p1 [p2 ...]\n", argv[0]); return 1; }
    FILE *F = fopen(argv[1], "r"); long long n, ini, fim; size_t nnz;
    if (fscanf(F, "%lld %lld %lld %zu", &n, &ini, &fim, &nnz) != 4) return 1;
    int64_t *I = malloc(nnz * 8), *J = malloc(nnz * 8); uint64_t *W = malloc(nnz * 8);
    for (size_t e = 0; e < nnz; e++) { long long a, b; unsigned long long w; if (fscanf(F, "%lld %lld %llu", &a, &b, &w) != 3) return 1; I[e] = a; J[e] = b; W[e] = w; }
    fclose(F);
    for (size_t e = 0; e < nnz; e++) if (W[e] >= (1ULL << 20)) { fprintf(stderr, "peso grande\n"); return 1; }
    { int64_t *dg = calloc(n, 8); for (size_t e = 0; e < nnz; e++) if (++dg[J[e]] >= 4096) { fprintf(stderr, "grau de entrada grande\n"); return 1; } free(dg); }
    long long M = atoll(argv[2]); if (M <= 0) M = 2 * n + 200;
    fprintf(stderr, "n = %lld, nnz = %zu, M = %lld\n", n, nnz, M);
    uint64_t *v = malloc(n * 8), *w = malloc(n * 8), *a = malloc((M + 1) * 8);
    for (int ip = 3; ip < argc; ip++) {
        P = strtoull(argv[ip], NULL, 10); double t0 = agora();
        if (P >= (1ULL << 31)) { fprintf(stderr, "use primos < 2^31\n"); return 1; }
        memset(v, 0, n * 8); v[ini] = 1;
        for (long long L = 0; L <= M; L++) {
            a[L] = v[fim];
            memset(w, 0, n * 8);
            // P < 2^31 e pesos < 2^20: cada termo < 2^51, soma de < 2^12 termos por linha cabe em 64 bits
            for (size_t e = 0; e < nnz; e++) w[J[e]] += v[I[e]] * W[e];
            for (long long x = 0; x < n; x++) w[x] %= P;
            uint64_t *tt = v; v = w; w = tt;
        }
        double t1 = agora();
        // Berlekamp-Massey mod P (C = conexao atual, grau Lg; B = anterior, grau LB)
        uint64_t *C = calloc(M + 2, 8), *B = calloc(M + 2, 8), *T = malloc((M + 2) * 8);
        C[0] = B[0] = 1; long long Lg = 0, LB = 0, m = 1; uint64_t b = 1;
        for (long long k = 0; k <= M; k++) {
            u128 acc = a[k]; uint64_t d;
            for (long long i = 1; i <= Lg; i++) acc += C[i] * a[k - i];   // termos < 2^62
            d = (uint64_t)(acc % P);
            if (d == 0) { m++; continue; }
            uint64_t coef = mulm(d, powm(b, P - 2));
            if (2 * Lg <= k) {
                memcpy(T, C, (Lg + 1) * 8); long long Lold = Lg;
                for (long long i = 0; i <= LB; i++) C[i + m] = (C[i + m] + P - mulm(coef, B[i])) % P;
                Lg = k + 1 - Lg; memcpy(B, T, (Lold + 1) * 8); LB = Lold; b = d; m = 1;
            } else {
                for (long long i = 0; i <= LB; i++) C[i + m] = (C[i + m] + P - mulm(coef, B[i])) % P;
                m++;
            }
        }
        double t2 = agora();
        printf("p %llu grau %lld M %lld folga %lld  a[6..12] =", (unsigned long long)P, Lg, M, M + 1 - 2 * Lg);
        for (int L = 6; L <= 12 && L <= M; L++) printf(" %llu", (unsigned long long)a[L]);
        printf("  (seq %.1fs, BM %.1fs)\n", t1 - t0, t2 - t1); fflush(stdout);
        char nm[64]; snprintf(nm, 64, "Q_%llu.txt", (unsigned long long)P); FILE *G = fopen(nm, "w");
        for (long long i = 0; i <= Lg; i++) fprintf(G, "%llu\n", (unsigned long long)C[i]); fclose(G);
        free(C); free(B); free(T);
    }
    return 0;
}
