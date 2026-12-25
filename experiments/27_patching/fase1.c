/* fase1.c -- Fase 1: reproduz, no 6x6, a análise de fusão de ciclos do `lut.py`
 * (enviado junto com o PROMPT). Reescrita do zero: o lut.py original faz exec de
 * um `f.py` que não veio no pacote, então não foi executado.
 *
 * 1. Enumera todos os 2-fatores do grafo do cavalo 6x6 (backtracking por aresta).
 *    Esperado: 36.236 2-fatores, 9.862 com um ciclo só (passeios), 26.374 com mais.
 * 2. Losango = 4-ciclo do grafo (no grafo do cavalo, todo 4-ciclo é um paralelogramo)
 *    que alterna dentro/fora do 2-fator, com as duas arestas de dentro em ciclos
 *    DIFERENTES. A troca sempre funde os dois ciclos em um (k -> k-1).
 *    Hexágono alternante = 6-ciclo do grafo com 3 arestas dentro, alternando; a troca
 *    dá outro 2-fator. Só conta se o número de ciclos cair.
 * 3. Para cada 2-fator com k >= 2 ciclos mede, como o lut.py:
 *    (a) existe sequência de losangos até um passeio?  (busca com memória)
 *    (b) fusões aleatórias gulosas por losango (escolha uniforme entre os losangos
 *        válidos, até travar ou virar passeio) chegam a um passeio?
 *    (c) existe sequência de losangos ou hexágonos, cada um diminuindo k, até um passeio?
 * Também escreve a frequência exata de cada aresta nos 9.862 passeios (Fase 4).
 *
 * Uso: fase1 [semente] [saida_freq.txt]
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>

#define R 6
#define C 6
#define V (R * C)
#define MAXE 128

static int E, eu[MAXE], ew[MAXE], eid[V][V];
static int nviz[V], viz[V][8];

typedef struct { uint64_t w[2]; } Bits;
static inline int tem(const Bits *b, int e) { return (b->w[e >> 6] >> (e & 63)) & 1; }
static inline void liga(Bits *b, int e) { b->w[e >> 6] ^= 1ULL << (e & 63); }

/* ---- enumeração dos 2-fatores ---- */
static Bits *TF; static int nTF, capTF;
static int grau[V], resta[V];
static Bits cur;
static void enumera(int e) {
    if (e == E) {
        for (int v = 0; v < V; v++) if (grau[v] != 2) return;
        if (nTF == capTF) { capTF = capTF ? capTF * 2 : 1024; TF = realloc(TF, sizeof(Bits) * capTF); }
        TF[nTF++] = cur; return;
    }
    int a = eu[e], b = ew[e];
    resta[a]--; resta[b]--;
    /* fora */
    if (grau[a] + resta[a] >= 2 && grau[b] + resta[b] >= 2) enumera(e + 1);
    /* dentro */
    if (grau[a] < 2 && grau[b] < 2) {
        grau[a]++; grau[b]++; liga(&cur, e);
        enumera(e + 1);
        grau[a]--; grau[b]--; liga(&cur, e);
    }
    resta[a]++; resta[b]++;
}

/* ---- tabela hash Bits -> índice ---- */
static int *ht; static int hcap;
static uint64_t hb(const Bits *b) { uint64_t h = b->w[0] * 0x9E3779B97F4A7C15ULL ^ (b->w[1] + 0x632BE59BD9B4E019ULL) * 0xC2B2AE3D27D4EB4FULL; return h ^ (h >> 29); }
static void hput(int i) { uint64_t j = hb(&TF[i]) & (hcap - 1); while (ht[j] >= 0) j = (j + 1) & (hcap - 1); ht[j] = i; }
static int hget(const Bits *b) {
    uint64_t j = hb(b) & (hcap - 1);
    while (ht[j] >= 0) { if (!memcmp(&TF[ht[j]], b, sizeof(Bits))) return ht[j]; j = (j + 1) & (hcap - 1); }
    return -1;
}

/* rótulo de ciclo por vértice; devolve número de ciclos */
static int rotula(const Bits *F, int *lab) {
    int nb[V][2]; for (int v = 0; v < V; v++) nb[v][0] = nb[v][1] = -1;
    for (int e = 0; e < E; e++) if (tem(F, e)) {
        int a = eu[e], b = ew[e];
        nb[a][nb[a][0] >= 0] = b; nb[b][nb[b][0] >= 0] = a;
    }
    for (int v = 0; v < V; v++) lab[v] = -1;
    int k = 0;
    for (int s = 0; s < V; s++) if (lab[s] < 0) {
        int ant = -1, x = s;
        do { lab[x] = k; int y = nb[x][0] != ant ? nb[x][0] : nb[x][1]; ant = x; x = y; } while (x != s);
        k++;
    }
    return k;
}

/* ---- 4-ciclos e 6-ciclos (listas de arestas em ordem cíclica) ---- */
static int (*Q4)[4]; static int nQ4;
static int (*H6)[6]; static int nH6;
static int cam[6];
static void busca(int L, int d) {
    int x = cam[d - 1];
    if (d == L) {
        if (eid[x][cam[0]] < 0 || cam[1] > cam[L - 1]) return;  /* fecha; uma orientação */
        int (*dst) = L == 4 ? (nQ4++, Q4 = realloc(Q4, sizeof(*Q4) * nQ4), Q4[nQ4 - 1]) : (nH6++, H6 = realloc(H6, sizeof(*H6) * nH6), H6[nH6 - 1]);
        for (int i = 0; i < L; i++) dst[i] = eid[cam[i]][cam[(i + 1) % L]];
        return;
    }
    for (int k = 0; k < nviz[x]; k++) {
        int y = viz[x][k]; if (y <= cam[0]) continue;
        int rep = 0; for (int i = 0; i < d; i++) if (cam[i] == y) rep = 1;
        if (rep) continue;
        cam[d] = y; busca(L, d + 1);
    }
}

/* movimentos a partir do 2-fator i; tipo: 0 = só losangos, 1 = losangos + hexágonos que diminuem k */
static int lab_[V];
static int movimentos(int i, int tipo, int *out, int *nciclos) {
    const Bits *F = &TF[i];
    int k = rotula(F, lab_); if (nciclos) *nciclos = k;
    int n = 0;
    for (int q = 0; q < nQ4; q++) {
        int *c = Q4[q];
        int d0 = tem(F, c[0]), d1 = tem(F, c[1]), d2 = tem(F, c[2]), d3 = tem(F, c[3]);
        if (!(d0 == d2 && d1 == d3 && d0 != d1)) continue;
        int ea = d0 ? c[0] : c[1], eb = d0 ? c[2] : c[3];
        if (lab_[eu[ea]] == lab_[eu[eb]]) continue;
        Bits G = *F; for (int t = 0; t < 4; t++) liga(&G, c[t]);
        int j = hget(&G); if (j < 0) { fprintf(stderr, "erro: losango saiu dos 2-fatores\n"); exit(1); }
        out[n++] = j;
    }
    if (tipo == 1) {
        int lb[V];
        for (int h = 0; h < nH6; h++) {
            int *c = H6[h], ok = 1, d0 = tem(F, c[0]);
            for (int t = 0; t < 6; t++) if (tem(F, c[t]) != ((t & 1) ? !d0 : d0)) { ok = 0; break; }
            if (!ok) continue;
            Bits G = *F; for (int t = 0; t < 6; t++) liga(&G, c[t]);
            if (rotula(&G, lb) >= k) continue;
            int j = hget(&G); if (j < 0) { fprintf(stderr, "erro: hexagono saiu dos 2-fatores\n"); exit(1); }
            out[n++] = j;
        }
    }
    return n;
}

static signed char *memo[2]; static int *kc;
static int resgata(int i, int tipo) {
    if (kc[i] == 1) return 1;
    if (memo[tipo][i] >= 0) return memo[tipo][i];
    int mv[4096], n = movimentos(i, tipo, mv, NULL), r = 0;
    for (int t = 0; t < n && !r; t++) if (kc[mv[t]] < kc[i] && resgata(mv[t], tipo)) r = 1;
    memo[tipo][i] = r; return r;
}

static uint64_t rs = 1;
static uint64_t xs(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }

int main(int argc, char **argv) {
    rs = argc > 1 ? strtoull(argv[1], 0, 10) * 0x9E3779B97F4A7C15ULL + 1 : 1;
    memset(eid, -1, sizeof(eid));
    for (int r = 0; r < R; r++) for (int c = 0; c < C; c++)
        for (int dr = -2; dr <= 2; dr++) for (int dc = -2; dc <= 2; dc++) {
            if (abs(dr * dc) != 2) continue;
            int r2 = r + dr, c2 = c + dc; if (r2 < 0 || r2 >= R || c2 < 0 || c2 >= C) continue;
            int u = r * C + c, w = r2 * C + c2; viz[u][nviz[u]++] = w;
            if (u < w) { eu[E] = u; ew[E] = w; eid[u][w] = eid[w][u] = E; E++; }
        }
    for (int v = 0; v < V; v++) resta[v] = nviz[v];
    enumera(0);
    kc = malloc(sizeof(int) * nTF);
    int ntours = 0, lab[V];
    for (int i = 0; i < nTF; i++) { kc[i] = rotula(&TF[i], lab); ntours += kc[i] == 1; }
    printf("arestas %d\n2-fatores %d  passeios %d  com varios ciclos %d\n", E, nTF, ntours, nTF - ntours);
    hcap = 1; while (hcap < 4 * nTF) hcap <<= 1;
    ht = malloc(sizeof(int) * hcap); memset(ht, -1, sizeof(int) * hcap);
    for (int i = 0; i < nTF; i++) hput(i);
    for (int L = 4; L <= 6; L += 2) for (int s = 0; s < V; s++) { cam[0] = s; busca(L, 1); }
    printf("4-ciclos (losangos possiveis) %d  6-ciclos %d\n", nQ4, nH6);

    for (int t = 0; t < 2; t++) { memo[t] = malloc(nTF); memset(memo[t], -1, nTF); }
    long tot[64] = {0}, ok0[64] = {0}, ok1[64] = {0}, gul[64] = {0};
    int maxk = 0;
    for (int i = 0; i < nTF; i++) {
        int k = kc[i]; if (k == 1) continue;
        if (k > maxk) maxk = k;
        tot[k]++;
        ok0[k] += resgata(i, 0);
        ok1[k] += resgata(i, 1);
        int g = i, mv[4096];
        for (;;) {
            if (kc[g] == 1) { gul[k]++; break; }
            int n = movimentos(g, 0, mv, NULL);
            if (!n) break;
            g = mv[xs() % n];
        }
    }
    long T = 0, O0 = 0, O1 = 0, G = 0;
    printf("%-8s %7s %10s %10s %12s\n", "ciclos", "2-fat", "losangos", "guloso", "los+hex");
    for (int k = 2; k <= maxk; k++) if (tot[k]) {
        printf("%-8d %7ld %9.1f%% %9.1f%% %11.1f%%\n", k, tot[k], 100.0 * ok0[k] / tot[k], 100.0 * gul[k] / tot[k], 100.0 * ok1[k] / tot[k]);
        T += tot[k]; O0 += ok0[k]; O1 += ok1[k]; G += gul[k];
    }
    long t3 = 0, o3 = 0; for (int k = 3; k <= maxk; k++) { t3 += tot[k]; o3 += ok1[k]; }
    printf("total    %7ld %9.1f%% %9.1f%% %11.1f%%\n", T, 100.0 * O0 / T, 100.0 * G / T, 100.0 * O1 / T);
    printf("los+hex: 2 ciclos %.1f%%  3 ou mais %.1f%% (%ld/%ld)\n", 100.0 * ok1[2] / tot[2], 100.0 * o3 / t3, o3, t3);

    if (argc > 2) {   /* frequência exata de cada aresta nos passeios */
        FILE *f = fopen(argv[2], "w");
        fprintf(f, "# aresta u w passeios_que_usam (de %d)\n", ntours);
        for (int e = 0; e < E; e++) {
            long c = 0; for (int i = 0; i < nTF; i++) if (kc[i] == 1 && tem(&TF[i], e)) c++;
            fprintf(f, "%d %d %d %ld\n", e, eu[e], ew[e], c);
        }
        fclose(f);
    }
    return 0;
}
