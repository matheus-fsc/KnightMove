// amostrador.c -- sorteador exatamente uniforme de tours fechados do cavalo
// (ciclos hamiltonianos do grafo do cavalo) em tabuleiros R x L, pelo metodo
// recursivo de Nijenhuis-Wilf sobre a matriz de transferencia aresta a aresta.
//
// A logica de estados e transicoes e uma copia da de
// KnightMove-nota-colagem/experiments/11_cota_colagem/tmE.c (sem arestas forcadas):
//   estado = 3R casas das colunas c-2, c-1, c; 4 bits por casa:
//     0 = grau 0, 1 = grau 2, 2+k = grau 1, ponta do caminho k (renumerado canonicamente);
//   bit 127 = "ja fechou um ciclo".
//
// Tres passadas, guardando so as fronteiras de coluna (pontos de verificacao):
//   1) para frente: conjuntos B_j de estados alcancaveis na fronteira j (ordenados),
//      pesos para frente g_j (double normalizado + inteiro mod 2^64);
//   2) para tras: para j = L-1..0, reexpande a coluna j+1 a partir de B_j e calcula
//      f_j(s) = no de completamentos de s ate o estado final (double normalizado por
//      fronteira + inteiro mod 2^64); poda de B_j os estados com f = 0;
//   3) sorteio: para j = 0..L-1, reexpande a coluna, recalcula f dentro dela e avanca
//      todas as amostras do lote; na mesma reexpansao calcula as marginais exatas por aresta.
//
// Modo de sorteio: se N < 2^63 usa inteiros exatos (escolhe "entra" com probabilidade
// exatamente f_in/(f_in+f_out), por rejeicao); senao usa double (erro relativo < 1e-9
// na probabilidade de cada tour; ver README.md).
//
// VERBOSO=1: estatisticas por coluna na passada 1 (stderr); SO_FRENTE=1: para depois da passada 1
// variavel de ambiente FORCA_DOUBLE=1: usa o modo double mesmo quando N < 2^63 (para testa-lo)
// uso: amostrador R L S semente [arq_amostras|-] [arq_marginais|-] [arq_arestas|-]
//   arq_amostras: uma linha por tour, bits de decisao em hexadecimal (bit i = decisao i)
//   arq_marginais: uma linha por aresta existente: i r1 c1 r2 c2 marg_double cont_exata
//   arq_arestas: tabela bit -> aresta (i r1 c1 r2 c2), so arestas existentes
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
#include <time.h>
#include <sys/resource.h>

typedef unsigned __int128 u128;
static const u128 VAZIO = ~(u128)0;

static int R, L, NV, ne, ea[64], eb[64], fin[64];

static double agora(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec + 1e-9 * t.tv_nsec; }
static double rss_mb(void) { struct rusage u; getrusage(RUSAGE_SELF, &u); return u.ru_maxrss / 1024.0; }
static void *xmalloc(size_t n) { void *p = malloc(n ? n : 1); if (!p) { fprintf(stderr, "sem memoria (%zu bytes)\n", n); exit(1); } return p; }
static void *xcalloc(size_t n, size_t s) { void *p = calloc(n ? n : 1, s); if (!p) { fprintf(stderr, "sem memoria\n"); exit(1); } return p; }

// ---------------- estados (copiado de tmE.c) ----------------
static void dec(u128 k, int *c, int *f) { for (int i = 0; i < NV; i++) c[i] = (int)((k >> (4 * i)) & 15); *f = (int)(k >> 127); }
static u128 enc(int *c, int nv, int f) {   // canoniza rotulos por ordem de aparicao
    int mp[16]; for (int i = 0; i < 16; i++) mp[i] = -1; int nx = 0; u128 k = 0;
    for (int i = 0; i < nv; i++) { int v = c[i];
        if (v >= 2) { int l = v - 2; if (mp[l] < 0) mp[l] = nx++; v = 2 + mp[l]; }
        k |= (u128)v << (4 * i); }
    if (f) k |= (u128)1 << 127; return k; }

// transicao pela aresta e: bit 1 = ramo "fora" vivo (filho *ko), bit 2 = ramo "dentro" vivo (*ki)
static int transicao(u128 k, int e, u128 *ko, u128 *ki) {
    int c[32], f, r = 0; dec(k, c, &f); int a = ea[e], b = eb[e], fe = fin[e];
    if (fe < 0 || c[fe] == 1) { *ko = k; r |= 1; }
    else if (fe != a) return 0;           // casa finalizada sem grau 2 e esta aresta nao a toca
    int da = c[a] == 0 ? 0 : c[a] == 1 ? 2 : 1, db = c[b] == 0 ? 0 : c[b] == 1 ? 2 : 1;
    if (f || da == 2 || db == 2) return r;
    if (da == 0 && db == 0) { c[a] = c[b] = 2 + 14; }
    else if (da == 0) { c[a] = c[b]; c[b] = 1; }
    else if (db == 0) { c[b] = c[a]; c[a] = 1; }
    else if (c[a] == c[b]) { f = 1; c[a] = c[b] = 1; }
    else { int old = c[b], nw = c[a]; for (int j = 0; j < NV; j++) if (c[j] == old) c[j] = nw; c[a] = c[b] = 1; }
    if (fe >= 0 && c[fe] != 1) return r;
    *ki = enc(c, NV, f); return r | 2;
}
// finaliza a coluna c-2 e desloca
static int desloca(u128 k, u128 *nk) {
    int c[32], f; dec(k, c, &f);
    for (int j = 0; j < R; j++) if (c[j] != 1) return 0;
    if (f) for (int j = R; j < NV; j++) if (c[j] != 1) return 0;
    *nk = enc(c + R, 2 * R, f); return 1;
}

// ---------------- tabela de espalhamento chave -> indice ----------------
typedef struct { u128 *k; int32_t *v; size_t cap, n; u128 *arr; size_t acap; } HM;
static size_t hsh(u128 k) { uint64_t a = (uint64_t)k, b = (uint64_t)(k >> 64);
    uint64_t h = a * 0x9E3779B97F4A7C15ULL ^ (b + 0x632BE59BD9B4E019ULL) * 0xC2B2AE3D27D4EB4FULL;
    h ^= h >> 29; h *= 0xBF58476D1CE4E5B9ULL; h ^= h >> 32; return (size_t)h; }
static void hm_ini(HM *h, size_t cap) { size_t c = 1024; while (c < cap) c <<= 1; h->cap = c; h->n = 0;
    h->k = xmalloc(c * sizeof(u128)); h->v = xmalloc(c * sizeof(int32_t));
    for (size_t i = 0; i < c; i++) h->k[i] = VAZIO; h->acap = c / 2; h->arr = xmalloc(h->acap * sizeof(u128)); }
static void hm_cresce(HM *h) { size_t c = h->cap * 2; u128 *k = xmalloc(c * sizeof(u128)); int32_t *v = xmalloc(c * sizeof(int32_t));
    for (size_t i = 0; i < c; i++) k[i] = VAZIO;
    for (size_t i = 0; i < h->cap; i++) if (h->k[i] != VAZIO) { size_t j = hsh(h->k[i]) & (c - 1);
        while (k[j] != VAZIO) j = (j + 1) & (c - 1); k[j] = h->k[i]; v[j] = h->v[i]; }
    free(h->k); free(h->v); h->k = k; h->v = v; h->cap = c; }
static int32_t hm_add(HM *h, u128 key) {
    if (h->n * 10 >= h->cap * 7) hm_cresce(h);
    size_t i = hsh(key) & (h->cap - 1);
    while (h->k[i] != VAZIO) { if (h->k[i] == key) return h->v[i]; i = (i + 1) & (h->cap - 1); }
    if (h->n >= 0x7fffffffULL) { fprintf(stderr, "camada grande demais para int32\n"); exit(1); }
    h->k[i] = key; h->v[i] = (int32_t)h->n;
    if (h->n == h->acap) { h->acap *= 2; h->arr = realloc(h->arr, h->acap * sizeof(u128)); if (!h->arr) { fprintf(stderr, "sem memoria\n"); exit(1); } }
    h->arr[h->n] = key; return (int32_t)h->n++;
}

static int cmp128(const void *x, const void *y) { u128 a = *(const u128 *)x, b = *(const u128 *)y; return a < b ? -1 : a > b; }
static int64_t busca(const u128 *A, int64_t n, u128 k) { int64_t lo = 0, hi = n - 1;
    while (lo <= hi) { int64_t m = (lo + hi) >> 1; if (A[m] == k) return m; if (A[m] < k) lo = m + 1; else hi = m - 1; } return -1; }

// ---------------- coluna expandida ----------------
typedef struct { int64_t n[65]; int32_t *ch[64]; int32_t *ult; } Col;
static int64_t max_intra = 0, max_col_tot = 0;

// expande a coluna a partir da fronteira B (nB estados). Se *Bn == NULL, constroi a proxima
// fronteira (ordenada, sem repeticao); senao liga o fim da coluna a ela por busca binaria.
static void expande(Col *C, const u128 *B, int64_t nB, u128 **Bn, int64_t *nBn) {
    const u128 *cur = B; u128 *curp = NULL; int64_t n = nB; C->n[0] = nB; int64_t tot = nB;
    for (int t = 0; t < ne; t++) {
        HM h; hm_ini(&h, (size_t)(2 * n + 16));
        int32_t *ch = xmalloc((size_t)(2 * n + 1) * sizeof(int32_t));
        for (int64_t x = 0; x < n; x++) { u128 ko, ki; int r = transicao(cur[x], t, &ko, &ki);
            ch[2 * x] = (r & 1) ? hm_add(&h, ko) : -1; ch[2 * x + 1] = (r & 2) ? hm_add(&h, ki) : -1; }
        free(h.k); free(h.v); free(curp);
        curp = h.arr; cur = curp; n = (int64_t)h.n; C->ch[t] = ch; C->n[t + 1] = n; tot += n;
        if (n > max_intra) max_intra = n;
    }
    if (tot > max_col_tot) max_col_tot = tot;
    u128 *nk = xmalloc((size_t)(n + 1) * sizeof(u128)); char *ok = xmalloc((size_t)n + 1);
    for (int64_t x = 0; x < n; x++) ok[x] = (char)desloca(cur[x], &nk[x]);
    free(curp);
    if (*Bn == NULL) { u128 *T = xmalloc((size_t)(n + 1) * sizeof(u128)); int64_t m = 0;
        for (int64_t x = 0; x < n; x++) if (ok[x]) T[m++] = nk[x];
        qsort(T, (size_t)m, sizeof(u128), cmp128); int64_t u = 0;
        for (int64_t i = 0; i < m; i++) if (u == 0 || T[i] != T[u - 1]) T[u++] = T[i];
        *Bn = realloc(T, (size_t)(u + 1) * sizeof(u128)); *nBn = u; }
    C->ult = xmalloc((size_t)(n + 1) * sizeof(int32_t));
    for (int64_t x = 0; x < n; x++) C->ult[x] = ok[x] ? (int32_t)busca(*Bn, *nBn, nk[x]) : -1;
    free(nk); free(ok);
}
static void libera(Col *C) { for (int t = 0; t < ne; t++) free(C->ch[t]); free(C->ult); }

// f dentro da coluna, de tras para frente, a partir de fB (fronteira seguinte)
static void f_coluna(const Col *C, const double *fB, const uint64_t *fxB, double **F, uint64_t **FX) {
    int64_t n = C->n[ne]; F[ne] = xmalloc((size_t)(n + 1) * 8); FX[ne] = xmalloc((size_t)(n + 1) * 8);
    for (int64_t x = 0; x < n; x++) { int32_t y = C->ult[x]; F[ne][x] = y >= 0 ? fB[y] : 0; FX[ne][x] = y >= 0 ? fxB[y] : 0; }
    for (int t = ne - 1; t >= 0; t--) { n = C->n[t]; F[t] = xmalloc((size_t)(n + 1) * 8); FX[t] = xmalloc((size_t)(n + 1) * 8);
        const int32_t *ch = C->ch[t];
        for (int64_t x = 0; x < n; x++) { double s = 0; uint64_t sx = 0;
            if (ch[2 * x] >= 0) { s += F[t + 1][ch[2 * x]]; sx += FX[t + 1][ch[2 * x]]; }
            if (ch[2 * x + 1] >= 0) { s += F[t + 1][ch[2 * x + 1]]; sx += FX[t + 1][ch[2 * x + 1]]; }
            F[t][x] = s; FX[t][x] = sx; } }
}

// ---------------- RNG xoshiro256** ----------------
static uint64_t rs[4];
static uint64_t rotl(uint64_t x, int k) { return (x << k) | (x >> (64 - k)); }
static uint64_t rnd(void) { uint64_t r = rotl(rs[1] * 5, 7) * 9, t = rs[1] << 17;
    rs[2] ^= rs[0]; rs[3] ^= rs[1]; rs[1] ^= rs[2]; rs[0] ^= rs[3]; rs[2] ^= t; rs[3] = rotl(rs[3], 45); return r; }
static void semear(uint64_t s) { for (int i = 0; i < 4; i++) { s += 0x9E3779B97F4A7C15ULL; uint64_t z = s;
    z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ULL; z = (z ^ (z >> 27)) * 0x94D049BB133111EBULL; rs[i] = z ^ (z >> 31); } }
static uint64_t unif_int(uint64_t m) {  // uniforme exato em [0, m), por rejeicao
    uint64_t lim = UINT64_MAX - (UINT64_MAX % m + 1) % m; uint64_t r; do r = rnd(); while (r > lim); return r % m; }
static double unif01(void) { return (rnd() >> 11) * 0x1.0p-53; }

// ---------------- geometria ----------------
static void absv(int i, int col, int *r, int *c) { if (i < R) { *r = i; *c = col - 2; } else if (i < 2 * R) { *r = i - R; *c = col - 1; } else { *r = i - 2 * R; *c = col; } }
static int aresta(int bit, int *r1, int *c1, int *r2, int *c2) {  // 1 se a aresta existe no tabuleiro
    int col = bit / ne, e = bit % ne; absv(ea[e], col, r1, c1); absv(eb[e], col, r2, c2);
    return *c1 >= 0 && *c2 >= 0 && *c1 < L && *c2 < L; }

// confere: so arestas de cavalo no tabuleiro, todo grau 2, um unico ciclo cobrindo tudo
static int confere(const uint64_t *bits) {
    int NC = R * L; int *adj = xmalloc(sizeof(int) * 2 * NC), *deg = xcalloc(NC, sizeof(int)); int ok = 1;
    for (int i = 0; i < L * ne && ok; i++) if ((bits[i >> 6] >> (i & 63)) & 1) {
        int r1, c1, r2, c2; if (!aresta(i, &r1, &c1, &r2, &c2)) { ok = 0; break; }
        int dr = abs(r1 - r2), dc = abs(c1 - c2); if (!((dr == 1 && dc == 2) || (dr == 2 && dc == 1))) { ok = 0; break; }
        int u = r1 * L + c1, v = r2 * L + c2; if (deg[u] >= 2 || deg[v] >= 2) { ok = 0; break; }
        adj[2 * u + deg[u]++] = v; adj[2 * v + deg[v]++] = u; }
    for (int v = 0; v < NC && ok; v++) if (deg[v] != 2) ok = 0;
    if (ok) { int prev = -1, cur = 0, cnt = 0; do { int nx = adj[2 * cur] != prev ? adj[2 * cur] : adj[2 * cur + 1];
            prev = cur; cur = nx; cnt++; } while (cur != 0 && cnt <= NC); if (cnt != NC) ok = 0; }
    free(adj); free(deg); return ok;
}

int main(int argc, char **argv) {
    if (argc < 5) { fprintf(stderr, "uso: %s R L S semente [amostras|-] [marginais|-] [arestas|-]\n", argv[0]); return 1; }
    R = atoi(argv[1]); L = atoi(argv[2]); int64_t S = atoll(argv[3]); semear(strtoull(argv[4], 0, 10));
    const char *fa = argc > 5 ? argv[5] : "-", *fm = argc > 6 ? argv[6] : "-", *fe = argc > 7 ? argv[7] : "-";
    if (R < 3 || R > 9) { fprintf(stderr, "R entre 3 e 9 (rotulos de 4 bits)\n"); return 1; }
    NV = 3 * R;
    for (int rr = 0; rr < R; rr++) for (int r = 0; r < R; r++) if (abs(r - rr) == 1) { ea[ne] = rr; eb[ne] = 2 * R + r; ne++; }
    for (int r = 0; r < R; r++) for (int rr = 0; rr < R; rr++) if (abs(r - rr) == 2) { ea[ne] = R + rr; eb[ne] = 2 * R + r; ne++; }
    for (int e = 0; e < ne; e++) fin[e] = -1;
    for (int v = 0; v < R; v++) { int ult = -1; for (int e = 0; e < ne; e++) if (ea[e] == v) ult = e; if (ult >= 0) fin[ult] = v; }
    int NB = L * ne;   // numero de decisoes (bits)
    if (strcmp(fe, "-")) { FILE *F = fopen(fe, "w");
        for (int i = 0; i < NB; i++) { int r1, c1, r2, c2; if (aresta(i, &r1, &c1, &r2, &c2)) fprintf(F, "%d %d %d %d %d\n", i, r1, c1, r2, c2); }
        fclose(F); }

    // ---- passada 1: para frente ----
    double t0 = agora();
    u128 **B = xcalloc(L + 1, sizeof(u128 *)); int64_t *nB = xcalloc(L + 1, 8);
    double **gB = xcalloc(L + 1, sizeof(double *)); double *logG = xcalloc(L + 1, 8);
    uint64_t *gx = NULL;
    { int c[32]; for (int i = 0; i < 2 * R; i++) c[i] = 1; B[0] = xmalloc(sizeof(u128)); B[0][0] = enc(c, 2 * R, 0); nB[0] = 1;
      gB[0] = xmalloc(8); gB[0][0] = 1; gx = xmalloc(8); gx[0] = 1; }
    int64_t somaB = 1;
    for (int j = 0; j < L; j++) {
        Col C; B[j + 1] = NULL; expande(&C, B[j], nB[j], &B[j + 1], &nB[j + 1]); somaB += nB[j + 1];
        double *g = xmalloc((size_t)nB[j] * 8); uint64_t *x = xmalloc((size_t)nB[j] * 8);
        memcpy(g, gB[j], (size_t)nB[j] * 8); memcpy(x, gx, (size_t)nB[j] * 8);
        for (int t = 0; t < ne; t++) { int64_t m = C.n[t + 1]; double *g2 = xcalloc(m + 1, 8); uint64_t *x2 = xcalloc(m + 1, 8);
            for (int64_t s = 0; s < C.n[t]; s++) for (int q = 0; q < 2; q++) { int32_t y = C.ch[t][2 * s + q]; if (y >= 0) { g2[y] += g[s]; x2[y] += x[s]; } }
            free(g); free(x); g = g2; x = x2; }
        double *gn = xcalloc(nB[j + 1] + 1, 8); uint64_t *xn = xcalloc(nB[j + 1] + 1, 8); double tot = 0;
        for (int64_t s = 0; s < C.n[ne]; s++) { int32_t y = C.ult[s]; if (y >= 0) { gn[y] += g[s]; xn[y] += x[s]; tot += g[s]; } }
        for (int64_t s = 0; s < nB[j + 1]; s++) gn[s] /= tot;
        gB[j + 1] = gn; logG[j + 1] = logG[j] + log(tot); free(g); free(x); free(gx); gx = xn;
        if (getenv("VERBOSO")) { int64_t ct = 0, mi = 0; for (int t = 0; t <= ne; t++) { ct += C.n[t]; if (C.n[t] > mi) mi = C.n[t]; }
            fprintf(stderr, "col %d: fronteira=%lld estados_na_coluna=%lld max_camada=%lld t=%.2fs rss_MB=%.1f\n",
                    j + 1, (long long)nB[j + 1], (long long)ct, (long long)mi, agora() - t0, rss_mb()); }
        libera(&C);
    }
    // estado final: todas as 2R casas de grau 2 e ciclo fechado
    u128 kfim; { int c[32]; for (int i = 0; i < 2 * R; i++) c[i] = 1; kfim = enc(c, 2 * R, 1); }
    if (getenv("SO_FRENTE")) { printf("SO_FRENTE: passada1_s=%.3f estados_fronteira_soma=%lld max_camada_intra=%lld max_estados_por_coluna=%lld rss_MB=%.1f\n",
        agora() - t0, (long long)somaB, (long long)max_intra, (long long)max_col_tot, rss_mb()); return 0; }
    int64_t ifim = busca(B[L], nB[L], kfim);
    if (ifim < 0) { printf("R=%d L=%d: nenhum tour (estado final inalcancavel)\n", R, L); return 0; }
    uint64_t Nx = gx[ifim]; double logN = logG[L] + log(gB[L][ifim]); free(gx);
    double t1 = agora();
    printf("R=%d L=%d arestas_por_coluna=%d decisoes=%d\n", R, L, ne, NB);
    printf("passada1_s=%.3f estados_fronteira_soma=%lld max_camada_intra=%lld max_estados_por_coluna=%lld rss_MB=%.1f\n",
           t1 - t0, (long long)somaB, (long long)max_intra, (long long)max_col_tot, rss_mb());
    printf("N_mod_2^64=%llu log_N=%.15g log10_N=%.6f\n", (unsigned long long)Nx, logN, logN / log(10));

    // ---- passada 2: para tras ----
    double **fB = xcalloc(L + 1, sizeof(double *)); uint64_t **fxB = xcalloc(L + 1, sizeof(uint64_t *)); double *logF = xcalloc(L + 1, 8);
    fB[L] = xcalloc(nB[L] + 1, 8); fxB[L] = xcalloc(nB[L] + 1, 8); fB[L][ifim] = 1; fxB[L][ifim] = 1;
    // poda a fronteira final ao estado final
    { u128 k = B[L][ifim]; double gg = gB[L][ifim]; B[L][0] = k; gB[L][0] = gg; fB[L][0] = 1; fxB[L][0] = 1; nB[L] = 1; }
    int64_t somaPoda = 1; double minrel = 1;
    for (int j = L - 1; j >= 0; j--) {
        Col C; expande(&C, B[j], nB[j], &B[j + 1], &nB[j + 1]);
        double *F[65]; uint64_t *FX[65]; f_coluna(&C, fB[j + 1], fxB[j + 1], F, FX);
        double mx = 0; for (int64_t s = 0; s < nB[j]; s++) if (F[0][s] > mx) mx = F[0][s];
        int64_t u = 0;   // poda: so estados com f > 0
        for (int64_t s = 0; s < nB[j]; s++) if (F[0][s] > 0) {
            double v = F[0][s] / mx; if (v < minrel) minrel = v;
            B[j][u] = B[j][s]; gB[j][u] = gB[j][s]; F[0][u] = v; FX[0][u] = FX[0][s]; u++; }
        nB[j] = u; somaPoda += u; logF[j] = logF[j + 1] + log(mx);
        fB[j] = realloc(F[0], (size_t)(u + 1) * 8); fxB[j] = realloc(FX[0], (size_t)(u + 1) * 8);
        for (int t = 1; t <= ne; t++) { free(F[t]); free(FX[t]); }
        libera(&C);
        // conferencia: sum_s g_j(s) f_j(s) = N em toda fronteira
        double z = 0; for (int64_t s = 0; s < u; s++) z += gB[j][s] * fB[j][s];
        double lz = log(z) + logG[j] + logF[j];
        if (fabs(lz - logN) > 1e-9 * fmax(1, fabs(logN))) { fprintf(stderr, "inconsistencia na fronteira %d: %.15g vs %.15g\n", j, lz, logN); return 2; }
    }
    double logN2 = logF[0] + log(fB[0][0]);
    int exato = logN < log(9.2e18) && fxB[0][0] == Nx && !getenv("FORCA_DOUBLE");   // FORCA_DOUBLE=1 testa o modo double
    double t2 = agora();
    printf("passada2_s=%.3f estados_fronteira_apos_poda=%lld min_f_relativo=%.3g rss_MB=%.1f\n", t2 - t1, (long long)somaPoda, minrel, rss_mb());
    printf("log_N_tras=%.15g modo_sorteio=%s\n", logN2, exato ? "inteiro_exato" : "double");

    // ---- passada 3: sorteio + marginais ----
    int W = (NB + 63) / 64;
    uint64_t *bits = xcalloc((size_t)(S > 0 ? S : 1) * W, 8); int32_t *cur = xcalloc(S > 0 ? S : 1, 4);
    double *marg = xcalloc(NB, 8);
    for (int j = 0; j < L; j++) {
        Col C; expande(&C, B[j], nB[j], &B[j + 1], &nB[j + 1]);
        double *F[65]; uint64_t *FX[65]; f_coluna(&C, fB[j + 1], fxB[j + 1], F, FX);
        // marginais: P(aresta t) = sum_s g_t(s) f_{t+1}(in(s)) / sum_s g_t(s) f_t(s)
        double *g = xmalloc((size_t)(nB[j] + 1) * 8); memcpy(g, gB[j], (size_t)nB[j] * 8);
        for (int t = 0; t < ne; t++) { double num = 0, den = 0; int64_t m = C.n[t + 1];
            double *g2 = xcalloc(m + 1, 8);
            for (int64_t s = 0; s < C.n[t]; s++) { den += g[s] * F[t][s];
                int32_t yo = C.ch[t][2 * s], yi = C.ch[t][2 * s + 1];
                if (yi >= 0) { num += g[s] * F[t + 1][yi]; g2[yi] += g[s]; }
                if (yo >= 0) g2[yo] += g[s]; }
            marg[j * ne + t] = den > 0 ? num / den : 0; free(g); g = g2; }
        free(g);
        // avanca as amostras pela coluna
        for (int64_t a = 0; a < S; a++) { int32_t s = cur[a]; uint64_t *bb = bits + (size_t)a * W;
            for (int t = 0; t < ne; t++) { int32_t yo = C.ch[t][2 * s], yi = C.ch[t][2 * s + 1]; int entra;
                if (exato) { uint64_t fo = yo >= 0 ? FX[t + 1][yo] : 0, fi = yi >= 0 ? FX[t + 1][yi] : 0;
                    entra = fi > 0 && unif_int(fo + fi) < fi; }
                else { double fo = yo >= 0 ? F[t + 1][yo] : 0, fi = yi >= 0 ? F[t + 1][yi] : 0;
                    entra = fi > 0 && unif01() * (fo + fi) < fi; }
                if (entra) { s = yi; int i = j * ne + t; bb[i >> 6] |= 1ULL << (i & 63); } else s = yo;
                if (s < 0) { fprintf(stderr, "amostra %lld caiu em estado morto\n", (long long)a); return 3; } }
            s = C.ult[s]; if (s < 0) { fprintf(stderr, "amostra %lld rejeitada no deslocamento\n", (long long)a); return 3; }
            cur[a] = s; }
        for (int t = 0; t <= ne; t++) { free(F[t]); free(FX[t]); }
        libera(&C);
    }
    double t3 = agora();
    int64_t ruins = 0; for (int64_t a = 0; a < S; a++) if (!confere(bits + (size_t)a * W)) ruins++;
    double t4 = agora();
    printf("passada3_s=%.3f amostras=%lld conferencia_s=%.3f tours_invalidos=%lld rss_MB=%.1f\n", t3 - t2, (long long)S, t4 - t3, (long long)ruins, rss_mb());
    double sm = 0; for (int i = 0; i < NB; i++) sm += marg[i];
    printf("soma_marginais=%.12f (deve ser R*L=%d)\n", sm, R * L);
    if (strcmp(fm, "-")) { FILE *F = fopen(fm, "w");
        for (int i = 0; i < NB; i++) { int r1, c1, r2, c2; if (aresta(i, &r1, &c1, &r2, &c2))
            fprintf(F, "%d %d %d %d %d %.17g\n", i, r1, c1, r2, c2, marg[i]); }
        fclose(F); }
    if (strcmp(fa, "-")) { FILE *F = fopen(fa, "w"); int nh = (NB + 3) / 4;
        char *buf = xmalloc(nh + 2);
        for (int64_t a = 0; a < S; a++) { uint64_t *bb = bits + (size_t)a * W;
            for (int h = 0; h < nh; h++) { int v = 0; for (int q = 0; q < 4; q++) { int i = 4 * h + q; if (i < NB && ((bb[i >> 6] >> (i & 63)) & 1)) v |= 1 << q; }
                buf[nh - 1 - h] = "0123456789abcdef"[v]; }
            buf[nh] = '\n'; fwrite(buf, 1, nh + 1, F); }
        fclose(F); free(buf); }
    return ruins ? 4 : 0;
}
