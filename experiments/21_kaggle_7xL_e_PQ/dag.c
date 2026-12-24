// dag.c -- tamanho do DAG de fronteira dos tours fechados do cavalo em R x L, por camada:
//   (1) estados alcancaveis (para frente),
//   (2) estados podados (alcancaveis E co-alcancaveis: chegam ao estado final),
//   (3) DAG reduzido "quase-reduzido" (QOBDD): dois nos da mesma camada sao fundidos se tem
//       o mesmo par (classe do filho-0, classe do filho-1); feito de baixo para cima, isso
//       da exatamente uma classe por "funcao resto" (conjunto de completamentos) nao vazia,
//   (4) contagem ZDD: nos do QOBDD cujo filho-1 nao e o terminal 0 (regra de supressao de
//       zeros; ver README.md para por que essa soma e o tamanho do ZDD reduzido).
//
// Estados, transicoes e ordem de variaveis copiados de
// ../15_amostrador_exato/amostrador.c (que copia KnightMove-nota-colagem/.../tmE.c):
// varredura coluna a coluna; dentro da coluna c, as arestas que terminam em c, na ordem do tmE.
//   estado = 3R casas das colunas c-2, c-1, c; 4 bits por casa:
//     0 = grau 0, 1 = grau 2, 2+k = grau 1, ponta do caminho k (canonico); bit 127 = ciclo fechado.
//
// Execucao em pedacos com pontos de verificacao em disco (DIR):
//   dag R L frente DIR j0 j1   -> le B_j0 (ou cria B_0), gera B_{j0+1}..B_{j1} em DIR/B_j.bin
//   dag R L tras   DIR j1 j0   -> le classes de B_j1 (se j1 == L, cria a partir do estado final)
//                                 e, para j = j1-1..j0, reexpande a coluna j e grava DIR/C_j.bin
// Saida (stdout), uma linha por camada de decisao (j,t), t = 0..ne-1 (t = 0 e a fronteira B_j):
//   CAM R L j t real alc poda red zdd
// e no fim do tras com j0 == 0: N (u128 exato) = numero de caminhos aceitos no DAG reduzido.
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <time.h>
#include <sys/resource.h>

typedef unsigned __int128 u128;
static const u128 VAZIO = ~(u128)0;
static int R, L, NV, ne, ea[64], eb[64], fin[64];

static double agora(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec + 1e-9 * t.tv_nsec; }
static double rss_mb(void) { struct rusage u; getrusage(RUSAGE_SELF, &u); return u.ru_maxrss / 1024.0; }
static void *xmalloc(size_t n) { void *p = malloc(n ? n : 1); if (!p) { fprintf(stderr, "sem memoria (%zu bytes)\n", n); exit(1); } return p; }
static void *xcalloc(size_t n, size_t s) { void *p = calloc(n ? n : 1, s); if (!p) { fprintf(stderr, "sem memoria\n"); exit(1); } return p; }

// ---------------- estados (copiado de amostrador.c / tmE.c) ----------------
static void dec(u128 k, int *c, int *f) { for (int i = 0; i < NV; i++) c[i] = (int)((k >> (4 * i)) & 15); *f = (int)(k >> 127); }
static u128 enc(int *c, int nv, int f) {
    int mp[16]; for (int i = 0; i < 16; i++) mp[i] = -1; int nx = 0; u128 k = 0;
    for (int i = 0; i < nv; i++) { int v = c[i];
        if (v >= 2) { int l = v - 2; if (mp[l] < 0) mp[l] = nx++; v = 2 + mp[l]; }
        k |= (u128)v << (4 * i); }
    if (f) k |= (u128)1 << 127; return k; }
static int transicao(u128 k, int e, u128 *ko, u128 *ki) {
    int c[32], f, r = 0; dec(k, c, &f); int a = ea[e], b = eb[e], fe = fin[e];
    if (fe < 0 || c[fe] == 1) { *ko = k; r |= 1; }
    else if (fe != a) return 0;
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
static int desloca(u128 k, u128 *nk) {
    int c[32], f; dec(k, c, &f);
    for (int j = 0; j < R; j++) if (c[j] != 1) return 0;
    if (f) for (int j = R; j < NV; j++) if (c[j] != 1) return 0;
    *nk = enc(c + R, 2 * R, f); return 1;
}

// ---------------- tabela de espalhamento u128 -> indice ----------------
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

// ---------------- coluna expandida (como no amostrador) ----------------
typedef struct { int64_t n[65]; int32_t *ch[64]; int32_t *ult; } Col;
static void expande(Col *C, const u128 *B, int64_t nB, u128 **Bn, int64_t *nBn, int guarda) {
    const u128 *cur = B; u128 *curp = NULL; int64_t n = nB; C->n[0] = nB;
    for (int t = 0; t < ne; t++) {
        HM h; hm_ini(&h, (size_t)(2 * n + 16));
        int32_t *ch = guarda ? xmalloc((size_t)(2 * n + 1) * sizeof(int32_t)) : NULL;
        for (int64_t x = 0; x < n; x++) { u128 ko, ki; int r = transicao(cur[x], t, &ko, &ki);
            int32_t a = (r & 1) ? hm_add(&h, ko) : -1, b = (r & 2) ? hm_add(&h, ki) : -1;
            if (guarda) { ch[2 * x] = a; ch[2 * x + 1] = b; } }
        free(h.k); free(h.v); free(curp);
        curp = h.arr; cur = curp; n = (int64_t)h.n; C->ch[t] = ch; C->n[t + 1] = n;
    }
    u128 *nk = xmalloc((size_t)(n + 1) * sizeof(u128)); char *ok = xmalloc((size_t)n + 1);
    for (int64_t x = 0; x < n; x++) ok[x] = (char)desloca(cur[x], &nk[x]);
    free(curp);
    if (*Bn == NULL) { u128 *T = xmalloc((size_t)(n + 1) * sizeof(u128)); int64_t m = 0;
        for (int64_t x = 0; x < n; x++) if (ok[x]) T[m++] = nk[x];
        qsort(T, (size_t)m, sizeof(u128), cmp128); int64_t u = 0;
        for (int64_t i = 0; i < m; i++) if (u == 0 || T[i] != T[u - 1]) T[u++] = T[i];
        *Bn = realloc(T, (size_t)(u + 1) * sizeof(u128)); *nBn = u; }
    C->ult = NULL;
    if (guarda) { C->ult = xmalloc((size_t)(n + 1) * sizeof(int32_t));
        for (int64_t x = 0; x < n; x++) C->ult[x] = ok[x] ? (int32_t)busca(*Bn, *nBn, nk[x]) : -1; }
    free(nk); free(ok);
}

// ---------------- tabela de pares (lo,hi) -> classe ----------------
typedef struct { uint64_t *k; int32_t *v; size_t cap, n; } PM;
static void pm_ini(PM *p, size_t cap) { size_t c = 1024; while (c < cap) c <<= 1; p->cap = c; p->n = 0;
    p->k = xmalloc(c * 8); p->v = xmalloc(c * 4); memset(p->k, 0xff, c * 8); }
static size_t h64(uint64_t x) { x ^= x >> 31; x *= 0xBF58476D1CE4E5B9ULL; x ^= x >> 29; x *= 0x94D049BB133111EBULL; x ^= x >> 32; return (size_t)x; }
static int32_t pm_add(PM *p, uint64_t key, int *novo) {   // devolve classe 1..n
    if (p->n * 10 >= p->cap * 7) { size_t c = p->cap * 2; uint64_t *k = xmalloc(c * 8); int32_t *v = xmalloc(c * 4); memset(k, 0xff, c * 8);
        for (size_t i = 0; i < p->cap; i++) if (p->k[i] != ~0ULL) { size_t j = h64(p->k[i]) & (c - 1); while (k[j] != ~0ULL) j = (j + 1) & (c - 1); k[j] = p->k[i]; v[j] = p->v[i]; }
        free(p->k); free(p->v); p->k = k; p->v = v; p->cap = c; }
    size_t i = h64(key) & (p->cap - 1);
    while (p->k[i] != ~0ULL) { if (p->k[i] == key) { *novo = 0; return p->v[i]; } i = (i + 1) & (p->cap - 1); }
    p->k[i] = key; p->v[i] = (int32_t)(++p->n); *novo = 1; return p->v[i];
}

// ---------------- E/S ----------------
static char DIR[512];
static void grava_B(int j, const u128 *B, int64_t n) { char nm[600]; snprintf(nm, 600, "%s/B_%d.bin", DIR, j);
    FILE *F = fopen(nm, "wb"); if (!F) { perror(nm); exit(1); } fwrite(&n, 8, 1, F); fwrite(B, 16, (size_t)n, F); fclose(F); }
static u128 *le_B(int j, int64_t *n) { char nm[600]; snprintf(nm, 600, "%s/B_%d.bin", DIR, j);
    FILE *F = fopen(nm, "rb"); if (!F) { perror(nm); exit(1); } if (fread(n, 8, 1, F) != 1) exit(1);
    u128 *B = xmalloc((size_t)(*n + 1) * 16); if (fread(B, 16, (size_t)*n, F) != (size_t)*n) exit(1); fclose(F); return B; }
// classes da fronteira j: cls[n] (0 = morto), k classes, cnt[0..k] (cnt[0] = 0)
static void grava_C(int j, const int32_t *cls, int64_t n, int64_t k, const u128 *cnt) { char nm[600]; snprintf(nm, 600, "%s/C_%d.bin", DIR, j);
    FILE *F = fopen(nm, "wb"); if (!F) { perror(nm); exit(1); } fwrite(&n, 8, 1, F); fwrite(cls, 4, (size_t)n, F); fwrite(&k, 8, 1, F); fwrite(cnt, 16, (size_t)k + 1, F); fclose(F); }
static int32_t *le_C(int j, int64_t *n, int64_t *k, u128 **cnt) { char nm[600]; snprintf(nm, 600, "%s/C_%d.bin", DIR, j);
    FILE *F = fopen(nm, "rb"); if (!F) { perror(nm); exit(1); } if (fread(n, 8, 1, F) != 1) exit(1);
    int32_t *c = xmalloc((size_t)(*n + 1) * 4); if (fread(c, 4, (size_t)*n, F) != (size_t)*n) exit(1);
    if (fread(k, 8, 1, F) != 1) exit(1); *cnt = xmalloc((size_t)(*k + 1) * 16); if (fread(*cnt, 16, (size_t)*k + 1, F) != (size_t)*k + 1) exit(1);
    fclose(F); return c; }

static void imprime_u128(u128 x) { char b[64]; int i = 63; b[i] = 0; if (!x) b[--i] = '0'; while (x) { b[--i] = '0' + (int)(x % 10); x /= 10; } printf("%s", b + i); }
static int real(int j, int t) { int c1 = ea[t] < R ? j - 2 : j - 1; return c1 >= 0; }

int main(int argc, char **argv) {
    if (argc < 7) { fprintf(stderr, "uso: %s R L frente|tras DIR ja jb\n", argv[0]); return 1; }
    R = atoi(argv[1]); L = atoi(argv[2]); const char *modo = argv[3]; snprintf(DIR, 512, "%s", argv[4]);
    int ja = atoi(argv[5]), jb = atoi(argv[6]);
    if (R < 3 || R > 9) { fprintf(stderr, "R entre 3 e 9\n"); return 1; }
    NV = 3 * R;
    for (int rr = 0; rr < R; rr++) for (int r = 0; r < R; r++) if (abs(r - rr) == 1) { ea[ne] = rr; eb[ne] = 2 * R + r; ne++; }
    for (int r = 0; r < R; r++) for (int rr = 0; rr < R; rr++) if (abs(r - rr) == 2) { ea[ne] = R + rr; eb[ne] = 2 * R + r; ne++; }
    for (int e = 0; e < ne; e++) fin[e] = -1;
    for (int v = 0; v < R; v++) { int ult = -1; for (int e = 0; e < ne; e++) if (ea[e] == v) ult = e; if (ult >= 0) fin[ult] = v; }
    double t0 = agora();

    if (!strcmp(modo, "frente")) {
        u128 *B; int64_t nB;
        if (ja == 0) { int c[32]; for (int i = 0; i < 2 * R; i++) c[i] = 1; B = xmalloc(16); B[0] = enc(c, 2 * R, 0); nB = 1; grava_B(0, B, 1); }
        else B = le_B(ja, &nB);
        for (int j = ja; j < jb; j++) {
            Col C; u128 *Bn = NULL; int64_t nBn; expande(&C, B, nB, &Bn, &nBn, 0);
            grava_B(j + 1, Bn, nBn); free(B); B = Bn; nB = nBn;
            fprintf(stderr, "frente R=%d L=%d col %d: fronteira %lld t=%.1fs rss=%.0fMB\n", R, L, j + 1, (long long)nB, agora() - t0, rss_mb());
        }
        free(B); return 0;
    }
    // ---- tras ----
    int64_t nBn, nCn, kn; u128 *Bn = le_B(ja, &nBn), *cntn; int32_t *clsn;
    if (ja == L) {   // classes da fronteira final: so o estado final vivo (terminal 1)
        u128 kfim; { int c[32]; for (int i = 0; i < 2 * R; i++) c[i] = 1; kfim = enc(c, 2 * R, 1); }
        clsn = xcalloc(nBn + 1, 4); int64_t i = busca(Bn, nBn, kfim);
        kn = 1; cntn = xcalloc(2, 16); cntn[1] = 1; nCn = nBn;
        if (i >= 0) clsn[i] = 1; else { kn = 0; }
        int64_t vivos = i >= 0; printf("CAM %d %d %d %d %d %lld %lld %lld %lld\n", R, L, L, 0, 0, (long long)nBn, (long long)vivos, (long long)kn, (long long)0);
        grava_C(L, clsn, nBn, kn, cntn);
    } else clsn = le_C(ja, &nCn, &kn, &cntn);
    for (int j = ja - 1; j >= jb; j--) {
        int64_t nB; u128 *B = le_B(j, &nB);
        Col C; expande(&C, B, nB, &Bn, &nBn, 1); free(B);
        // camada ne (antes do deslocamento): classe = classe do estado deslocado
        int64_t n = C.n[ne]; int32_t *cl = xmalloc((size_t)(n + 1) * 4);
        for (int64_t x = 0; x < n; x++) cl[x] = C.ult[x] >= 0 ? clsn[C.ult[x]] : 0;
        free(C.ult); free(clsn); u128 *cnt = cntn; int64_t k = kn;
        int64_t alc[64], poda[64], red[64], zdd[64];
        for (int t = ne - 1; t >= 0; t--) {
            int64_t m = C.n[t]; int32_t *cl2 = xmalloc((size_t)(m + 1) * 4); const int32_t *ch = C.ch[t];
            PM p; pm_ini(&p, (size_t)(m / 4 + 16)); u128 *cnt2 = xmalloc((size_t)(m + 2) * 16); cnt2[0] = 0;
            int64_t vivos = 0, z = 0;
            for (int64_t x = 0; x < m; x++) {
                int32_t lo = ch[2 * x] >= 0 ? cl[ch[2 * x]] : 0, hi = ch[2 * x + 1] >= 0 ? cl[ch[2 * x + 1]] : 0;
                if (!lo && !hi) { cl2[x] = 0; continue; }
                vivos++; int novo; int32_t c = pm_add(&p, ((uint64_t)(uint32_t)lo << 32) | (uint32_t)hi, &novo);
                if (novo) { cnt2[c] = cnt[lo] + cnt[hi]; if (hi) z++; }
                cl2[x] = c;
            }
            free(p.k); free(p.v); free(cl); free(cnt); free(C.ch[t]);
            cl = cl2; k = (int64_t)p.n; cnt = realloc(cnt2, (size_t)(k + 1) * 16);
            alc[t] = m; poda[t] = vivos; red[t] = k; zdd[t] = z;
        }
        for (int t = 0; t < ne; t++) printf("CAM %d %d %d %d %d %lld %lld %lld %lld\n", R, L, j, t, real(j, t),
            (long long)alc[t], (long long)poda[t], (long long)red[t], (long long)zdd[t]);
        fflush(stdout);
        grava_C(j, cl, C.n[0], k, cnt);
        fprintf(stderr, "tras R=%d L=%d col %d: alc %lld poda %lld red %lld t=%.1fs rss=%.0fMB\n", R, L, j,
            (long long)alc[0], (long long)poda[0], (long long)red[0], agora() - t0, rss_mb());
        free(Bn); Bn = NULL; clsn = cl; cntn = cnt; kn = k; nCn = C.n[0];
        if (j > jb) { Bn = le_B(j, &nBn); }
        else free(clsn);
        if (j == 0) { printf("N "); imprime_u128(k >= 1 ? cnt[1] : 0); printf("\n"); }
    }
    (void)nCn;
    return 0;
}
