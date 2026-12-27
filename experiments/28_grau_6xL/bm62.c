// bm62.c -- Berlekamp-Massey incremental mod 4 primos p = 2^62 - c (c pequeno), uma thread por primo (exp. 28).
//
// Le termos.txt (linhas "L r1 r2 r3 r4", L = 1, 2, ...), acrescenta a_0 = 0 (N(R x 0) = 0, como no exp. 21) e
// atualiza a complexidade linear k a cada BLOCO termos. Se o arquivo ainda cresce, espera.
//   k = menor ordem de recorrencia que gera o prefixo; grau_C = grau do polinomio de conexao (candidato a Q).
//   k e cota inferior rigorosa da ordem sobre os racionais; a igualdade nao e provada pelo prefixo.
// Criterio de parada: nos 4 primos, k parado ha >= FOLGA termos E numero de termos >= 2k + FOLGA. Cria <termos>.PARE.
// uso: bm62 termos.txt saida_Q espera(0|1)     ambiente: PRIMOS, BLOCO (1000), FOLGA (2000), TUDO=1 (nao para antes do fim)
// grava saida_Q.<i>.txt: 1a linha "p k grau_C termos", depois os coeficientes C_0..C_grau
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <unistd.h>
#include <omp.h>
typedef unsigned __int128 u128; typedef uint64_t u64;
#define M62 ((1ULL << 62) - 1)
#define FALHA(...) do { fprintf(stderr, __VA_ARGS__); fputc('\n', stderr); exit(1); } while (0)
typedef struct { u64 p, c, b; long n, k, m, ultimo, lB; u64 *C, *B, *T; } BM;   // lB: grau+1 de B
static inline u64 red(u64 c, u64 p, u128 x) {   // x < 2^128, c < 2^20
    x = (x >> 62) * c + ((u64)x & M62); x = (x >> 62) * c + ((u64)x & M62); u64 y = (u64)x;
    while (y >= p) y -= p; return y; }
static u64 inv(u64 a, u64 c, u64 p) { u64 r = 1, e = p - 2; for (; e; e >>= 1) { if (e & 1) r = red(c, p, (u128)r * a); a = red(c, p, (u128)a * a); } return r; }
static void termo(BM *z, const u64 *s) {        // processa s[z->n]
    long n = z->n++, k = z->k; u64 p = z->p, c = z->c, *C = z->C; u128 a = s[n]; const u64 *q = s + n;
    long i = 1; for (; i + 8 <= k + 1; i += 8) { for (int j = 0; j < 8; j++) a += (u128)C[i + j] * q[-(i + j)]; a = (a >> 62) * c + ((u64)a & M62); }
    for (; i <= k; i++) a += (u128)C[i] * q[-i];
    u64 d = red(c, p, a); if (!d) { z->m++; return; }
    u64 f = p - red(c, p, (u128)d * inv(z->b, c, p)); int sobe = 2 * k <= n;
    if (sobe) memcpy(z->T, C, (size_t)(k + 1) * 8);
    for (long j = 0; j < z->lB; j++) C[j + z->m] = red(c, p, (u128)f * z->B[j] + C[j + z->m]);
    if (sobe) { u64 *t = z->B; z->B = z->T; z->T = t; z->lB = k + 1; z->k = n + 1 - k; z->b = d; z->m = 1; z->ultimo = n; } else z->m++; }
int main(int argc, char **argv) {
    if (argc < 4) FALHA("uso: bm62 termos.txt saida_Q espera");
    long bl = getenv("BLOCO") ? atol(getenv("BLOCO")) : 1000, fo = getenv("FOLGA") ? atol(getenv("FOLGA")) : 2000; int tudo = getenv("TUDO") != NULL;
    long cap = 1 << 21; BM z[4]; u64 *s[4]; char *e = getenv("PRIMOS"); if (!e) FALHA("defina PRIMOS");
    for (int i = 0; i < 4; i++) { memset(&z[i], 0, sizeof(BM)); z[i].p = strtoull(e, &e, 10); if (*e == ',') e++; z[i].c = (1ULL << 62) - z[i].p; if (z[i].c >> 20) FALHA("primo fora de 2^62 - pequeno");
        z[i].C = calloc(cap, 8); z[i].B = calloc(cap, 8); z[i].T = calloc(cap, 8); s[i] = calloc(cap, 8); z[i].C[0] = z[i].B[0] = 1; z[i].b = 1; z[i].m = 1; z[i].lB = 1; z[i].ultimo = -1; }
    FILE *g; while (!(g = fopen(argv[1], "r"))) { if (!atoi(argv[3])) FALHA("sem %s", argv[1]); sleep(1); }
    long n = 1; int acabou = 0, ok = 0; char b[256];   // s[.][0] = 0
    while (!acabou && !ok) {
        long alvo = (n / bl + 1) * bl;
        while (n < alvo) { long pos = ftell(g);
            if (!fgets(b, sizeof b, g) || !strchr(b, '\n')) { clearerr(g); fseek(g, pos, SEEK_SET); if (!atoi(argv[3]) || !access("FIM_TERMOS", F_OK)) { acabou = 1; break; } sleep(1); continue; }
            long L; unsigned long long r[4]; if (sscanf(b, "%ld %llu %llu %llu %llu", &L, r, r + 1, r + 2, r + 3) != 5 || L != n || n >= cap) FALHA("linha ruim em L=%ld", n);
            for (int i = 0; i < 4; i++) s[i][n] = r[i]; n++; }
        #pragma omp parallel for num_threads(4) schedule(static, 1)
        for (int i = 0; i < 4; i++) while (z[i].n < n) termo(&z[i], s[i]);
        ok = 1; for (int i = 0; i < 4; i++) if (n < 2 * z[i].k + fo || n - 1 - z[i].ultimo < fo) ok = 0;
        printf("termos=%ld k= %ld %ld %ld %ld ultima_mudanca= %ld %ld %ld %ld%s\n", n, z[0].k, z[1].k, z[2].k, z[3].k, z[0].ultimo, z[1].ultimo, z[2].ultimo, z[3].ultimo, ok ? " ESTAVEL" : ""); fflush(stdout);
        if (tudo) ok = 0; }
    if (ok) { char q[4096]; snprintf(q, sizeof q, "%s.PARE", argv[1]); FILE *h = fopen(q, "w"); if (h) fclose(h); }
    for (int i = 0; i < 4; i++) { long gr = z[i].k, imp = 0; while (gr > 0 && !z[i].C[gr]) gr--; for (long j = 1; j <= gr; j += 2) imp += z[i].C[j] != 0;
        u64 c1 = z[i].C[1], c2 = z[i].C[2], p = z[i].p;
        printf("FINAL p=%llu k=%ld grau_C=%ld coef_impares_nao_nulos=%ld C1=%lld C2=%lld termos=%ld folga=%ld\n", (unsigned long long)p, z[i].k, gr, imp,
            c1 > p / 2 ? -(long long)(p - c1) : (long long)c1, c2 > p / 2 ? -(long long)(p - c2) : (long long)c2, n, n - 2 * z[i].k);
        snprintf(b, sizeof b, "%s.%d.txt", argv[2], i); FILE *h = fopen(b, "w"); if (!h) FALHA("nao abre %s", b);
        fprintf(h, "%llu %ld %ld %ld\n", (unsigned long long)p, z[i].k, gr, n); for (long j = 0; j <= gr; j++) fprintf(h, "%llu\n", (unsigned long long)z[i].C[j]); fclose(h); }
    return 0; }
