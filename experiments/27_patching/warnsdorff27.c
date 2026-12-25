/* warnsdorff27.c -- passeios fechados do cavalo n x m por backtracking com ordem de
 * Warnsdorff (menor número de saídas livres primeiro), desempate e casa inicial
 * aleatórios, orçamento de nós por tentativa e reinício. Mesma lógica de
 * experiments/24_janela_ergodicidade/warnsdorff.c, reescrita com vetores dinâmicos
 * (o original tem limite de 1024 casas) e com janela de tempo, para o benchmark da
 * etapa 27. Referência barata, não é o estado da arte.
 *
 * Uso: warnsdorff27 n m segundos semente [orcamento_nos]
 * Saída: uma linha chave=valor (passeios distintos na janela, falhas do checador).
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>

static double agora(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec + 1e-9 * t.tv_nsec; }
static uint64_t rs = 88172645463325252ULL;
static inline uint64_t xs(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }

static int N, M, V, *nviz, *viz, *path, *vis, s0; static long nos, orc;
static const int DR[8] = {-2,-2,-1,-1,1,1,2,2}, DC[8] = {-1,1,-2,2,-2,2,-1,1};
static int vizinho(int a, int b) { int dr = abs(a / M - b / M), dc = abs(a % M - b % M); return (dr == 1 && dc == 2) || (dr == 2 && dc == 1); }
static int livres(int w) { int c = 0; for (int k = 0; k < nviz[w]; k++) if (!vis[viz[8 * w + k]]) c++; return c; }

static int go(int d) {
    if (++nos > orc) return -1;
    int u = path[d - 1];
    if (d == V) return vizinho(u, s0);
    int cand[8], ch[8], nc = 0;
    for (int k = 0; k < nviz[u]; k++) { int w = viz[8 * u + k]; if (vis[w]) continue; cand[nc] = w; ch[nc] = livres(w) * 16 + (int)(xs() & 15); nc++; }
    for (int a = 1; a < nc; a++) for (int b = a; b > 0 && ch[b] < ch[b - 1]; b--) { int t = ch[b]; ch[b] = ch[b - 1]; ch[b - 1] = t; t = cand[b]; cand[b] = cand[b - 1]; cand[b - 1] = t; }
    for (int i = 0; i < nc; i++) {
        int w = cand[i]; vis[w] = 1; path[d] = w;
        int morto = 0;
        if (d + 1 < V && livres(s0) == 0) morto = 1;
        for (int k = 0; k < nviz[w] && !morto; k++) { int z = viz[8 * w + k];
            if (vis[z]) continue;
            int f = livres(z) + 1;
            if (vizinho(z, s0) && z != w) f++;
            if (f < 2 && d + 2 < V) morto = 1; }
        if (!morto) { int r = go(d + 1); if (r) return r; }
        vis[w] = 0;
    }
    return 0;
}

static int checa(const int *seq) {
    char *v = calloc(V, 1); int ok = 1;
    for (int i = 0; i < V && ok; i++) { int a = seq[i]; if (a < 0 || a >= V || v[a]) ok = 0; else { v[a] = 1; if (!vizinho(a, seq[(i + 1) % V])) ok = 0; } }
    free(v); return ok;
}

typedef struct { uint64_t a, b; } Ch;
static Ch *tab; static long tcap, tn;
static int registra(uint64_t a, uint64_t b) {
    if (2 * (tn + 1) > tcap) { long nc = tcap ? tcap * 2 : 1 << 16; Ch *nt = calloc(nc, sizeof(Ch));
        for (long i = 0; i < tcap; i++) if (tab[i].a | tab[i].b) { long j = tab[i].a & (nc - 1); while (nt[j].a | nt[j].b) j = (j + 1) & (nc - 1); nt[j] = tab[i]; }
        free(tab); tab = nt; tcap = nc; }
    long j = a & (tcap - 1);
    while (tab[j].a | tab[j].b) { if (tab[j].a == a && tab[j].b == b) return 0; j = (j + 1) & (tcap - 1); }
    tab[j].a = a; tab[j].b = b; tn++; return 1;
}

int main(int argc, char **argv) {
    if (argc < 5) { fprintf(stderr, "uso: warnsdorff27 n m segundos semente [orc]\n"); return 1; }
    N = atoi(argv[1]); M = atoi(argv[2]); double seg = atof(argv[3]); long sem = atol(argv[4]);
    V = N * M; orc = argc > 5 ? atol(argv[5]) : 200000;
    nviz = calloc(V, sizeof(int)); viz = malloc(sizeof(int) * 8 * V); path = malloc(sizeof(int) * V); vis = malloc(sizeof(int) * V);
    for (int u = 0; u < V; u++) for (int k = 0; k < 8; k++) { int r = u / M + DR[k], c = u % M + DC[k]; if (r >= 0 && r < N && c >= 0 && c < M) viz[8 * u + nviz[u]++] = r * M + c; }
    /* chaves Zobrist por par (u,w), com u<w, indexadas por u*8+direção */
    uint64_t *k1 = malloc(8 * 8 * (size_t)V), *k2 = malloc(8 * 8 * (size_t)V);
    rs = 0x1234567ULL; for (long i = 0; i < 8L * V; i++) { k1[i] = xs(); k2[i] = xs(); }
    long tent = 0, distintos = 0, falhas = 0, achados = 0; double t_primeiro = -1;
    double ini = agora(), fim = ini + seg;
    while (agora() < fim) {
        rs = (uint64_t)(sem * 1000003L + tent) * 0x9E3779B97F4A7C15ULL + 17; for (int i = 0; i < 8; i++) xs();
        tent++;
        memset(vis, 0, sizeof(int) * V); s0 = (int)(xs() % V); path[0] = s0; vis[s0] = 1; nos = 0;
        if (go(1) != 1) continue;
        achados++;
        if (!checa(path)) { falhas++; continue; }
        uint64_t h1 = 0, h2 = 0;
        for (int i = 0; i < V; i++) { int a = path[i], b = path[(i + 1) % V]; if (a > b) { int t = a; a = b; b = t; }
            int k = 0; for (; k < 8; k++) if (a / M + DR[k] == b / M && a % M + DC[k] == b % M) break;
            h1 += k1[8L * a + k]; h2 += k2[8L * a + k]; }
        if (registra(h1, h2)) { distintos++; if (t_primeiro < 0) t_primeiro = agora() - ini; }
    }
    double dt = agora() - ini;
    printf("metodo=warnsdorff n=%d m=%d seg=%.3f distintos=%ld taxa=%.3f passeios=%ld falhas_checador=%ld tentativas=%ld sucesso=%.4f t_primeiro=%.6f\n",
           N, M, dt, distintos, distintos / dt, achados, falhas, tent, tent ? (double)achados / tent : 0, t_primeiro);
    return 0;
}
