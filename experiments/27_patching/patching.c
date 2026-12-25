/* patching.c -- Fase 2: passeios fechados do cavalo n x m por 2-fator aleatório + fusão
 * de ciclos ("patching", no espírito de Karp, SIAM J. Comput. 8, 1979; o que é próprio
 * daqui é só a peça de fusão por losangos e hexágonos do grafo do cavalo).
 *
 * P1. 2-fator aleatório = união de dois emparelhamentos perfeitos disjuntos do grafo
 *     bipartido (cor da casa). Hopcroft-Karp com ordem de vizinhos embaralhada; o segundo
 *     emparelhamento é procurado no grafo sem as arestas do primeiro. Se não existir,
 *     recomeça (contamos as tentativas). Opcional: `mistura` x V propostas de flip de 4 e
 *     6 ciclos alternantes sobre 2-fatores (sem exigir ciclo único), só para embaralhar.
 * P2. Fusão. Rótulo de ciclo por casa + union-find sobre os rótulos. Pilha de losangos
 *     (4-ciclos do grafo; todos são paralelogramos) a examinar; um losango alternante com
 *     as duas arestas de dentro em ciclos distintos é aplicado (funde os dois ciclos),
 *     e os losangos que tocam as 4 arestas mudadas voltam para a pilha. Pilha vazia =
 *     não há losango válido. Então varre os hexágonos alternantes (6-ciclos) até achar um
 *     que diminua o número de ciclos (3 ciclos distintos: sempre funde; 2 distintos:
 *     testa andando no ciclo). Nada disso: travou.
 *       variante `reinicio`: descarta e sorteia outro 2-fator;
 *       variante `neutro`  : faz um flip de losango dentro de um ciclo que não muda os
 *                            ciclos (perto de um ciclo pequeno) e tenta de novo, até
 *                            `lim_neutro` flips por 2-fator; depois reinicia.
 * P3. Todo passeio passa por um checador independente (só coordenadas: permutação das
 *     casas e saltos de cavalo consecutivos, inclusive o de fechamento). Falhas contadas.
 *
 * Passeios distintos: hash de 128 bits do conjunto de arestas (Zobrist).
 *
 * Uso: patching n m segundos semente variante [mistura] [lim_neutro] [despejo.txt] [freq.txt]
 *   variante = reinicio | neutro | cadeia
 *     cadeia: P1 opção (b). O primeiro 2-fator vem dos emparelhamentos; cada 2-fator
 *             seguinte sai do anterior (o último passeio ou o 2-fator travado) por
 *             `mistura` x V propostas de flip (padrão 1 x V). Travou: segue a cadeia.
 *             Passeios seguidos ficam correlacionados (só distintos, não independentes).
 *   despejo  = arquivo com as sequências de todos os passeios distintos ("-" = nenhum)
 *   freq     = contagem de uso de cada aresta, com multiplicidade, e histograma das
 *              multiplicidades por passeio distinto (Fase 4)
 * Saída: uma linha chave=valor. O tempo de montagem das tabelas (LUT) é medido à parte;
 * a taxa usa só a janela de geração (`segundos`).
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>

static double agora(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec + 1e-9 * t.tv_nsec; }
static uint64_t rs = 88172645463325252ULL;
static inline uint64_t xs(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }
static inline int rnd(int k) { return (int)(xs() % (uint64_t)k); }

static int N, M, V, E;
static int *eu, *ew;              /* arestas */
static int *dire;                 /* dire[v*8+k] = aresta na direção k ou -1 */
static const int DR[8] = {-2,-2,-1,-1,1,1,2,2}, DC[8] = {-1,1,-2,2,-2,2,-1,1};
static int *adjp, *adjv, *adje;   /* CSR de vizinhos */

static int aresta(int u, int w) {
    int du = w / M - u / M, dc = w % M - u % M;
    for (int k = 0; k < 8; k++) if (DR[k] == du && DC[k] == dc) return dire[u * 8 + k];
    return -1;
}

/* ---- ciclos curtos: 4 (losangos) e 6 (hexágonos), arestas em ordem cíclica ---- */
static int *Q4, nQ4, capQ4; static int *H6, nH6, capH6;
static int *q4p, *q4l;            /* CSR: losangos que contêm cada aresta */
static int cam[6];
static void busca(int L, int d) {
    int x = cam[d - 1];
    if (d == L) {
        int e = aresta(x, cam[0]);
        if (e < 0 || cam[1] > cam[L - 1]) return;
        int **lst = L == 4 ? &Q4 : &H6; int *n = L == 4 ? &nQ4 : &nH6, *cap = L == 4 ? &capQ4 : &capH6;
        if (*n == *cap) { *cap = *cap ? *cap * 2 : 4096; *lst = realloc(*lst, sizeof(int) * L * *cap); }
        for (int i = 0; i < L; i++) (*lst)[*n * L + i] = aresta(cam[i], cam[(i + 1) % L]);
        (*n)++; return;
    }
    for (int i = adjp[x]; i < adjp[x + 1]; i++) {
        int y = adjv[i]; if (y <= cam[0]) continue;
        int rep = 0; for (int j = 1; j < d; j++) if (cam[j] == y) { rep = 1; break; }
        if (rep) continue;
        cam[d] = y; busca(L, d + 1);
    }
}

static void montar(int n, int m) {
    N = n; M = m; V = n * m;
    dire = malloc(sizeof(int) * 8 * V); eu = malloc(sizeof(int) * 4 * V); ew = malloc(sizeof(int) * 4 * V);
    for (int i = 0; i < 8 * V; i++) dire[i] = -1;
    E = 0;
    for (int u = 0; u < V; u++) for (int k = 0; k < 8; k++) {
        int r = u / M + DR[k], c = u % M + DC[k];
        if (r < 0 || r >= N || c < 0 || c >= M) continue;
        int w = r * M + c;
        if (u < w) { eu[E] = u; ew[E] = w; dire[u * 8 + k] = E; dire[w * 8 + (7 - k)] = E; E++; }
    }
    adjp = calloc(V + 1, sizeof(int));
    for (int e = 0; e < E; e++) { adjp[eu[e] + 1]++; adjp[ew[e] + 1]++; }
    for (int v = 0; v < V; v++) adjp[v + 1] += adjp[v];
    adjv = malloc(sizeof(int) * 2 * E); adje = malloc(sizeof(int) * 2 * E);
    int *pos = calloc(V, sizeof(int));
    for (int e = 0; e < E; e++) {
        int a = eu[e], b = ew[e];
        adjv[adjp[a] + pos[a]] = b; adje[adjp[a] + pos[a]++] = e;
        adjv[adjp[b] + pos[b]] = a; adje[adjp[b] + pos[b]++] = e;
    }
    free(pos);
    for (int L = 4; L <= 6; L += 2) for (int s = 0; s < V; s++) { cam[0] = s; busca(L, 1); }
    q4p = calloc(E + 1, sizeof(int));
    for (int q = 0; q < nQ4; q++) for (int t = 0; t < 4; t++) q4p[Q4[4 * q + t] + 1]++;
    for (int e = 0; e < E; e++) q4p[e + 1] += q4p[e];
    q4l = malloc(sizeof(int) * 4 * nQ4); pos = calloc(E, sizeof(int));
    for (int q = 0; q < nQ4; q++) for (int t = 0; t < 4; t++) { int e = Q4[4 * q + t]; q4l[q4p[e] + pos[e]++] = q; }
    free(pos);
    /* hexágonos em ordem aleatória fixa (a varredura começa num ponto aleatório) */
    for (int i = nH6 - 1; i > 0; i--) { int j = rnd(i + 1); for (int t = 0; t < 6; t++) { int x = H6[6 * i + t]; H6[6 * i + t] = H6[6 * j + t]; H6[6 * j + t] = x; } }
}

/* ---- estado do 2-fator ---- */
static unsigned char *dentro;
static int *nb;                   /* nb[2v], nb[2v+1] */
static int *lab, *ufp, *ufs, ncic;
static int achar(int x) { while (ufp[x] != x) { ufp[x] = ufp[ufp[x]]; x = ufp[x]; } return x; }
static inline void nb_tira(int a, int b) { if (nb[2 * a] == b) nb[2 * a] = -1; else nb[2 * a + 1] = -1; }
static inline void nb_poe(int a, int b) { if (nb[2 * a] < 0) nb[2 * a] = b; else nb[2 * a + 1] = b; }
static void troca(const int *c, int L) {   /* aplica o flip de um ciclo alternante */
    for (int i = 0; i < L; i++) if (dentro[c[i]]) { nb_tira(eu[c[i]], ew[c[i]]); nb_tira(ew[c[i]], eu[c[i]]); }
    for (int i = 0; i < L; i++) if (!dentro[c[i]]) { nb_poe(eu[c[i]], ew[c[i]]); nb_poe(ew[c[i]], eu[c[i]]); }
    for (int i = 0; i < L; i++) dentro[c[i]] ^= 1;
}
static int alterna(const int *c, int L) {
    int d0 = dentro[c[0]];
    for (int i = 1; i < L; i++) if (dentro[c[i]] != ((i & 1) ? !d0 : d0)) return 0;
    return 1;
}
static void rotular(void) {
    for (int v = 0; v < V; v++) lab[v] = -1;
    ncic = 0;
    for (int s = 0; s < V; s++) if (lab[s] < 0) {
        int ant = -1, x = s, L = 0;
        do { lab[x] = ncic; L++; int y = nb[2 * x] != ant ? nb[2 * x] : nb[2 * x + 1]; ant = x; x = y; } while (x != s);
        ufp[ncic] = ncic; ufs[ncic] = L; ncic++;
    }
}
static int unir(int a, int b) { a = achar(a); b = achar(b); if (a == b) return a; if (ufs[a] < ufs[b]) { int t = a; a = b; b = t; } ufp[b] = a; ufs[a] += ufs[b]; return a; }
static inline int ciclo(int v) { return achar(lab[v]); }

/* anda em lockstep a partir de k pontas (vértice, vizinho de saída); devolve o menor
 * comprimento de ciclo visto, parando ao passar de `lim` */
static int menor_ciclo(const int *ini, const int *prox, int k, int lim) {
    int x[6], ant[6];
    for (int i = 0; i < k; i++) { ant[i] = ini[i]; x[i] = prox[i]; }
    for (int passo = 1; passo <= lim; passo++) {
        for (int i = 0; i < k; i++) if (x[i] == ini[i]) return passo;
        for (int i = 0; i < k; i++) { int y = nb[2 * x[i]] != ant[i] ? nb[2 * x[i]] : nb[2 * x[i] + 1]; ant[i] = x[i]; x[i] = y; }
    }
    return lim + 1;
}

/* ---- P1: emparelhamentos (Hopcroft-Karp) ---- */
static int *cor, *pareL, *pareR, *dist, *fila, *ordem, *itp, *banida, *vperm;
static int nL; static int *Lv;
static int hk_bfs(void) {
    int h = 0, t = 0, achou = 0;
    for (int i = 0; i < nL; i++) { int u = Lv[i]; if (pareL[u] < 0) { dist[u] = 0; fila[t++] = u; } else dist[u] = -1; }
    while (h < t) {
        int u = fila[h++];
        for (int i = adjp[u]; i < adjp[u + 1]; i++) {
            int j = adjp[u] + vperm[i]; if (banida[adje[j]]) continue;
            int w = adjv[j], p = pareR[w];
            if (p < 0) achou = 1;
            else if (dist[p] < 0) { dist[p] = dist[u] + 1; fila[t++] = p; }
        }
    }
    return achou;
}
static int hk_dfs(int u) {
    for (; itp[u] < adjp[u + 1]; itp[u]++) {
        int j = adjp[u] + vperm[itp[u]]; if (banida[adje[j]]) continue;
        int w = adjv[j], p = pareR[w];
        if (p < 0 || (dist[p] == dist[u] + 1 && hk_dfs(p))) { pareL[u] = w; pareR[w] = u; itp[u]++; return 1; }
    }
    dist[u] = -1; return 0;
}
static int emparelhar(void) {   /* 1 se perfeito */
    for (int v = 0; v < V; v++) pareL[v] = pareR[v] = -1;
    /* guloso aleatório inicial */
    for (int i = 0; i < nL; i++) { int u = Lv[i];
        for (int k = adjp[u]; k < adjp[u + 1]; k++) { int j = adjp[u] + vperm[k]; if (banida[adje[j]]) continue; int w = adjv[j]; if (pareR[w] < 0) { pareL[u] = w; pareR[w] = u; break; } } }
    int tam = 0; for (int i = 0; i < nL; i++) tam += pareL[Lv[i]] >= 0;
    while (tam < nL && hk_bfs()) {
        for (int i = 0; i < nL; i++) itp[Lv[i]] = adjp[Lv[i]];
        for (int i = 0; i < nL; i++) if (pareL[Lv[i]] < 0 && hk_dfs(Lv[i])) tam++;
    }
    return tam == nL;
}
static void embaralha_viz(void) {
    for (int u = 0; u < V; u++) { int a = adjp[u], d = adjp[u + 1] - a;
        for (int i = 0; i < d; i++) vperm[a + i] = i;
        for (int i = d - 1; i > 0; i--) { int j = rnd(i + 1), t = vperm[a + i]; vperm[a + i] = vperm[a + j]; vperm[a + j] = t; } }
    for (int i = nL - 1; i > 0; i--) { int j = rnd(i + 1), t = Lv[i]; Lv[i] = Lv[j]; Lv[j] = t; }
}
static long tentativas_emp = 0;
static void mistura_flips(long props) {
    for (long p = 0; p < props; p++) {
        int tot = nQ4 + nH6, i = rnd(tot);
        const int *c = i < nQ4 ? &Q4[4 * i] : &H6[6 * (i - nQ4)]; int L = i < nQ4 ? 4 : 6;
        if (alterna(c, L)) troca(c, L);
    }
}
static void dois_fator(int mistura) {
    for (;;) {
        tentativas_emp++;
        memset(banida, 0, E * sizeof(int));
        embaralha_viz();
        if (!emparelhar()) continue;
        for (int i = 0; i < nL; i++) { int u = Lv[i]; banida[aresta(u, pareL[u])] = 1; }
        embaralha_viz();
        if (!emparelhar()) continue;
        break;
    }
    memset(dentro, 0, E);
    for (int v = 0; v < V; v++) nb[2 * v] = nb[2 * v + 1] = -1;
    for (int e = 0; e < E; e++) if (banida[e]) { dentro[e] = 1; nb_poe(eu[e], ew[e]); nb_poe(ew[e], eu[e]); }
    for (int i = 0; i < nL; i++) { int u = Lv[i], e = aresta(u, pareL[u]); dentro[e] = 1; nb_poe(u, pareL[u]); nb_poe(pareL[u], u); }
    mistura_flips((long)mistura * V);
    rotular();
}

/* ---- P2: fusão ---- */
static int *pilha, npilha; static unsigned char *napilha;
static void empilha_viz(const int *c, int L) {
    for (int i = 0; i < L; i++) for (int j = q4p[c[i]]; j < q4p[c[i] + 1]; j++) { int q = q4l[j]; if (!napilha[q]) { napilha[q] = 1; pilha[npilha++] = q; } }
}
static long m_los, m_hex, m_neu, varridos_hex, testes_hex2;
static int tenta_losango(int q) {
    const int *c = &Q4[4 * q];
    if (!alterna(c, 4)) return 0;
    int ea = dentro[c[0]] ? c[0] : c[1], eb = dentro[c[0]] ? c[2] : c[3];
    int a = ciclo(eu[ea]), b = ciclo(eu[eb]);
    if (a == b) return 0;
    troca(c, 4); unir(a, b); ncic--; m_los++;
    empilha_viz(c, 4);
    return 1;
}
static int hpos;
static int varre_hexagonos(void) {   /* 1 se aplicou um hexágono que diminui os ciclos */
    for (int cont = 0; cont < nH6; cont++) {
        hpos = hpos + 1 == nH6 ? 0 : hpos + 1;
        const int *c = &H6[6 * hpos]; varridos_hex++;
        if (!alterna(c, 6)) continue;
        int f[3], k = 0; for (int i = 0; i < 6; i++) if (dentro[c[i]]) f[k++] = c[i];
        int l0 = ciclo(eu[f[0]]), l1 = ciclo(eu[f[1]]), l2 = ciclo(eu[f[2]]);
        if (l0 != l1 && l1 != l2 && l0 != l2) {
            troca(c, 6); unir(unir(l0, l1), l2); ncic -= 2; m_hex++; empilha_viz(c, 6); return 1;
        }
        if (l0 == l1 && l1 == l2) continue;
        int la = l0, lb = l0 == l1 ? l2 : l1;
        int alvo = ufs[la] + ufs[lb];
        troca(c, 6); testes_hex2++;
        int ini[3], prox[3], j = 0;
        for (int i = 0; i < 6; i++) if (dentro[c[i]]) { ini[j] = eu[c[i]]; prox[j] = ew[c[i]]; j++; }
        if (menor_ciclo(ini, prox, 3, alvo) == alvo) { unir(la, lb); ncic--; m_hex++; empilha_viz(c, 6); return 1; }
        troca(c, 6);
    }
    return 0;
}
static int *pequenos; static int npeq;
static int flip_neutro(void) {
    /* vértices fora do maior ciclo */
    int big = -1, bs = -1; npeq = 0;
    for (int v = 0; v < V; v++) { int r = ciclo(v); if (ufs[r] > bs) { bs = ufs[r]; big = r; } }
    for (int v = 0; v < V; v++) if (ciclo(v) != big) pequenos[npeq++] = v;
    if (!npeq) return 0;
    for (int t = 0; t < 200; t++) {
        int v = pequenos[rnd(npeq)];
        int w = adjv[adjp[v] + rnd(adjp[v + 1] - adjp[v])];
        int x = rnd(2) ? v : w;
        int e = aresta(x, nb[2 * x + rnd(2)]);
        int nq = q4p[e + 1] - q4p[e]; if (!nq) continue;
        int q = q4l[q4p[e] + rnd(nq)]; const int *c = &Q4[4 * q];
        if (!alterna(c, 4)) continue;
        int ea = dentro[c[0]] ? c[0] : c[1], eb = dentro[c[0]] ? c[2] : c[3];
        int l = ciclo(eu[ea]); if (l != ciclo(eu[eb])) continue;   /* seria losango válido */
        troca(c, 4);
        int ini[2], prox[2], j = 0;
        for (int i = 0; i < 4; i++) if (dentro[c[i]]) { ini[j] = eu[c[i]]; prox[j] = ew[c[i]]; j++; }
        if (menor_ciclo(ini, prox, 2, ufs[l]) == ufs[l]) { m_neu++; empilha_viz(c, 4); return 1; }
        troca(c, 4);
    }
    return 0;
}

/* ---- P3: checador independente (só coordenadas) ---- */
static int checa(const int *seq, int n, int m) {
    int VV = n * m; char *vis = calloc(VV, 1); int ok = 1;
    for (int i = 0; i < VV && ok; i++) {
        int a = seq[i], b = seq[(i + 1) % VV];
        if (a < 0 || a >= VV || vis[a]) { ok = 0; break; }
        vis[a] = 1;
        int dr = a / m - b / m, dc = a % m - b % m; if (dr < 0) dr = -dr; if (dc < 0) dc = -dc;
        if (!((dr == 1 && dc == 2) || (dr == 2 && dc == 1))) ok = 0;
    }
    free(vis); return ok;
}

/* ---- passeios distintos ---- */
static uint64_t *zk1, *zk2;
typedef struct { uint64_t a, b; long c; } Ent;
static Ent *tab; static long tcap, tn;
static int registra(uint64_t a, uint64_t b) {   /* 1 se novo */
    if (2 * (tn + 1) > tcap) {
        long nc = tcap ? tcap * 2 : 1 << 16; Ent *nt = calloc(nc, sizeof(Ent));
        for (long i = 0; i < tcap; i++) if (tab[i].c) { long j = tab[i].a & (nc - 1); while (nt[j].c) j = (j + 1) & (nc - 1); nt[j] = tab[i]; }
        free(tab); tab = nt; tcap = nc;
    }
    long j = a & (tcap - 1);
    while (tab[j].c) { if (tab[j].a == a && tab[j].b == b) { tab[j].c++; return 0; } j = (j + 1) & (tcap - 1); }
    tab[j].a = a; tab[j].b = b; tab[j].c = 1; tn++; return 1;
}

int main(int argc, char **argv) {
    if (argc < 6) { fprintf(stderr, "uso: patching n m segundos semente reinicio|neutro [mistura] [lim_neutro] [despejo] [freq]\n"); return 1; }
    int n = atoi(argv[1]), m = atoi(argv[2]); double seg = atof(argv[3]);
    rs ^= (uint64_t)atoll(argv[4]) * 0x9E3779B97F4A7C15ULL; for (int i = 0; i < 16; i++) xs();
    int neutro = strcmp(argv[5], "neutro") == 0, cadeia = strcmp(argv[5], "cadeia") == 0;
    int mistura = argc > 6 ? atoi(argv[6]) : 0;
    int lim_neutro = argc > 7 ? atoi(argv[7]) : 1000;
    FILE *desp = argc > 8 && strcmp(argv[8], "-") ? fopen(argv[8], "w") : NULL;
    const char *arqfreq = argc > 9 ? argv[9] : NULL;

    double t0 = agora();
    montar(n, m);
    dentro = malloc(E); nb = malloc(sizeof(int) * 2 * V); lab = malloc(sizeof(int) * V);
    ufp = malloc(sizeof(int) * V); ufs = malloc(sizeof(int) * V);
    cor = malloc(sizeof(int) * V); pareL = malloc(sizeof(int) * V); pareR = malloc(sizeof(int) * V);
    dist = malloc(sizeof(int) * V); fila = malloc(sizeof(int) * V); itp = malloc(sizeof(int) * V);
    banida = malloc(sizeof(int) * E); vperm = malloc(sizeof(int) * 2 * E); Lv = malloc(sizeof(int) * V);
    pilha = malloc(sizeof(int) * nQ4); napilha = calloc(nQ4, 1); ordem = malloc(sizeof(int) * nQ4);
    pequenos = malloc(sizeof(int) * V);
    for (int v = 0; v < V; v++) if (((v / M) + (v % M)) % 2 == 0) Lv[nL++] = v;
    zk1 = malloc(8 * E); zk2 = malloc(8 * E); for (int e = 0; e < E; e++) { zk1[e] = xs(); zk2[e] = xs(); }
    long *usoA = calloc(E, sizeof(long));
    int *seq = malloc(sizeof(int) * V);
    double t_lut = agora() - t0;

    long fatores = 0, passeios = 0, falhas = 0, distintos = 0, k_ini_soma = 0, travou = 0, neutro_esgotou = 0;
    double tP1 = 0, tHex = 0, tNeu = 0, tP2 = 0, tP3 = 0, t_primeiro = -1;
    double ini = agora(), fim = ini + seg;
    while (agora() < fim) {
        double a = agora();
        if (cadeia && fatores > 0) { mistura_flips((long)(mistura ? mistura : 1) * V); rotular(); }
        else dois_fator(cadeia ? 0 : mistura);
        fatores++; k_ini_soma += ncic;
        double b = agora(); tP1 += b - a;
        npilha = 0;
        for (int i = 0; i < nQ4; i++) ordem[i] = i;
        for (int i = nQ4 - 1; i > 0; i--) { int j = rnd(i + 1), t = ordem[i]; ordem[i] = ordem[j]; ordem[j] = t; }
        for (int i = 0; i < nQ4; i++) { pilha[npilha++] = ordem[i]; napilha[ordem[i]] = 1; }
        hpos = rnd(nH6);
        int neu = 0, ok = 0;
        while (ncic > 1) {
            while (npilha && ncic > 1) { int q = pilha[--npilha]; napilha[q] = 0; tenta_losango(q); }
            if (ncic == 1) break;
            double h0 = agora(); int r = varre_hexagonos(); tHex += agora() - h0;
            if (r) continue;
            if (neutro && neu < lim_neutro) {
                double n0 = agora(); int s = flip_neutro(); tNeu += agora() - n0;
                if (s) { neu++; continue; }
            }
            if (neutro && neu >= lim_neutro) neutro_esgotou++;
            break;
        }
        while (npilha) napilha[pilha[--npilha]] = 0;
        double c = agora(); tP2 += c - b;
        if (ncic != 1) { travou++; continue; }
        ok = 1; (void)ok;
        /* P3 */
        int ant = -1, x = 0;
        for (int i = 0; i < V; i++) { seq[i] = x; int y = nb[2 * x] != ant ? nb[2 * x] : nb[2 * x + 1]; ant = x; x = y; }
        passeios++;
        if (!checa(seq, n, m)) { falhas++; tP3 += agora() - c; continue; }
        uint64_t h1 = 0, h2 = 0;
        for (int e = 0; e < E; e++) if (dentro[e]) { h1 += zk1[e]; h2 += zk2[e]; if (arqfreq) usoA[e]++; }
        if (registra(h1, h2)) {
            distintos++;
            if (t_primeiro < 0) t_primeiro = agora() - ini;
            if (desp) for (int i = 0; i < V; i++) fprintf(desp, "%d%c", seq[i], i + 1 < V ? ' ' : '\n');
        }
        tP3 += agora() - c;
    }
    double dt = agora() - ini;
    if (desp) fclose(desp);
    if (arqfreq) {
        FILE *f = fopen(arqfreq, "w");
        fprintf(f, "# passeios_validos %ld distintos %ld\n# aresta u w usos\n", passeios - falhas, distintos);
        for (int e = 0; e < E; e++) fprintf(f, "A %d %d %d %ld\n", e, eu[e], ew[e], usoA[e]);
        for (long i = 0; i < tcap; i++) if (tab[i].c) fprintf(f, "T %ld\n", tab[i].c);
        fclose(f);
    }
    printf("metodo=patching_%s%s n=%d m=%d seg=%.3f t_lut=%.4f nQ4=%d nH6=%d distintos=%ld taxa=%.3f "
           "passeios=%ld falhas_checador=%ld fatores=%ld sucesso=%.4f tent_emparelhamento=%ld "
           "ciclos_ini_medio=%.2f fusoes_los_por_passeio=%.2f fusoes_hex_por_passeio=%.3f neutros_por_passeio=%.3f "
           "travou=%ld neutro_esgotou=%ld hex_varridos=%ld hex2_testes=%ld t_primeiro=%.6f "
           "t_P1=%.4f t_P2=%.4f t_P2_hex=%.4f t_P2_neutro=%.4f t_P3=%.4f\n",
           neutro ? "neutro" : cadeia ? "cadeia" : "reinicio", mistura ? "_mist" : "", n, m, dt, t_lut, nQ4, nH6, distintos, distintos / dt,
           passeios, falhas, fatores, fatores ? (double)passeios / fatores : 0, tentativas_emp,
           fatores ? (double)k_ini_soma / fatores : 0,
           passeios ? (double)m_los / passeios : 0, passeios ? (double)m_hex / passeios : 0, passeios ? (double)m_neu / passeios : 0,
           travou, neutro_esgotou, varridos_hex, testes_hex2, t_primeiro, tP1, tP2, tHex, tNeu, tP3);
    return 0;
}
