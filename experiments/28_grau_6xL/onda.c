// onda.c -- N(R x L) mod 4 primos para L = 1, 2, ..., M numa so varredura (exp. 28).
//
// Estados e regras de grau/ponta: os do tmE.c (exp. 11). Diferencas:
//  * As colunas virtuais -2 e -1 entram como casas de grau 2, entao o passo de coluna e o MESMO em toda
//    coluna: a matriz e montada uma vez (camadas esparsas) e depois so se multiplica vetor.
//    N(R x L) = peso do estado FIM (tudo saturado, ciclo fechado) depois da coluna L. FIM nao tem sucessor.
//  * As arestas de cada coluna sao decididas em PARES {e, reflexao de e}. Assim cada camada intermediaria e
//    invariante pela reflexao das linhas, e com SIM=1 guarda-se um representante por orbita (peso = soma da
//    orbita). E exato: reflexao comuta com cada passo, e INI e FIM sao fixos por ela. SIM=0 desliga.
//  * Poda: so ficam os nos alcancaveis de INI e de onde se chega a FIM.
//  * 4 residuos de 64 bits por no (primos < 2^62), somados juntos em AVX2.
//
// uso: onda R M termos.txt [checkpoint]      residuos nos primos da variavel PRIMOS (4, por virgula)
//      onda R 0 -                            so monta e imprime tamanhos
//      onda R -M saida.txt                   pesos em double: imprime ln N e a razao N(L)/N(L-1)
// ambiente: SIM (1), ORDEM (permutacao dos pares), PRAZO_S (para limpo), CADA (checkpoint a cada N colunas),
//           OMP_NUM_THREADS. Para limpo tambem se existir o arquivo <termos.txt>.PARE
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
#include <time.h>
#include <unistd.h>
#include <immintrin.h>
#include <omp.h>
typedef unsigned __int128 u128;
static const u128 VAZIO = ~(u128)0;
#define FALHA(...) do { fprintf(stderr, __VA_ARGS__); fputc('\n', stderr); exit(1); } while (0)
static void *xm(size_t n) { void *p = malloc(n ? n : 1); if (!p) FALHA("sem memoria"); return p; }
static void *xr(void *q, size_t n) { void *p = realloc(q, n); if (!p) FALHA("sem memoria"); return p; }
static double agora(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec + 1e-9 * t.tv_nsec; }

static int R, NV, ne, SIM = 1, np;
static int ea[64], eb[64], par[32][2], ult[16];   // ult[v]: ultimo par que toca a casa v da coluna c-2
// ---------- estado: 4 bits por casa (0 grau 0, 1 grau 2, 2+k ponta do caminho k), bit 127 = fechou ----------
static void dec(u128 k, int *c, int *f) { for (int i = 0; i < NV; i++) c[i] = (int)((k >> (4 * i)) & 15); *f = (int)(k >> 127); }
static u128 enc(const int *c, int nv, int f) { int mp[16]; memset(mp, -1, sizeof mp); int nx = 0; u128 k = 0;
    for (int i = 0; i < nv; i++) { int v = c[i]; if (v >= 2) { if (mp[v - 2] < 0) mp[v - 2] = nx++; v = 2 + mp[v - 2]; } k |= (u128)v << (4 * i); }
    if (f) k |= (u128)1 << 127; return k; }
static u128 canon(const int *c, int nv, int f) { u128 a = enc(c, nv, f); if (!SIM) return a;
    int d[32]; for (int i = 0; i < nv; i++) d[i] = c[(i / R) * R + (R - 1 - i % R)];
    u128 b = enc(d, nv, f); return a < b ? a : b; }
static int poe(int *c, int *f, int e) {   // acrescenta a aresta e; 0 se proibido
    int a = ea[e], b = eb[e]; if (*f || c[a] == 1 || c[b] == 1) return 0;
    if (!c[a] && !c[b]) { int us = 0; for (int j = 0; j < NV; j++) if (c[j] >= 2) us |= 1 << (c[j] - 2);
        int l = 0; while (us >> l & 1) l++; if (l > 13) FALHA("rotulos esgotados"); c[a] = c[b] = 2 + l; }
    else if (!c[a]) { c[a] = c[b]; c[b] = 1; }
    else if (!c[b]) { c[b] = c[a]; c[a] = 1; }
    else if (c[a] == c[b]) { *f = 1; c[a] = c[b] = 1; }
    else { int o = c[b], n = c[a]; for (int j = 0; j < NV; j++) if (c[j] == o) c[j] = n; c[a] = c[b] = 1; }
    return 1; }
// ---------- camadas ----------
typedef struct { u128 *k; uint32_t *v; size_t cap; u128 *arr; size_t n, ac; } Tab;
static size_t hsh(u128 k) { uint64_t a = (uint64_t)k, b = (uint64_t)(k >> 64);
    uint64_t h = a * 0x9E3779B97F4A7C15ULL ^ (b + 0x632BE59BD9B4E019ULL) * 0xC2B2AE3D27D4EB4FULL;
    h ^= h >> 29; h *= 0xBF58476D1CE4E5B9ULL; h ^= h >> 32; return (size_t)h; }
static void tini(Tab *t) { t->cap = 1024; t->k = xm(t->cap * 16); t->v = xm(t->cap * 4); for (size_t i = 0; i < t->cap; i++) t->k[i] = VAZIO;
    t->n = 0; t->ac = 1024; t->arr = xm(t->ac * 16); }
static uint32_t tid(Tab *t, u128 k) {
    if (t->n * 10 >= t->cap * 6) { size_t c = t->cap * 2; free(t->k); free(t->v); t->k = xm(c * 16); t->v = xm(c * 4);
        for (size_t i = 0; i < c; i++) t->k[i] = VAZIO; t->cap = c;
        for (size_t j = 0; j < t->n; j++) { size_t i = hsh(t->arr[j]) & (c - 1); while (t->k[i] != VAZIO) i = (i + 1) & (c - 1); t->k[i] = t->arr[j]; t->v[i] = (uint32_t)j; } }
    size_t i = hsh(k) & (t->cap - 1);
    while (t->k[i] != VAZIO) { if (t->k[i] == k) return t->v[i]; i = (i + 1) & (t->cap - 1); }
    if (t->n == t->ac) { t->ac *= 2; t->arr = xr(t->arr, t->ac * 16); }
    t->k[i] = k; t->v[i] = (uint32_t)t->n; t->arr[t->n] = k; return (uint32_t)t->n++; }
typedef struct { uint32_t *s, *d; size_t n, ac; } Ars;
static void apoe(Ars *a, uint32_t s, uint32_t d) { if (a->n == a->ac) { a->ac = a->ac ? 2 * a->ac : 1024; a->s = xr(a->s, a->ac * 4); a->d = xr(a->d, a->ac * 4); }
    a->s[a->n] = s; a->d[a->n++] = d; }
static Tab T[32]; static Ars A[32];           // A[t]: arestas da camada t para a t+1 (a ultima volta para a 0)
static uint64_t *ip[32]; static uint32_t *ix[32]; static size_t nv[32]; static uint32_t INI, FIM;

static void expande(int t, uint32_t i) {
    int c0[32], f0; dec(T[t].arr[i], c0, &f0);
    for (int m = 0; m < 4; m++) { int c[32], f = f0; memcpy(c, c0, sizeof c); int ok = 1;
        for (int q = 0; q < 2 && ok; q++) if (m >> q & 1) ok = poe(c, &f, par[t][q]);
        for (int v = 0; v < R && ok; v++) if (ult[v] <= t && c[v] != 1) ok = 0;
        if (!ok) continue;
        if (t < np - 1) { apoe(&A[t], i, tid(&T[t + 1], canon(c, NV, f))); continue; }
        for (int v = 0; v < R && ok; v++) if (c[v] != 1) ok = 0;              // coluna c-2 sai saturada
        if (f) for (int v = R; v < NV && ok; v++) if (c[v] != 1) ok = 0;      // ciclo fechado: nada pendente
        if (!ok) continue;
        apoe(&A[t], i, tid(&T[0], canon(c + R, 2 * R, f))); } }

static void monta(void) {
    for (int rr = 0; rr < R; rr++) for (int r = 0; r < R; r++) if (abs(r - rr) == 1) { ea[ne] = rr; eb[ne] = 2 * R + r; ne++; }
    for (int r = 0; r < R; r++) for (int rr = 0; rr < R; rr++) if (abs(r - rr) == 2) { ea[ne] = R + rr; eb[ne] = 2 * R + r; ne++; }
    int us[64] = {0}, p0[32][2];
    for (int e = 0; e < ne; e++) if (!us[e]) for (int g = e + 1; g < ne; g++)
        if (ea[g] / R == ea[e] / R && ea[g] % R == R - 1 - ea[e] % R && eb[g] % R == R - 1 - eb[e] % R) { us[e] = us[g] = 1; p0[np][0] = e; p0[np++][1] = g; }
    if (2 * np != ne) FALHA("aresta sem par na reflexao");
    int o[32]; for (int i = 0; i < np; i++) o[i] = i;
    char *s = getenv("ORDEM"); if (s) for (int i = 0; i < np; i++) { o[i] = (int)strtol(s, &s, 10); if (*s == ',') s++; }
    int vis = 0; for (int i = 0; i < np; i++) { vis |= 1 << o[i]; memcpy(par[i], p0[o[i]], sizeof par[i]); }
    if (vis != (1 << np) - 1) FALHA("ORDEM invalida");
    for (int v = 0; v < R; v++) { ult[v] = 0; for (int i = 0; i < np; i++) for (int q = 0; q < 2; q++) if (ea[par[i][q]] == v) ult[v] = i; }
    for (int t = 0; t < np; t++) tini(&T[t]);
    int c[32]; for (int i = 0; i < 2 * R; i++) c[i] = 1;
    INI = tid(&T[0], canon(c, 2 * R, 0));
    size_t feito[32] = {0}; int col = 0, ult_nova = 0;
    for (int novo = 1; novo; col++) { novo = 0; for (int t = 0; t < np; t++) while (feito[t] < T[t].n) { expande(t, (uint32_t)feito[t]++); novo = 1; } if (novo) ult_nova = col + 1; }
    FIM = tid(&T[0], canon(c, 2 * R, 1)); if (T[0].n > feito[0]) FALHA("FIM nao alcancado");
    size_t alc = 0; for (int t = 0; t < np; t++) alc += T[t].n;
    printf("# R=%d SIM=%d pares=%d fronteira alcancavel=%zu nos/coluna alcancaveis=%zu colunas ate saturar=%d\n", R, SIM, np, T[0].n, alc, ult_nova);
    for (int t = 0; t < np; t++) { free(T[t].k); free(T[t].v); free(T[t].arr); }
    // predecessores (CSR), poda para tras a partir de FIM, renumeracao na ordem de descoberta
    uint8_t *vivo[32]; uint32_t *mapa[32]; uint32_t *pil[32]; size_t topo[32] = {0};
    for (int t = 0; t < np; t++) { size_t n = T[t].n; Ars *a = &A[(t + np - 1) % np];
        ip[t] = xm((n + 1) * 8); memset(ip[t], 0, (n + 1) * 8); ix[t] = xm(a->n * 4);
        for (size_t i = 0; i < a->n; i++) ip[t][a->d[i] + 1]++;
        for (size_t i = 0; i < n; i++) ip[t][i + 1] += ip[t][i];
        for (size_t i = 0; i < a->n; i++) ix[t][ip[t][a->d[i]]++] = a->s[i];
        for (size_t i = n; i > 0; i--) ip[t][i] = ip[t][i - 1]; ip[t][0] = 0;
        free(a->s); free(a->d); vivo[t] = calloc(n, 1); pil[t] = xm(n * 4); mapa[t] = xm(n * 4); }
    vivo[0][FIM] = 1; pil[0][topo[0]++] = FIM;
    for (int novo = 1; novo;) { novo = 0; for (int t = np - 1; t >= 0; t--) { int u = (t + 1) % np;   // camada u -> predecessores em t
        while (topo[u]) { uint32_t d = pil[u][--topo[u]]; novo = 1; for (uint64_t q = ip[u][d]; q < ip[u][d + 1]; q++) { uint32_t s = ix[u][q]; if (!vivo[t][s]) { vivo[t][s] = 1; pil[t][topo[t]++] = s; } } } } }
    if (!vivo[0][INI]) FALHA("INI nao chega a FIM");
    size_t tn = 0, tz = 0;
    for (int t = 0; t < np; t++) { size_t m = 0; for (size_t i = 0; i < T[t].n; i++) mapa[t][i] = vivo[t][i] ? (uint32_t)m++ : UINT32_MAX; nv[t] = m; tn += m; }
    for (int t = 0; t < np; t++) { int s = (t + np - 1) % np; size_t w = 0, m = 0;
        for (size_t i = 0; i < T[t].n; i++) { uint64_t a = ip[t][i], b = ip[t][i + 1]; if (!vivo[t][i]) continue;
            ip[t][m++] = w; for (uint64_t q = a; q < b; q++) if (vivo[s][ix[t][q]]) ix[t][w++] = mapa[s][ix[t][q]]; }
        ip[t][m] = w; tz += w; ix[t] = xr(ix[t], (w ? w : 1) * 4); }
    INI = mapa[0][INI]; FIM = mapa[0][FIM];
    for (int t = 0; t < np; t++) { free(vivo[t]); free(mapa[t]); free(pil[t]); }
    printf("# vivos: fronteira=%zu nos/coluna=%zu arestas/coluna=%zu | por camada:", nv[0], tn, tz); for (int t = 0; t < np; t++) printf(" %zu", nv[t]); printf("\n"); fflush(stdout); }

static uint64_t P[4]; static size_t cor[32][257]; static int nth;
static void divide(void) { nth = omp_get_max_threads(); if (nth > 256) nth = 256;
    for (int t = 0; t < np; t++) { size_t n = nv[t]; uint64_t tot = ip[t][n] + n; size_t i = 0;
        for (int h = 0; h < nth; h++) { while (i < n && ip[t][i] + i < tot * (uint64_t)h / nth) i++; cor[t][h] = i; } cor[t][nth] = n; } }
static void passo(__m256i **V, __m256i *N0) {   // uma coluna; V[0] -> N0
    __m256i p = _mm256_loadu_si256((void *)P);
    #pragma omp parallel num_threads(nth)
    { int h = omp_get_thread_num();
      for (int l = 1; l <= np; l++) { int t = l % np; const __m256i *in = V[l - 1]; __m256i *out = t ? V[t] : N0;
        const uint64_t *I = ip[t]; const uint32_t *X = ix[t];
        for (size_t i = cor[t][h]; i < cor[t][h + 1]; i++) { __m256i s = _mm256_setzero_si256();
            for (uint64_t q = I[i]; q < I[i + 1]; q++) { _mm_prefetch((const char *)&in[X[q + 24]], _MM_HINT_T0);
                __m256i a = _mm256_add_epi64(s, in[X[q]]), b = _mm256_sub_epi64(a, p);
                s = _mm256_castpd_si256(_mm256_blendv_pd(_mm256_castsi256_pd(b), _mm256_castsi256_pd(a), _mm256_castsi256_pd(b))); }
            out[i] = s; }
        #pragma omp barrier
      } } }
static void *al(size_t n) { void *p = aligned_alloc(64, (n + 127) / 64 * 64); if (!p) FALHA("sem memoria"); memset(p, 0, (n + 127) / 64 * 64); return p; }

static void em_double(int M, const char *arq) {
    FILE *g = strcmp(arq, "-") ? fopen(arq, "w") : stdout; if (!g) FALHA("nao abre %s", arq);
    double *V[33]; for (int t = 0; t <= np; t++) V[t] = al(nv[t % np] * 8); V[0][INI] = 1; double lg = 0, ant = NAN;
    for (int L = 1; L <= M; L++) {
        for (int l = 1; l <= np; l++) { int t = l % np;
            #pragma omp parallel for schedule(static, 4096)
            for (size_t i = 0; i < nv[t]; i++) { double s = 0; for (uint64_t q = ip[t][i]; q < ip[t][i + 1]; q++) s += V[l - 1][ix[t][q]]; V[l][i] = s; } }
        double tot = 0; for (size_t i = 0; i < nv[0]; i++) tot += V[np][i];
        double x = V[np][FIM] > 0 ? log(V[np][FIM]) + lg : -INFINITY;
        fprintf(g, "%d %.15g %.15g\n", L, x, exp(x - ant)); ant = x;
        for (size_t i = 0; i < nv[0]; i++) V[0][i] = V[np][i] / tot; lg += log(tot); }
    if (g != stdout) fclose(g); }

int main(int argc, char **argv) {
    if (argc < 4) FALHA("uso: onda R M termos.txt [checkpoint]");
    double t0 = agora(); R = atoi(argv[1]); NV = 3 * R; long M = atol(argv[2]); if (R < 3 || R > 8) FALHA("R fora de 3..8");
    if (getenv("SIM")) SIM = atoi(getenv("SIM")); double prazo = getenv("PRAZO_S") ? atof(getenv("PRAZO_S")) : 1e18;
    long cada = getenv("CADA") ? atol(getenv("CADA")) : 1000;
    monta(); printf("# montagem: %.1f s\n", agora() - t0); fflush(stdout);
    if (!M) return 0;
    if (M < 0) { em_double((int)-M, argv[3]); return 0; }
    for (int t = 0; t < np; t++) { size_t w = ip[t][nv[t]]; ix[t] = xr(ix[t], (w + 32) * 4); memset(ix[t] + w, 0, 128); }  // folga do prefetch
    char *s = getenv("PRIMOS"); if (!s) FALHA("defina PRIMOS=p1,p2,p3,p4");
    for (int i = 0; i < 4; i++) { P[i] = strtoull(s, &s, 10); if (*s == ',') s++; if (!P[i] || P[i] >> 62) FALHA("primo invalido"); }
    divide(); __m256i *V[33]; for (int t = 0; t < np; t++) V[t] = al(nv[t] * 32); __m256i *N0 = al(nv[0] * 32);
    long L0 = 0; ((uint64_t *)&V[0][INI])[0] = 1; for (int i = 1; i < 4; i++) ((uint64_t *)&V[0][INI])[i] = 1;
    const char *ck = argc > 4 ? argv[4] : NULL; FILE *g;
    uint64_t cab[8] = {0x4F4E4441, (uint64_t)R * 2 + SIM, nv[0], 0, P[0], P[1], P[2], P[3]};
    if (ck && (g = fopen(ck, "rb"))) { uint64_t h[8]; if (fread(h, 8, 8, g) != 8) FALHA("checkpoint curto"); L0 = (long)h[3]; h[3] = 0;
        if (memcmp(h, cab, 64) || fread(V[0], 32, nv[0], g) != nv[0]) FALHA("checkpoint de outra rodada"); fclose(g); printf("# retomando da coluna %ld\n", L0); }
    // termos.txt: descarta o que passou do checkpoint (sera recalculado igual) e uma eventual linha truncada
    long lin = 0; off_t pos = 0;
    if (L0) { g = fopen(argv[3], "r"); char b[256]; while (g && lin < L0 && fgets(b, sizeof b, g) && strchr(b, '\n') && atol(b) == lin + 1) { lin++; pos = ftello(g); }
        if (g) fclose(g); if (lin != L0) FALHA("termos.txt tem %ld linhas boas, checkpoint na coluna %ld", lin, L0); if (truncate(argv[3], pos)) FALHA("truncate"); }
    FILE *o = fopen(argv[3], L0 ? "a" : "w"); if (!o) FALHA("nao abre %s", argv[3]);
    char pare[4096], tmp[4096]; snprintf(pare, sizeof pare, "%s.PARE", argv[3]); if (ck) snprintf(tmp, sizeof tmp, "%s.tmp", ck);
    double t1 = agora(); long L = L0;
    while (L < M) { passo(V, N0); __m256i *x = V[0]; V[0] = N0; N0 = x; L++;
        uint64_t *f = (uint64_t *)&V[0][FIM]; fprintf(o, "%ld %llu %llu %llu %llu\n", L, (unsigned long long)f[0], (unsigned long long)f[1], (unsigned long long)f[2], (unsigned long long)f[3]); fflush(o);
        int fim = L == M || agora() - t0 > prazo || (L % 50 == 0 && !access(pare, F_OK));
        if (ck && (fim || L % cada == 0)) { fsync(fileno(o)); g = fopen(tmp, "wb"); cab[3] = (uint64_t)L; if (!g || fwrite(cab, 8, 8, g) != 8 || fwrite(V[0], 32, nv[0], g) != nv[0] || fclose(g) || rename(tmp, ck)) FALHA("checkpoint"); }
        if (fim || L % cada == 0 || L - L0 == 20) { printf("# L=%ld  %.5f s/coluna  total %.0f s\n", L, (agora() - t1) / (double)(L - L0), agora() - t0); fflush(stdout); }
        if (fim) break; }
    fclose(o); return 0; }
