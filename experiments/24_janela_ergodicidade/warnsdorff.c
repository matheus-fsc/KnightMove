/* warnsdorff.c -- passeios fechados do cavalo R x C por backtracking com ordem de Warnsdorff
 * (menor numero de saidas livres primeiro), desempate aleatorio e casa inicial aleatoria.
 * Cada passeio vem de uma semente propria (semente0 + i), com orcamento de nos e reinicio.
 * Nao usa flips. Podas: casa livre com < 2 vizinhos livres-ou-ponta morre; a casa inicial precisa
 * manter um vizinho livre ate o fim.
 *
 * Uso: warnsdorff R C quantos semente0 saida.txt [orcamento_nos]
 * Saida: uma linha por passeio (sequencia dos R*C vertices). Passeios repetidos sao descartados.
 */
#include "cavalo.h"

static int path[1024], vis[1024], N, s0; static long nos, orc;
static int livres(int w) { int c = 0; for (int k = 0; k < nviz[w]; k++) if (!vis[viz[w][k]]) c++; return c; }

static int go(int d) {
    if (++nos > orc) return -1;
    int u = path[d - 1];
    if (d == N) return aresta(u, s0) >= 0;
    int cand[8], ch[8], nc = 0;
    for (int k = 0; k < nviz[u]; k++) { int w = viz[u][k]; if (vis[w]) continue; cand[nc] = w; ch[nc] = livres(w) * 16 + (int)(rnd() & 15); nc++; }
    for (int a = 1; a < nc; a++) for (int b = a; b > 0 && ch[b] < ch[b - 1]; b--) { int t = ch[b]; ch[b] = ch[b - 1]; ch[b - 1] = t; t = cand[b]; cand[b] = cand[b - 1]; cand[b - 1] = t; }
    for (int i = 0; i < nc; i++) {
        int w = cand[i]; vis[w] = 1; path[d] = w;
        int morto = 0;
        if (d + 1 < N && livres(s0) == 0) morto = 1;
        for (int k = 0; k < nviz[w] && !morto; k++) { int z = viz[w][k];
            if (vis[z]) continue;
            int f = livres(z) + 1;            /* +1: w e ponta e pode entrar em z */
            if (aresta(z, s0) >= 0 && z != w) f++;
            if (f < 2 && d + 2 < N) morto = 1; }
        if (!morto) { int r = go(d + 1); if (r) return r; }
        vis[w] = 0;
    }
    return 0;
}

int main(int argc, char **argv) {
    if (argc < 6) { fprintf(stderr, "uso: warnsdorff R C quantos semente0 saida [orc]\n"); return 1; }
    int R = atoi(argv[1]), C = atoi(argv[2]), Q = atoi(argv[3]); long sem = atol(argv[4]);
    orc = argc > 6 ? atol(argv[6]) : 200000;
    monta_grafo(R, C); N = V_;
    FILE *F = fopen(argv[5], "w"); int ok = 0; long tent = 0; double t0 = agora();
    uint64_t *hs = calloc(1 << 20, 8);
    for (long i = 0; ok < Q; i++) {
        semeia((uint64_t)(sem + i) * 1000003ULL + 17);
        tent++;
        memset(vis, 0, sizeof(vis)); s0 = (int)(rnd() % V_); path[0] = s0; vis[s0] = 1; nos = 0;
        if (go(1) != 1) continue;
        Passeio P; if (!de_sequencia(&P, path) || !eh_hamiltoniano(&P)) { fprintf(stderr, "erro interno\n"); return 1; }
        uint64_t h = 1469598103934665603ULL; for (int w = 0; w < nwords(); w++) h = (h ^ P.bits[w]) * 1099511628211ULL;
        h |= 1; size_t j = h & ((1 << 20) - 1); int dup = 0; while (hs[j]) { if (hs[j] == h) { dup = 1; break; } j = (j + 1) & ((1 << 20) - 1); }
        if (dup) continue; hs[j] = h;
        for (int k = 0; k < N; k++) fprintf(F, "%d%c", path[k], k + 1 < N ? ' ' : '\n');
        ok++;
    }
    fclose(F);
    fprintf(stderr, "%dx%d: %d passeios em %ld tentativas, %.1fs\n", R, C, ok, tent, agora() - t0);
    return 0;
}
