// matriz_transf.c -- matriz de transferencia POR COLUNA dos tours fechados do cavalo em faixas R x L,
// sobre os estados de fronteira do dag.c (exp. 18; estados, transicoes e deslocamento copiados de la,
// que copia ../15_amostrador_exato/amostrador.c e o tmE.c).
//
// Como as colunas "virtuais" -2 e -1 entram como casas de grau 2, o passo de coluna e o MESMO para
// toda coluna. Logo N(R x L) = (T^L)[fim, ini], com ini = estado inicial do dag.c (fronteira B_0) e
// fim = todas as casas com grau 2 e ciclo fechado. A sequencia N(R x L) satisfaz, entao, uma
// recorrencia linear de grau <= numero de estados vivos (alcancaveis a partir de ini E que chegam a fim).
//
// Uso: matriz_transf R saida.txt
//   grava: "n ini fim nnz" e depois nnz linhas "i j w" (T[j][i] = w: de i para j em uma coluna, w caminhos)
//   so com os estados vivos, reindexados 0..n-1.
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>

typedef unsigned __int128 u128;
static const u128 VAZIO = ~(u128)0;
static int R, NV, ne, ea[64], eb[64], fin[64];

static void *xmalloc(size_t n) { void *p = malloc(n ? n : 1); if (!p) { fprintf(stderr, "sem memoria\n"); exit(1); } return p; }

// ---------------- estados (copia literal de dag.c) ----------------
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

// ---------------- tabela u128 -> (indice, peso) ----------------
typedef struct { u128 *k; int64_t *v; uint64_t *w; size_t cap, n; u128 *arr; size_t acap; } HM;
static size_t hsh(u128 k) { uint64_t a = (uint64_t)k, b = (uint64_t)(k >> 64);
    uint64_t h = a * 0x9E3779B97F4A7C15ULL ^ (b + 0x632BE59BD9B4E019ULL) * 0xC2B2AE3D27D4EB4FULL;
    h ^= h >> 29; h *= 0xBF58476D1CE4E5B9ULL; h ^= h >> 32; return (size_t)h; }
static void hm_ini(HM *h, size_t cap) { size_t c = 16; while (c < 2 * cap) c <<= 1; h->cap = c; h->n = 0;
    h->k = xmalloc(c * sizeof(u128)); h->v = xmalloc(c * 8); h->w = xmalloc(c * 8);
    for (size_t i = 0; i < c; i++) h->k[i] = VAZIO; h->acap = 16; h->arr = xmalloc(h->acap * sizeof(u128)); }
static void hm_livra(HM *h) { free(h->k); free(h->v); free(h->w); free(h->arr); }
static void hm_cresce(HM *h) { size_t c = h->cap * 2; u128 *k = xmalloc(c * sizeof(u128)); int64_t *v = xmalloc(c * 8); uint64_t *w = xmalloc(c * 8);
    for (size_t i = 0; i < c; i++) k[i] = VAZIO;
    for (size_t i = 0; i < h->cap; i++) if (h->k[i] != VAZIO) { size_t j = hsh(h->k[i]) & (c - 1);
        while (k[j] != VAZIO) j = (j + 1) & (c - 1); k[j] = h->k[i]; v[j] = h->v[i]; w[j] = h->w[i]; }
    free(h->k); free(h->v); free(h->w); h->k = k; h->v = v; h->w = w; h->cap = c; }
static size_t hm_slot(HM *h, u128 key, int *novo) {   // insere se nao existe (peso 0)
    if (h->n * 10 >= h->cap * 7) hm_cresce(h);
    size_t i = hsh(key) & (h->cap - 1);
    while (h->k[i] != VAZIO) { if (h->k[i] == key) { *novo = 0; return i; } i = (i + 1) & (h->cap - 1); }
    h->k[i] = key; h->v[i] = (int64_t)h->n; h->w[i] = 0; *novo = 1;
    if (h->n == h->acap) { h->acap *= 2; h->arr = realloc(h->arr, h->acap * sizeof(u128)); }
    h->arr[h->n++] = key; return i;
}

typedef struct { int64_t i, j; uint64_t w; } Ar;

int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "uso: %s R saida.txt\n", argv[0]); return 1; }
    R = atoi(argv[1]); NV = 3 * R;
    for (int rr = 0; rr < R; rr++) for (int r = 0; r < R; r++) if (abs(r - rr) == 1) { ea[ne] = rr; eb[ne] = 2 * R + r; ne++; }
    for (int r = 0; r < R; r++) for (int rr = 0; rr < R; rr++) if (abs(r - rr) == 2) { ea[ne] = R + rr; eb[ne] = 2 * R + r; ne++; }
    for (int e = 0; e < ne; e++) fin[e] = -1;
    for (int v = 0; v < R; v++) { int ult = -1; for (int e = 0; e < ne; e++) if (ea[e] == v) ult = e; if (ult >= 0) fin[ult] = v; }

    HM G; hm_ini(&G, 1 << 16); int nv;
    u128 kini, kfim; { int c[32]; for (int i = 0; i < 2 * R; i++) c[i] = 1; kini = enc(c, 2 * R, 0); kfim = enc(c, 2 * R, 1); }
    hm_slot(&G, kini, &nv);
    size_t na = 0, acap = 1 << 16; Ar *A = xmalloc(acap * sizeof(Ar));
    for (size_t s = 0; s < G.n; s++) {          // BFS: G.arr cresce enquanto percorremos
        u128 k0 = G.arr[s];
        HM cur; hm_ini(&cur, 4); int nv2; size_t sl = hm_slot(&cur, k0, &nv2); cur.w[sl] = 1;
        for (int t = 0; t < ne; t++) {
            HM nx; hm_ini(&nx, cur.n * 2 + 4);
            for (size_t x = 0; x < cur.cap; x++) if (cur.k[x] != VAZIO) {
                u128 ko, ki; int r = transicao(cur.k[x], t, &ko, &ki);
                if (r & 1) { size_t q = hm_slot(&nx, ko, &nv2); nx.w[q] += cur.w[x]; }
                if (r & 2) { size_t q = hm_slot(&nx, ki, &nv2); nx.w[q] += cur.w[x]; }
            }
            hm_livra(&cur); cur = nx;
        }
        HM out; hm_ini(&out, cur.n + 4);
        for (size_t x = 0; x < cur.cap; x++) if (cur.k[x] != VAZIO) { u128 nk;
            if (desloca(cur.k[x], &nk)) { size_t q = hm_slot(&out, nk, &nv2); out.w[q] += cur.w[x]; } }
        hm_livra(&cur);
        for (size_t x = 0; x < out.cap; x++) if (out.k[x] != VAZIO) {
            size_t q = hm_slot(&G, out.k[x], &nv2);
            if (na == acap) { acap *= 2; A = realloc(A, acap * sizeof(Ar)); }
            A[na].i = (int64_t)s; A[na].j = G.v[q]; A[na].w = out.w[x]; na++;
        }
        hm_livra(&out);
        if ((s & 0xffff) == 0) fprintf(stderr, "estado %zu de %zu, arestas %zu\n", s, G.n, na);
    }
    int64_t n = (int64_t)G.n, ini = 0, fim = -1;
    for (int64_t x = 0; x < n; x++) if (G.arr[x] == kfim) fim = x;
    fprintf(stderr, "alcancaveis %lld, arestas %zu, fim = %lld\n", (long long)n, na, (long long)fim);
    if (fim < 0) { fprintf(stderr, "fim inalcancavel\n"); return 1; }
    // co-alcancaveis: busca para tras a partir de fim
    int64_t *deg = calloc(n + 1, 8), *off = calloc(n + 2, 8), *adj = xmalloc((na + 1) * 8);
    for (size_t e = 0; e < na; e++) deg[A[e].j]++;
    for (int64_t x = 0; x < n; x++) off[x + 1] = off[x] + deg[x];
    memset(deg, 0, n * 8);
    for (size_t e = 0; e < na; e++) adj[off[A[e].j] + deg[A[e].j]++] = A[e].i;
    char *viv = calloc(n + 1, 1); int64_t *pil = xmalloc((n + 1) * 8), np = 0; viv[fim] = 1; pil[np++] = fim;
    while (np) { int64_t y = pil[--np]; for (int64_t q = off[y]; q < off[y + 1]; q++) if (!viv[adj[q]]) { viv[adj[q]] = 1; pil[np++] = adj[q]; } }
    int64_t *nov = xmalloc((n + 1) * 8), m = 0; size_t mm = 0;
    for (int64_t x = 0; x < n; x++) nov[x] = viv[x] ? m++ : -1;
    for (size_t e = 0; e < na; e++) if (viv[A[e].i] && viv[A[e].j]) mm++;
    FILE *F = fopen(argv[2], "w");
    fprintf(F, "%lld %lld %lld %zu\n", (long long)m, (long long)nov[ini], (long long)nov[fim], mm);
    for (size_t e = 0; e < na; e++) if (viv[A[e].i] && viv[A[e].j])
        fprintf(F, "%lld %lld %llu\n", (long long)nov[A[e].i], (long long)nov[A[e].j], (unsigned long long)A[e].w);
    fclose(F);
    fprintf(stderr, "vivos %lld, arestas vivas %zu\n", (long long)m, mm);
    return 0;
}
