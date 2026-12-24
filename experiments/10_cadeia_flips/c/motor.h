/* motor.h — motor multi-path em C (mesmo algoritmo do core/knight_tours.py).
 *
 *   Cópia de experiments/08_heuristicas/dnc_blocos/c2008/motor.h (branch
 *   experimento/dnc-blocos, commit ab19fbc). Única mudança: `deterministico`
 *   desliga o desempate aleatório em escolher(), para que processos paralelos
 *   percorram a mesma parte rasa da árvore.
 *
 *   variáveis-aresta FREE/ACTIVE/INACTIVE, propagação R2 até o ponto fixo,
 *   union-find incremental de segmentos, seleção de vértice por pressão
 *   (MRV ou atual), prioridade de aresta |f∞(L) - 0,5|, estado alterado no
 *   lugar com trilha de desfazer (como Kocay 1992 / Chalaturnyk 2008).
 *
 *   PODA opcional: o grafo H das arestas não descartadas (ACTIVE + FREE)
 *   precisa ser 2-conexo para conter um ciclo hamiltoniano. Se H estiver
 *   desconexo ou tiver vértice de corte, o ramo morre. DFS de Tarjan,
 *   O(V+E) por chamada. É o caso |K| = 1 do teste de conjunto separador
 *   de Chalaturnyk (2008, cap. 9): prior art.
 */
#ifndef MOTOR_H
#define MOTOR_H

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

enum { FREE = 0, ACTIVE = 1, INACTIVE = 2 };
enum { OK = 0, CONTRA = 1, SUBTOUR = 2, COMPLETO = 3 };

static int N, M, V, E;
static int *eu, *ew;
static int *adj, *adjp;
static int *tot;
static double *pri; static int *prim;

static unsigned char *fixd;
static int *deg, *ninac, *ufp, *ufs;

typedef struct { int *p; int v; } Desf;
typedef struct { unsigned char *p; unsigned char v; } DesfB;
static Desf *tr; static long ntr;
static DesfB *trb; static long ntrb;
#define SET(ptr, val) do { tr[ntr].p = &(ptr); tr[ntr].v = (ptr); ntr++; (ptr) = (val); } while (0)
#define SETB(ptr, val) do { trb[ntrb].p = &(ptr); trb[ntrb].v = (ptr); ntrb++; (ptr) = (val); } while (0)

static int *fila, *filav;
static int mrv = 1, usar_poda = 0, deterministico = 0;
static long long podas = 0, chamadas_poda = 0;

static unsigned long long rs = 88172645463325252ULL;
static inline unsigned long long xs(void) { rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return rs; }

static int nivel(int v) {
    int r = v / M, c = v % M, a = r, b = c;
    if (N - 1 - r < a) a = N - 1 - r;
    if (M - 1 - c < b) b = M - 1 - c;
    return a < b ? a : b;
}

static double finf(int L) {
    static const double F[6] = {0.528, 0.193, 0.198, 0.294, 0.247, 0.261};
    return L < 6 ? F[L] : 0.25;
}

static int achar(int v) { while (ufp[v] != v) v = ufp[v]; return v; }

static int propagar(int e0, int val0) {
    int topo = 0;
    fila[topo] = e0; filav[topo] = val0; topo++;
    while (topo) {
        topo--;
        int e = fila[topo], val = filav[topo];
        int cur = fixd[e];
        if (cur != FREE) {
            if ((cur == ACTIVE && val == 1) || (cur == INACTIVE && val == 0)) continue;
            return CONTRA;
        }
        int u = eu[e], w = ew[e];
        if (val == 1) {
            SETB(fixd[e], ACTIVE);
            SET(deg[u], deg[u] + 1);
            SET(deg[w], deg[w] + 1);
            if (deg[u] > 2 || deg[w] > 2) return CONTRA;
            int ru = achar(u), rw = achar(w);
            if (ru == rw) return ufs[ru] == V ? COMPLETO : SUBTOUR;
            if (ufs[ru] < ufs[rw]) { int t = ru; ru = rw; rw = t; }
            SET(ufp[rw], ru);
            SET(ufs[ru], ufs[ru] + ufs[rw]);
        } else {
            SETB(fixd[e], INACTIVE);
            SET(ninac[u], ninac[u] + 1);
            SET(ninac[w], ninac[w] + 1);
            if (tot[u] - ninac[u] < 2 || tot[w] - ninac[w] < 2) return CONTRA;
        }
        int ends[2] = {u, w};
        for (int k = 0; k < 2; k++) {
            int x = ends[k];
            int d = deg[x], av = tot[x] - ninac[x];
            if (d == 2) {
                for (int i = adjp[x]; i < adjp[x + 1]; i++)
                    if (fixd[adj[i]] == FREE) { fila[topo] = adj[i]; filav[topo] = 0; topo++; }
            } else if (av == 2) {
                for (int i = adjp[x]; i < adjp[x + 1]; i++)
                    if (fixd[adj[i]] == FREE) { fila[topo] = adj[i]; filav[topo] = 1; topo++; }
            }
        }
    }
    return OK;
}

/* ---- poda: H = arestas não INACTIVE precisa ser 2-conexo ---- */
static int *tj_disc, *tj_low, *tj_it, *tj_pe, *tj_pilha;

static int h_biconexo(void) {
    chamadas_poda++;
    memset(tj_disc, 0, sizeof(int) * V);
    int t = 0, topo = 0, raiz = 0, filhos_raiz = 0;
    tj_disc[raiz] = tj_low[raiz] = ++t;
    tj_it[raiz] = adjp[raiz]; tj_pe[raiz] = -1;
    tj_pilha[topo++] = raiz;
    while (topo) {
        int v = tj_pilha[topo - 1];
        if (tj_it[v] < adjp[v + 1]) {
            int e = adj[tj_it[v]++];
            if (fixd[e] == INACTIVE || e == tj_pe[v]) continue;
            int w = eu[e] == v ? ew[e] : eu[e];
            if (!tj_disc[w]) {
                tj_disc[w] = tj_low[w] = ++t;
                tj_it[w] = adjp[w]; tj_pe[w] = e;
                tj_pilha[topo++] = w;
                if (v == raiz) filhos_raiz++;
            } else if (tj_disc[w] < tj_low[v]) {
                tj_low[v] = tj_disc[w];
            }
        } else {
            topo--;
            if (topo) {
                int p = tj_pilha[topo - 1];
                if (tj_low[v] < tj_low[p]) tj_low[p] = tj_low[v];
                if (p != raiz && tj_low[v] >= tj_disc[p]) { podas++; return 0; }
            }
        }
    }
    if (t < V || filhos_raiz > 1) { podas++; return 0; }
    return 1;
}

static int cand[1 << 16];

/* escolhe entre os vértices de `lista` (ou todos, se lista == NULL) */
static int escolher(const int *lista, int nl, int *pval) {
    int best = -1000000000, nc = 0;
    int lim = lista ? nl : V;
    for (int i = 0; i < lim; i++) {
        int v = lista ? lista[i] : i;
        int livres = tot[v] - deg[v] - ninac[v];
        if (!livres) continue;
        int folga = tot[v] - ninac[v] - 2;
        int s = deg[v] * 100 + (mrv ? -folga : folga);
        if (s > best) { best = s; nc = 0; cand[nc++] = v; }
        else if (s == best) cand[nc++] = v;
    }
    if (!nc) return -1;
    int v = (nc == 1 || deterministico) ? cand[0] : cand[xs() % nc];
    double bp = -1; int be = -1;
    for (int i = adjp[v]; i < adjp[v + 1]; i++) {
        int e = adj[i];
        if (fixd[e] != FREE) continue;
        if (pri[e] > bp) { bp = pri[e]; be = e; *pval = prim[e]; }
    }
    return be;
}

static void desfazer(long a, long b) {
    while (ntr > a) { ntr--; *tr[ntr].p = tr[ntr].v; }
    while (ntrb > b) { ntrb--; *trb[ntrb].p = trb[ntrb].v; }
}

static int completo(void) {
    for (int v = 0; v < V; v++) if (deg[v] != 2) return 0;
    return ufs[achar(0)] == V;
}

/* fixa e propaga; aplica a poda se ligada. 1 = segue, 0 = morto,
 * 2 = tour completo */
static int passo(int e, int val) {
    int st = propagar(e, val);
    if (st == COMPLETO) return completo() ? 2 : 0;
    if (st != OK) return 0;
    if (usar_poda && !h_biconexo()) return 0;
    return 1;
}

static void montar(int n, int m) {
    N = n; M = m; V = N * M;
    static const int dr[8] = {-2,-2,-1,-1,1,1,2,2}, dc[8] = {-1,1,-2,2,-2,2,-1,1};
    eu = malloc(sizeof(int) * 8 * V); ew = malloc(sizeof(int) * 8 * V);
    E = 0;
    for (int r = 0; r < N; r++) for (int c = 0; c < M; c++) {
        int u = r * M + c;
        for (int k = 0; k < 8; k++) {
            int rr = r + dr[k], cc = c + dc[k];
            if (rr < 0 || rr >= N || cc < 0 || cc >= M) continue;
            int w = rr * M + cc;
            if (u < w) { eu[E] = u; ew[E] = w; E++; }
        }
    }
    tot = calloc(V, sizeof(int)); adjp = calloc(V + 1, sizeof(int)); adj = malloc(sizeof(int) * 2 * E);
    for (int e = 0; e < E; e++) { tot[eu[e]]++; tot[ew[e]]++; }
    for (int v = 0; v < V; v++) adjp[v + 1] = adjp[v] + tot[v];
    int *pos = calloc(V, sizeof(int));
    for (int e = 0; e < E; e++) {
        adj[adjp[eu[e]] + pos[eu[e]]++] = e;
        adj[adjp[ew[e]] + pos[ew[e]]++] = e;
    }
    free(pos);
    pri = malloc(sizeof(double) * E); prim = malloc(sizeof(int) * E);
    for (int e = 0; e < E; e++) {
        int L = nivel(eu[e]), L2 = nivel(ew[e]); if (L2 < L) L = L2;
        double f = finf(L);
        pri[e] = f > 0.5 ? f - 0.5 : 0.5 - f;
        prim[e] = f > 0.5;
    }
    fixd = calloc(E, 1); deg = calloc(V, sizeof(int)); ninac = calloc(V, sizeof(int));
    ufp = malloc(sizeof(int) * V); ufs = malloc(sizeof(int) * V);
    for (int v = 0; v < V; v++) { ufp[v] = v; ufs[v] = 1; }
    /* cada aresta muda no máximo uma vez por caminho raiz-folha: 3 SETs
     * inteiros + 1 de byte por fixação, mais as uniões */
    long cap = 8L * E + 1024;
    tr = malloc(sizeof(Desf) * cap); trb = malloc(sizeof(DesfB) * cap);
    fila = malloc(sizeof(int) * 16 * E); filav = malloc(sizeof(int) * 16 * E);
    tj_disc = malloc(sizeof(int) * V); tj_low = malloc(sizeof(int) * V);
    tj_it = malloc(sizeof(int) * V); tj_pe = malloc(sizeof(int) * V);
    tj_pilha = malloc(sizeof(int) * V);
}

/* propagação inicial (cantos); devolve status de `passo` */
static int inicial(void) {
    for (int v = 0; v < V; v++)
        if (tot[v] - ninac[v] == 2 && deg[v] < 2)
            for (int i = adjp[v]; i < adjp[v + 1]; i++)
                if (fixd[adj[i]] == FREE) {
                    int st = propagar(adj[i], 1);
                    if (st == COMPLETO) return completo() ? 2 : 0;
                    if (st != OK) return 0;
                }
    if (usar_poda && !h_biconexo()) return 0;
    return 1;
}

static double agora(void) {
    struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec + 1e-9 * t.tv_nsec;
}

#endif
