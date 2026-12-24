// reencaixe_busca.c -- cadeia de "reencaixe" (Gibbs por bloco / heat bath) sobre tours fechados do
// cavalo num tabuleiro R x L (faixa 6 x L ou quadrado n x n), com janela retangular k x c.
//
// Movimento: sorteia a janela W = linhas [r0, r0+k) x colunas [a, a+c), com r0 e a uniformes
// (independentes do estado). Toda aresta com pelo menos uma ponta em W e' livre; as outras ficam
// congeladas. Os caminhos congelados (o tour menos as arestas livres) tem as pontas nas casas de
// grau < 2. ENUMERA, por busca com retrocesso, todos os conjuntos de arestas livres que completam
// os caminhos congelados num ciclo hamiltoniano so, e escolhe um uniformemente por amostragem de
// reservatorio (o k-esimo encontrado substitui o escolhido com probabilidade 1/k). E' exatamente
// o passo de Gibbs por bloco: a uniforme sobre os tours e' estacionaria e a cadeia e' reversivel.
//
// Por que busca e nao matriz de transferencia: ver README.md (a versao por matriz de
// transferencia local, reencaixe.c, expande ~10^6 estados por movimento ja com c = 2, porque a
// passada para frente nao enxerga o contorno da direita; os preenchimentos validos sao poucos).
//
// Busca (o "multi-path method" de Rubin 1974 / Kocay 1992, como em core/knight_tours.py):
//   escolhe a casa v de grau < 2 com menos folga (arestas disponiveis - falta); se folga < 0,
//   volta; ramifica na primeira aresta disponivel de v: inclui (se nao fecha ciclo antes da hora,
//   via vetor de "pontas" mate[]) / exclui.
//
// uso:
//   reencaixe_busca R L k c movimentos a_cada semente arq_inicial arq_saida
//     arq_inicial: texto com os R*L vertices do tour em ordem (v = linha*L + coluna)
//     arq_saida: binario; a cada a_cada movimentos grava o tour (W palavras uint64, bit = id da aresta)
//   movimentos = 0: escreve em arq_saida a tabela "id r1 c1 r2 c2" das arestas
// VERIFICA=1: confere o ciclo hamiltoniano depois de cada movimento.
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
#include <time.h>

static int R, L, N, E;
static int *eu, *ew;            // pontas da aresta
static int inc[4096][8], ninc[4096];
static double agora(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec + 1e-9 * t.tv_nsec; }

static uint64_t rs[4];
static uint64_t rotl(uint64_t x, int k) { return (x << k) | (x >> (64 - k)); }
static uint64_t rnd(void) { uint64_t r = rotl(rs[1] * 5, 7) * 9, t = rs[1] << 17;
    rs[2] ^= rs[0]; rs[3] ^= rs[1]; rs[1] ^= rs[2]; rs[0] ^= rs[3]; rs[2] ^= t; rs[3] = rotl(rs[3], 45); return r; }
static void semear(uint64_t s) { for (int i = 0; i < 4; i++) { s += 0x9E3779B97F4A7C15ULL; uint64_t z = s;
    z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ULL; z = (z ^ (z >> 27)) * 0x94D049BB133111EBULL; rs[i] = z ^ (z >> 31); } }
static uint64_t unif_int(uint64_t m) { uint64_t lim = UINT64_MAX - (UINT64_MAX % m + 1) % m; uint64_t r; do r = rnd(); while (r > lim); return r % m; }

// ---------------- tour ----------------
static uint8_t *te;             // te[e] = aresta no tour
static int *nb;                 // nb[2v]
static int outro(int e, int v) { return eu[e] == v ? ew[e] : eu[e]; }
static void refaz_nb(void) { for (int v = 0; v < N; v++) nb[2 * v] = nb[2 * v + 1] = -1;
    for (int e = 0; e < E; e++) if (te[e]) { int u = eu[e], w = ew[e];
        if (nb[2 * u] < 0) nb[2 * u] = w; else nb[2 * u + 1] = w; if (nb[2 * w] < 0) nb[2 * w] = u; else nb[2 * w + 1] = u; } }
static int confere(void) {
    int g = 0; for (int e = 0; e < E; e++) g += te[e]; if (g != N) return 0;
    for (int v = 0; v < N; v++) if (nb[2 * v] < 0 || nb[2 * v + 1] < 0) return 0;
    int prev = -1, cur = 0, cnt = 0;
    do { int nx = nb[2 * cur] != prev ? nb[2 * cur] : nb[2 * cur + 1]; prev = cur; cur = nx; cnt++; } while (cur != 0 && cnt <= N);
    return cnt == N;
}

// ---------------- busca ----------------
static uint8_t *emW, *livre, *st;     // st[e]: 0 indecisa, 1 dentro, 2 fora (so arestas livres)
static int *grau, *mate;
static int regiao[4096], nreg;        // casas com grau < 2 no inicio
static int nlivres, livres[8192];
static int arestas_tot;               // arestas no tour parcial (congeladas + incluidas)
static uint64_t nsol; static int esc[8192], nesc; static int64_t nos;
static int pilha_inc[8192], npi;

static void busca(void) {
    nos++;
    int melhor = -1, mfolga = 99, me = -1;
    for (int i = 0; i < nreg; i++) { int v = regiao[i]; if (grau[v] >= 2) continue;
        int disp = 0, pe = -1;
        for (int q = 0; q < ninc[v]; q++) { int e = inc[v][q]; if (!livre[e] || st[e]) continue; if (grau[outro(e, v)] >= 2) continue;
            disp++; if (pe < 0) pe = e; }
        int folga = disp - (2 - grau[v]);
        if (folga < 0) return;
        if (folga < mfolga) { mfolga = folga; melhor = v; me = pe; if (folga == 0) break; } }
    if (melhor < 0) return;   // nao deveria acontecer (o fechamento e' tratado na inclusao)
    int v = melhor, e = me, w = outro(e, v);
    // ramo 1: inclui e
    if (mate[v] == w) {   // fecha um ciclo: so vale se for o hamiltoniano
        if (arestas_tot + 1 == N) {
            nsol++; pilha_inc[npi] = e;
            if (unif_int(nsol) == 0) { nesc = npi + 1; memcpy(esc, pilha_inc, sizeof(int) * nesc); }
        }
    } else {
        int x = mate[v], y = mate[w], mx = mate[x], my = mate[y];
        grau[v]++; grau[w]++; mate[x] = y; mate[y] = x; st[e] = 1; arestas_tot++; pilha_inc[npi++] = e;
        busca();
        npi--; arestas_tot--; st[e] = 0; mate[y] = my; mate[x] = mx; grau[w]--; grau[v]--;
    }
    // ramo 2: exclui e
    st[e] = 2; busca(); st[e] = 0;
}

static int64_t mov = 0, nos_tot = 0, trocas_tot = 0; static double logsol = 0; static uint64_t maxsol = 0;
static void movimento(int k, int c) {
    int r0 = (int)unif_int((uint64_t)(R - k + 1)), a = (int)unif_int((uint64_t)(L - c + 1));
    nlivres = 0; nreg = 0;
    for (int r = r0; r < r0 + k; r++) for (int col = a; col < a + c; col++) emW[r * L + col] = 1;
    for (int r = r0 - 2; r < r0 + k + 2; r++) for (int col = a - 2; col < a + c + 2; col++) {
        if (r < 0 || r >= R || col < 0 || col >= L) continue; int v = r * L + col;
        for (int q = 0; q < ninc[v]; q++) { int e = inc[v][q]; if (livre[e]) continue;
            if (emW[eu[e]] || emW[ew[e]]) { livre[e] = 1; livres[nlivres++] = e; } } }
    // graus pelas arestas congeladas
    arestas_tot = N;
    for (int i = 0; i < nlivres; i++) { int e = livres[i]; st[e] = 0; if (te[e]) arestas_tot--; }
    for (int i = 0; i < nlivres; i++) { int e = livres[i];
        for (int s = 0; s < 2; s++) { int v = s ? ew[e] : eu[e]; if (grau[v] == -1) {
            int g = 0; for (int q = 0; q < 2; q++) { int w = nb[2 * v + q]; int ee = -1;
                for (int p = 0; p < ninc[v]; p++) if (outro(inc[v][p], v) == w) { ee = inc[v][p]; break; }
                if (!livre[ee]) g++; }
            grau[v] = g; if (g < 2) regiao[nreg++] = v; } } }
    // pontas: anda pelos caminhos congelados
    for (int i = 0; i < nreg; i++) { int v = regiao[i]; if (grau[v] == 0) { mate[v] = v; continue; } mate[v] = -1; }
    for (int i = 0; i < nreg; i++) { int v = regiao[i]; if (grau[v] != 1 || mate[v] >= 0) continue;
        int prev = v, cur = -1;
        for (int q = 0; q < 2; q++) { int w = nb[2 * v + q]; int ee = -1;
            for (int p = 0; p < ninc[v]; p++) if (outro(inc[v][p], v) == w) { ee = inc[v][p]; break; }
            if (!livre[ee]) cur = w; }
        for (;;) { if (grau[cur] >= 0 && grau[cur] < 2) break;   // chegou a outra ponta
            int nx = nb[2 * cur] != prev ? nb[2 * cur] : nb[2 * cur + 1]; prev = cur; cur = nx; }
        mate[v] = cur; mate[cur] = v; }
    // busca
    nsol = 0; nesc = 0; npi = 0; nos = 0;
    busca();
    if (nsol == 0) { fprintf(stderr, "ERRO: nenhum preenchimento (r0=%d a=%d)\n", r0, a); exit(2); }
    int trocas = 0;   // arestas do tour antigo que sairam
    for (int i = 0; i < nlivres; i++) { int e = livres[i]; st[e] = te[e]; te[e] = 0; }
    for (int i = 0; i < nesc; i++) te[esc[i]] = 1;
    for (int i = 0; i < nlivres; i++) { int e = livres[i]; if (st[e] && !te[e]) trocas++; st[e] = 0; }
    trocas_tot += trocas; nos_tot += nos; logsol += log((double)nsol); if (nsol > maxsol) maxsol = nsol; mov++;
    // atualiza nb das casas tocadas e limpa marcas
    for (int i = 0; i < nlivres; i++) { int e = livres[i]; for (int s = 0; s < 2; s++) { int v = s ? ew[e] : eu[e]; nb[2 * v] = nb[2 * v + 1] = -2; } }
    for (int i = 0; i < nlivres; i++) { int e = livres[i]; for (int s = 0; s < 2; s++) { int v = s ? ew[e] : eu[e];
        if (nb[2 * v] != -2) continue; nb[2 * v] = nb[2 * v + 1] = -1;
        for (int q = 0; q < ninc[v]; q++) { int ee = inc[v][q]; if (te[ee]) { int w = outro(ee, v); if (nb[2 * v] < 0) nb[2 * v] = w; else nb[2 * v + 1] = w; } } } }
    for (int i = 0; i < nlivres; i++) { int e = livres[i]; livre[e] = 0; grau[eu[e]] = -1; grau[ew[e]] = -1; }
    for (int r = r0; r < r0 + k; r++) for (int col = a; col < a + c; col++) emW[r * L + col] = 0;
}

int main(int argc, char **argv) {
    if (argc < 10) { fprintf(stderr, "uso: %s R L k c movimentos a_cada semente arq_inicial arq_saida\n", argv[0]); return 1; }
    R = atoi(argv[1]); L = atoi(argv[2]); int k = atoi(argv[3]), c = atoi(argv[4]);
    int64_t M = atoll(argv[5]), A = atoll(argv[6]); semear(strtoull(argv[7], 0, 10));
    N = R * L; if (N > 4096) { fprintf(stderr, "tabuleiro grande demais\n"); return 1; }
    eu = malloc(sizeof(int) * 8 * N); ew = malloc(sizeof(int) * 8 * N); E = 0;
    static const int dr[8] = {1, 1, 2, 2, -1, -1, -2, -2}, dc[8] = {2, -2, 1, -1, 2, -2, 1, -1};
    for (int v = 0; v < N; v++) for (int d = 0; d < 8; d++) { int r = v / L + dr[d], cc = v % L + dc[d];
        if (r < 0 || r >= R || cc < 0 || cc >= L) continue; int w = r * L + cc; if (w <= v) continue;
        eu[E] = v; ew[E] = w; inc[v][ninc[v]++] = E; inc[w][ninc[w]++] = E; E++; }
    int W = (E + 63) / 64;
    if (M == 0) { FILE *F = fopen(argv[9], "w");
        for (int e = 0; e < E; e++) fprintf(F, "%d %d %d %d %d\n", e, eu[e] / L, eu[e] % L, ew[e] / L, ew[e] % L);
        fclose(F); return 0; }
    te = calloc(E, 1); nb = malloc(sizeof(int) * 2 * N); emW = calloc(N, 1); livre = calloc(E, 1); st = calloc(E, 1);
    grau = malloc(sizeof(int) * N); mate = malloc(sizeof(int) * N); for (int v = 0; v < N; v++) grau[v] = -1;
    { FILE *F = fopen(argv[8], "r"); if (!F) { fprintf(stderr, "sem arquivo inicial\n"); return 1; }
      int *t = malloc(sizeof(int) * N); for (int i = 0; i < N; i++) if (fscanf(F, "%d", &t[i]) != 1) { fprintf(stderr, "tour curto\n"); return 1; }
      fclose(F);
      for (int i = 0; i < N; i++) { int u = t[i], w = t[(i + 1) % N], ok = 0;
          for (int q = 0; q < ninc[u]; q++) if (outro(inc[u][q], u) == w) { te[inc[u][q]] = 1; ok = 1; }
          if (!ok) { fprintf(stderr, "passo invalido no tour inicial\n"); return 1; } } free(t); }
    refaz_nb(); if (!confere()) { fprintf(stderr, "tour inicial invalido\n"); return 1; }
    if (k > R || c > L || k < 1 || c < 1) { fprintf(stderr, "janela invalida\n"); return 1; }
    int verif = getenv("VERIFICA") != NULL;
    FILE *F = fopen(argv[9], "wb"); uint64_t *w = malloc(8 * W);
    double t0 = agora();
    for (int64_t m = 1; m <= M; m++) {
        movimento(k, c);
        if (verif && !confere()) { fprintf(stderr, "movimento %lld deu tour invalido\n", (long long)m); return 3; }
        if (A > 0 && m % A == 0) { memset(w, 0, 8 * W); for (int e = 0; e < E; e++) if (te[e]) w[e >> 6] |= 1ULL << (e & 63);
            fwrite(w, 8, W, F); }
    }
    double dt = agora() - t0; fclose(F);
    printf("{\"R\": %d, \"L\": %d, \"k\": %d, \"c\": %d, \"movimentos\": %lld, \"a_cada\": %lld, \"segundos\": %.4f, \"us_por_movimento\": %.4f, "
           "\"nos_por_movimento\": %.1f, \"log_preenchimentos_medio\": %.4f, \"max_preenchimentos\": %llu, \"arestas_trocadas_por_movimento\": %.4f, \"verificado\": %d}\n",
           R, L, k, c, (long long)M, (long long)A, dt, 1e6 * dt / M, (double)nos_tot / mov, logsol / mov, (unsigned long long)maxsol,
           (double)trocas_tot / mov, verif);
    return 0;
}
