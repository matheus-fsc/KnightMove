/* cavalo.h -- grafo do cavalo R x C, ciclos de 4 e 6 (losangos e hexagonos), passeios e flips.
 *
 * Vertice v = linha*C + coluna. Um flip e T -> T xor Z, com Z um ciclo de 4 ou 6 do grafo do cavalo
 * (mesma definicao de KnightMove-cadeia/experiments/10_cadeia_flips/cadeia_numba.py: todos os ciclos
 * de comprimento 4 e 6). T xor Z e um ciclo hamiltoniano so se Z alterna entre arestas de T e de fora.
 */
#ifndef CAVALO_H
#define CAVALO_H
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <time.h>

static int R_, C_, V_, E_;
static int *eu_, *ew_;          /* pontas das arestas */
static int nviz[1024], viz[1024][8], vizE[1024][8];   /* vizinhos e id da aresta */
static const int DR[8] = {1, 2, 2, 1, -1, -2, -2, -1}, DC[8] = {2, 1, -1, -2, -2, -1, 1, 2};

static double agora(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec + 1e-9 * t.tv_nsec; }
static uint64_t rng_s[4];
static inline uint64_t rotl(uint64_t x, int k) { return (x << k) | (x >> (64 - k)); }
static uint64_t rnd(void) { uint64_t r = rotl(rng_s[1] * 5, 7) * 9, t = rng_s[1] << 17;
    rng_s[2] ^= rng_s[0]; rng_s[3] ^= rng_s[1]; rng_s[1] ^= rng_s[2]; rng_s[0] ^= rng_s[3]; rng_s[2] ^= t; rng_s[3] = rotl(rng_s[3], 45); return r; }
static void semeia(uint64_t s) { for (int i = 0; i < 4; i++) { s += 0x9E3779B97F4A7C15ULL; uint64_t z = s;
    z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ULL; z = (z ^ (z >> 27)) * 0x94D049BB133111EBULL; rng_s[i] = z ^ (z >> 31); } }
static double unif(void) { return (rnd() >> 11) * (1.0 / 9007199254740992.0); }

static int aresta(int u, int w) { for (int k = 0; k < nviz[u]; k++) if (viz[u][k] == w) return vizE[u][k]; return -1; }

static void monta_grafo(int R, int C) {
    R_ = R; C_ = C; V_ = R * C; E_ = 0;
    eu_ = malloc(sizeof(int) * 8 * V_); ew_ = malloc(sizeof(int) * 8 * V_);
    for (int v = 0; v < V_; v++) nviz[v] = 0;
    for (int v = 0; v < V_; v++) {
        int r = v / C, c = v % C;
        for (int k = 0; k < 8; k++) {
            int r2 = r + DR[k], c2 = c + DC[k];
            if (r2 < 0 || r2 >= R || c2 < 0 || c2 >= C) continue;
            int w = r2 * C + c2;
            if (w > v) { eu_[E_] = v; ew_[E_] = w; E_++; }
        }
    }
    for (int e = 0; e < E_; e++) {
        int u = eu_[e], w = ew_[e];
        viz[u][nviz[u]] = w; vizE[u][nviz[u]++] = e;
        viz[w][nviz[w]] = u; vizE[w][nviz[w]++] = e;
    }
}

/* ---- ciclos de 4 e 6 contidos num conjunto de vertices ---- */
typedef struct { int k; int ed[6]; int vs[6]; } Ciclo;   /* ed[0..2k-1] em ordem; alternancia: pares/impares */
static Ciclo *cic; static int ncic;

static void lista_ciclos(const unsigned char *dentro) {
    int cap = 1024; cic = malloc(sizeof(Ciclo) * cap); ncic = 0;
    int cam[6];
    for (int L = 4; L <= 6; L += 2)
        for (int s = 0; s < V_; s++) {
            if (!dentro[s]) continue;
            /* DFS iterativa simples (recursao por profundidade fixa) */
            int idx[6]; int d = 0; cam[0] = s; idx[0] = -1;
            while (d >= 0) {
                idx[d]++;
                if (idx[d] >= nviz[cam[d]]) { d--; continue; }
                if (d == L - 1) {
                    /* fecha? so na primeira passagem por este nivel */
                    idx[d] = nviz[cam[d]];
                    if (aresta(cam[d], s) >= 0 && cam[1] < cam[L - 1]) {
                        if (ncic == cap) { cap *= 2; cic = realloc(cic, sizeof(Ciclo) * cap); }
                        Ciclo *z = &cic[ncic++]; z->k = L / 2;
                        for (int i = 0; i < L; i++) { z->vs[i] = cam[i]; z->ed[i] = aresta(cam[i], cam[(i + 1) % L]); }
                    }
                    d--; continue;
                }
                int y = viz[cam[d]][idx[d]];
                if (y <= s || !dentro[y]) continue;
                int rep = 0; for (int i = 0; i <= d; i++) if (cam[i] == y) rep = 1;
                if (rep) continue;
                d++; cam[d] = y; idx[d] = -1;
            }
        }
}

/* ---- passeio como vizinhos nb[2v], nb[2v+1] e bitset de arestas ---- */
typedef struct { int nb[2048]; uint64_t bits[64]; } Passeio;
#define TEM(P, e) (((P)->bits[(e) >> 6] >> ((e) & 63)) & 1)
#define LIGA(P, e) ((P)->bits[(e) >> 6] ^= 1ULL << ((e) & 63))
static int nwords(void) { return (E_ + 63) / 64; }

static int de_sequencia(Passeio *P, const int *seq) {
    memset(P->bits, 0, sizeof(P->bits));
    for (int v = 0; v < V_; v++) P->nb[2 * v] = P->nb[2 * v + 1] = -1;
    for (int i = 0; i < V_; i++) {
        int u = seq[i], w = seq[(i + 1) % V_]; int e = aresta(u, w);
        if (e < 0) return 0;
        if (TEM(P, e)) return 0;
        LIGA(P, e);
        if (P->nb[2 * u] < 0) P->nb[2 * u] = w; else if (P->nb[2 * u + 1] < 0) P->nb[2 * u + 1] = w; else return 0;
        if (P->nb[2 * w] < 0) P->nb[2 * w] = u; else if (P->nb[2 * w + 1] < 0) P->nb[2 * w + 1] = u; else return 0;
    }
    return 1;
}
static int eh_hamiltoniano(const Passeio *P) {
    int prev = 0, cur = P->nb[0], n = 1;
    if (cur < 0) return 0;
    while (cur != 0) {
        int a = P->nb[2 * cur], b = P->nb[2 * cur + 1];
        if (a < 0 || b < 0) return 0;
        int nx = a != prev ? a : b; prev = cur; cur = nx;
        if (++n > V_) return 0;
    }
    return n == V_;
}
static inline void tira(Passeio *P, int e) { int u = eu_[e], w = ew_[e];
    if (P->nb[2 * u] == w) P->nb[2 * u] = -1; else P->nb[2 * u + 1] = -1;
    if (P->nb[2 * w] == u) P->nb[2 * w] = -1; else P->nb[2 * w + 1] = -1; LIGA(P, e); }
static inline void poe(Passeio *P, int e) { int u = eu_[e], w = ew_[e];
    if (P->nb[2 * u] < 0) P->nb[2 * u] = w; else P->nb[2 * u + 1] = w;
    if (P->nb[2 * w] < 0) P->nb[2 * w] = u; else P->nb[2 * w + 1] = u; LIGA(P, e); }

/* alternancia do ciclo z em P: 1 se arestas pares em P e impares fora; 2 se o contrario; 0 senao */
static int alterna(const Passeio *P, const Ciclo *z) {
    int L = 2 * z->k, a = TEM(P, z->ed[0]);
    for (int i = 1; i < L; i++) if (TEM(P, z->ed[i]) != ((i & 1) ? !a : a)) return 0;
    return a ? 1 : 2;
}
/* tenta o flip; se o resultado for passeio, aplica e devolve 1; senao deixa P intacto e devolve 0 */
static int tenta_flip(Passeio *P, const Ciclo *z) {
    int t = alterna(P, z); if (!t) return 0;
    int L = 2 * z->k, off = (t == 1) ? 0 : 1;
    for (int i = off; i < L; i += 2) tira(P, z->ed[i]);
    for (int i = 1 - off; i < L; i += 2) poe(P, z->ed[i]);
    if (eh_hamiltoniano(P)) return 1;
    for (int i = 1 - off; i < L; i += 2) tira(P, z->ed[i]);
    for (int i = off; i < L; i += 2) poe(P, z->ed[i]);
    return 0;
}
static void de_bits(Passeio *P, const uint64_t *b) {
    memcpy(P->bits, b, sizeof(uint64_t) * nwords());
    for (int v = 0; v < V_; v++) P->nb[2 * v] = P->nb[2 * v + 1] = -1;
    for (int e = 0; e < E_; e++) if ((b[e >> 6] >> (e & 63)) & 1) {
        int u = eu_[e], w = ew_[e];
        if (P->nb[2 * u] < 0) P->nb[2 * u] = w; else P->nb[2 * u + 1] = w;
        if (P->nb[2 * w] < 0) P->nb[2 * w] = u; else P->nb[2 * w + 1] = u;
    }
}
static int le_seq(FILE *F, int *seq) { for (int i = 0; i < V_; i++) if (fscanf(F, "%d", &seq[i]) != 1) return 0; return 1; }
/* ---- teste O(k) de flip por posicoes no passeio (k = 2 ou 3 arestas removidas) ----
 * pos[v] = posicao de v na ordem do passeio. Remover k arestas parte o ciclo em k segmentos; as k
 * arestas novas ligam pontas de segmento. O resultado e um ciclo unico sse o passeio pelos segmentos
 * (dentro do segmento de ponta a ponta, depois a aresta nova) volta ao inicio apos visitar os k. */
static int ordem_[1024], pos_[1024];
static void calcula_pos(const Passeio *P) {
    int prev = -1, cur = 0;
    for (int i = 0; i < V_; i++) { ordem_[i] = cur; pos_[cur] = i; int a = P->nb[2 * cur], b = P->nb[2 * cur + 1]; int nx = (a != prev) ? a : b; if (i == 0) nx = a; prev = cur; cur = nx; }
}
static int flip_valido_pos(const Passeio *P, const Ciclo *z) {
    int t = alterna(P, z); if (!t) return 0;
    int L = 2 * z->k, off = (t == 1) ? 0 : 1, k = z->k;
    int cut[3];
    for (int i = off, j = 0; i < L; i += 2, j++) { int u = eu_[z->ed[i]], w = ew_[z->ed[i]]; int pu = pos_[u], pw = pos_[w];
        int c = ((pu + 1) % V_ == pw) ? pu : pw; cut[j] = c; }
    for (int a = 1; a < k; a++) for (int b = a; b > 0 && cut[b] < cut[b - 1]; b--) { int x = cut[b]; cut[b] = cut[b - 1]; cut[b - 1] = x; }
    int slotv[6], link[6], usado[6];
    for (int j = 0; j < k; j++) { slotv[2 * j] = ordem_[(cut[j] + 1) % V_]; slotv[2 * j + 1] = ordem_[cut[(j + 1) % k]]; }
    for (int s = 0; s < 2 * k; s++) usado[s] = 0;
    for (int i = 1 - off; i < L; i += 2) { int x = eu_[z->ed[i]], y = ew_[z->ed[i]], sx = -1, sy = -1;
        for (int s = 0; s < 2 * k; s++) if (!usado[s] && slotv[s] == x) { sx = s; break; }
        if (sx < 0) return 0; usado[sx] = 1;
        for (int s = 0; s < 2 * k; s++) if (!usado[s] && slotv[s] == y) { sy = s; break; }
        if (sy < 0) return 0; usado[sy] = 1;
        link[sx] = sy; link[sy] = sx; }
    int s = 0, cnt = 0;
    do { s = link[s ^ 1]; cnt++; } while (s != 0 && cnt <= k);
    return cnt == k;
}
#endif
