/* colar.c -- B2: os pares de estados desconexos na janela W se ligam com flips numa janela maior
 * W_t = W com colar de largura t (cortado no tabuleiro)?
 *
 * Para cada linha do arquivo de pares do janela.c: T1 = T com as arestas internas a W trocadas por S1,
 * T2 = idem com S2. Busca bidirecional "melhor primeiro" (prioridade = distancia de Hamming ao ponto de
 * partida do outro lado), so com flips de ciclos de 4 e 6 contidos em W_t, ate um limite de estados por
 * lado. Encontrar = PROVA de que T1 e T2 se ligam dentro de W_t. Esgotar o limite = INCONCLUSIVO.
 * Se a busca esvaziar a fila sem atingir o limite, a componente de um dos lados dentro de W_t foi
 * enumerada inteira sem achar o outro: DESCONEXO em W_t (exato).
 *
 * Uso: colar R C r0 c0 k l tours pares t limite_por_lado [saida_dificeis]
 * Saida: uma linha por par: caso comp t resultado estados_A estados_B flips_no_caminho tempo
 */
#include "cavalo.h"

typedef struct { uint64_t *b; int *g; int *pai; long n, cap; long *hk; long hcap; } Lado;
static int W;
static uint64_t hb(const uint64_t *b) { uint64_t h = 1469598103934665603ULL; for (int i = 0; i < W; i++) { h ^= b[i]; h *= 0x100000001B3ULL; h ^= h >> 29; } return h; }
static long busca(Lado *L, const uint64_t *b) { size_t i = hb(b) & (L->hcap - 1);
    while (L->hk[i] >= 0) { if (!memcmp(L->b + L->hk[i] * W, b, 8 * W)) return L->hk[i]; i = (i + 1) & (L->hcap - 1); } return -1; }
static long insere(Lado *L, const uint64_t *b, int g, int pai) {
    if (L->n == L->cap) { L->cap *= 2; L->b = realloc(L->b, 8 * W * L->cap); L->g = realloc(L->g, 4 * L->cap); L->pai = realloc(L->pai, 4 * L->cap); }
    if (2 * (L->n + 1) > L->hcap) { long nc = L->hcap * 2; free(L->hk); L->hk = malloc(8 * nc); for (long i = 0; i < nc; i++) L->hk[i] = -1; L->hcap = nc;
        for (long s = 0; s < L->n; s++) { size_t i = hb(L->b + s * W) & (nc - 1); while (L->hk[i] >= 0) i = (i + 1) & (nc - 1); L->hk[i] = s; } }
    memcpy(L->b + L->n * W, b, 8 * W); L->g[L->n] = g; L->pai[L->n] = pai;
    size_t i = hb(b) & (L->hcap - 1); while (L->hk[i] >= 0) i = (i + 1) & (L->hcap - 1); L->hk[i] = L->n; return L->n++; }
static void lado_ini(Lado *L) { L->cap = 1024; L->n = 0; L->b = malloc(8 * W * L->cap); L->g = malloc(4 * L->cap); L->pai = malloc(4 * L->cap);
    L->hcap = 4096; L->hk = malloc(8 * L->hcap); for (long i = 0; i < L->hcap; i++) L->hk[i] = -1; }
static void lado_fim(Lado *L) { free(L->b); free(L->g); free(L->pai); free(L->hk); }

/* fila por baldes de prioridade */
typedef struct { long *v; long n, cap; } Vet;
static void vpush(Vet *x, long a) { if (x->n == x->cap) { x->cap = x->cap ? 2 * x->cap : 64; x->v = realloc(x->v, 8 * x->cap); } x->v[x->n++] = a; }
static int ham(const uint64_t *a, const uint64_t *b) { int h = 0; for (int i = 0; i < W; i++) h += __builtin_popcountll(a[i] ^ b[i]); return h; }

int main(int argc, char **argv) {
    if (argc < 11) { fprintf(stderr, "uso: colar R C r0 c0 k l tours pares t limite [dificeis]\n"); return 1; }
    int R = atoi(argv[1]), C = atoi(argv[2]), r0 = atoi(argv[3]), c0 = atoi(argv[4]), k = atoi(argv[5]), l = atoi(argv[6]);
    int t = atoi(argv[9]); long lim = atol(argv[10]);
    FILE *DF = argc > 11 ? fopen(argv[11], "a") : NULL;
    monta_grafo(R, C); W = nwords();
    unsigned char dentroW[1024] = {0}, dentroT[1024] = {0};
    for (int r = 0; r < R; r++) for (int c = 0; c < C; c++) {
        if (r >= r0 && r < r0 + k && c >= c0 && c < c0 + l) dentroW[r * C + c] = 1;
        if (r >= r0 - t && r < r0 + k + t && c >= c0 - t && c < c0 + l + t) dentroT[r * C + c] = 1; }
    lista_ciclos(dentroT);
    fprintf(stderr, "W_t (t=%d): %d ciclos\n", t, ncic);
    /* le todos os passeios */
    FILE *F = fopen(argv[7], "r"); int nt = 0, cap = 64; int **tours = malloc(sizeof(int *) * cap);
    while (1) { int *s = malloc(sizeof(int) * V_); if (!le_seq(F, s)) { free(s); break; } if (nt == cap) { cap *= 2; tours = realloc(tours, sizeof(int *) * cap); } tours[nt++] = s; }
    FILE *PF = fopen(argv[8], "r"); char linha[1 << 16];
    Passeio *P = malloc(sizeof(Passeio));
    uint64_t *bA = malloc(8 * W), *bB = malloc(8 * W), *nv = malloc(8 * W);
    while (fgets(linha, sizeof linha, PF)) {
        char *p = linha; long caso = strtol(p, &p, 10), comp = strtol(p, &p, 10), tam = strtol(p, &p, 10), hm = strtol(p, &p, 10);
        (void)tam; (void)hm;
        int n1 = strtol(p, &p, 10); int s1[128]; for (int i = 0; i < n1; i++) s1[i] = strtol(p, &p, 10);
        int n2 = strtol(p, &p, 10); int s2[128]; for (int i = 0; i < n2; i++) s2[i] = strtol(p, &p, 10);
        Passeio T; de_sequencia(&T, tours[caso]);
        memcpy(bA, T.bits, 8 * W); memcpy(bB, T.bits, 8 * W);
        for (int e = 0; e < E_; e++) if (dentroW[eu_[e]] && dentroW[ew_[e]]) { bA[e >> 6] &= ~(1ULL << (e & 63)); bB[e >> 6] &= ~(1ULL << (e & 63)); }
        for (int i = 0; i < n1; i++) bA[s1[i] >> 6] |= 1ULL << (s1[i] & 63);
        for (int i = 0; i < n2; i++) bB[s2[i] >> 6] |= 1ULL << (s2[i] & 63);
        de_bits(P, bA); if (!eh_hamiltoniano(P)) { fprintf(stderr, "T1 invalido\n"); return 1; }
        de_bits(P, bB); if (!eh_hamiltoniano(P)) { fprintf(stderr, "T2 invalido\n"); return 1; }
        double t0 = agora();
        Lado L[2]; lado_ini(&L[0]); lado_ini(&L[1]);
        insere(&L[0], bA, 0, -1); insere(&L[1], bB, 0, -1);
        const uint64_t *alvo[2] = {bB, bA};
        Vet bal[2][1024]; memset(bal, 0, sizeof(bal)); int pmin[2];
        for (int s = 0; s < 2; s++) { int h = ham(L[s].b, alvo[s]); vpush(&bal[s][h], 0); pmin[s] = h; }
        const char *res = NULL; int flips = -1; int vazio[2] = {0, 0};
        long exp[2] = {0, 0};
        while (!res) {
            int s = (L[0].n <= L[1].n) ? 0 : 1;
            if (vazio[s]) s = 1 - s;
            /* pega o melhor da fila de s */
            while (pmin[s] < 1024 && bal[s][pmin[s]].n == 0) pmin[s]++;
            if (pmin[s] >= 1024) { vazio[s] = 1; res = "DESCONEXO"; break; }
            long id = bal[s][pmin[s]].v[--bal[s][pmin[s]].n]; exp[s]++;
            de_bits(P, L[s].b + id * W);
            for (int z = 0; z < ncic && !res; z++) {
                if (!tenta_flip(P, &cic[z])) continue;
                memcpy(nv, P->bits, 8 * W);
                tenta_flip(P, &cic[z]);   /* desfaz (o flip e involutivo e o original e passeio) */
                if (busca(&L[s], nv) >= 0) continue;
                long o = busca(&L[1 - s], nv);
                if (o >= 0) { res = "LIGADO"; flips = L[s].g[id] + 1 + L[1 - s].g[o]; break; }
                long nid = insere(&L[s], nv, L[s].g[id] + 1, (int)id);
                int h = ham(nv, alvo[s]); vpush(&bal[s][h], nid); if (h < pmin[s]) pmin[s] = h;
            }
            if (!res && L[0].n + L[1].n > 2 * lim) res = "INCONCLUSIVO";
        }
        printf("%ld %ld %d %s %ld %ld %d %.2f\n", caso, comp, t, res, L[0].n, L[1].n, flips, agora() - t0); fflush(stdout);
        if (DF && strcmp(res, "LIGADO")) { fprintf(DF, "%ld %ld %d %s", caso, comp, t, res);
            fprintf(DF, " | %d", n1); for (int i = 0; i < n1; i++) fprintf(DF, " %d", s1[i]);
            fprintf(DF, " | %d", n2); for (int i = 0; i < n2; i++) fprintf(DF, " %d", s2[i]); fprintf(DF, "\n"); fflush(DF); }
        for (int s = 0; s < 2; s++) for (int h = 0; h < 1024; h++) free(bal[s][h].v);
        lado_fim(&L[0]); lado_fim(&L[1]);
    }
    return 0;
}
