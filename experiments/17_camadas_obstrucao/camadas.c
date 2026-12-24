/* camadas.c — decomposição da obstrução aos flips em 3 camadas
 * (linear / grau / conexidade) para 2-fatores e tours do grafo do cavalo R×C.
 *
 * Uso:  camadas R C [Lmax] [so_tours]
 *   R <= C; vértice v = col*R + lin (ordem por colunas: fronteira ~2R).
 *   Lmax: maior comprimento de ciclo alternante testado na etapa 3 (padrão 10).
 *   so_tours=1: guarda só os tours (para quando os 2-fatores não cabem).
 *
 * Saída: uma linha JSON por medida, em stdout.
 *
 * O que faz:
 *  1. monta o grafo; arestas numeradas (E <= 127, máscara unsigned __int128);
 *  2. enumera TODOS os 2-fatores por backtracking vértice a vértice
 *     (cada vértice completa grau 2 com vizinhos posteriores); marca os tours;
 *  3. enumera os ciclos simples de comprimento 4, 6, ..., Lmax;
 *  4. álgebra linear sobre F2: dim span(losangos), dim span(losangos+hexágonos),
 *     beta1; classe (coset) de cada estado mod span(losangos); paridades #H+, #V+;
 *  5. union-find: componentes por losangos; por losangos+hexágonos; depois
 *     acrescenta ciclos de 8, 10, ... (só a partir de estados fora da maior
 *     componente, o que basta para achar toda fusão) até conectar.
 * Um flip F -> F ^ c é válido se F contém exatamente um dos dois emparelhamentos
 * alternados de c (então F ^ c é 2-fator) e, no caso dos tours, se F ^ c é tour
 * (consulta por busca binária na lista ordenada).
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <time.h>

typedef unsigned __int128 u128;
#define BIT(e) (((u128)1) << (e))

static int R, Cc, V, E;
static int adjn[256], adj[256][8], adje[256][8];
static int eu[200], ew[200];
static int etipo[200]; /* 0=H+,1=H-,2=V+,3=V- (H: |dlin|=1) */

static double agora(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec + 1e-9 * t.tv_nsec; }

/* ---------------- 2-fatores ---------------- */
static int deg[256], nb[256][2], nbe[256][2];
static u128 cur;
static u128 *F = NULL; static unsigned char *Ftour = NULL;
static size_t nF = 0, capF = 0; static size_t nTour = 0;
static int so_tours = 0;
/* divisão da enumeração em partes: no vértice v_corte, só explora o nó de
 * índice i se i % partes == parte (cada parte ~ 1/partes do trabalho) */
static int parte = 0, partes = 1, v_corte = -1; static long cont_corte = 0;

static int eh_tour(void) {
    int prev = -1, x = 0, cnt = 0;
    do {
        int y = (nb[x][0] != prev) ? nb[x][0] : nb[x][1];
        if (nb[x][0] == nb[x][1]) return 0; /* impossível em grafo simples */
        prev = x; x = y; cnt++;
    } while (x != 0 && cnt <= V);
    return cnt == V;
}

static void guarda(int t) {
    if (so_tours && !t) return;
    if (nF == capF) {
        capF = capF ? capF * 2 : (1 << 16);
        F = realloc(F, capF * sizeof(u128)); Ftour = realloc(Ftour, capF);
        if (!F || !Ftour) { fprintf(stderr, "sem memoria\n"); exit(1); }
    }
    F[nF] = cur; Ftour[nF] = (unsigned char)t; nF++;
}

static void liga(int v, int w, int e) { nb[v][deg[v]] = w; nbe[v][deg[v]] = e; deg[v]++; nb[w][deg[w]] = v; nbe[w][deg[w]] = e; deg[w]++; cur ^= BIT(e); }
static void desliga(int v, int w, int e) { deg[v]--; deg[w]--; cur ^= BIT(e); }

/* poda: todo vértice u > v precisa poder completar grau 2 com vizinhos > v */
static int viavel(int v) {
    int lim = v + 2 * R + 2; if (lim > V - 1) lim = V - 1;
    for (int u = v + 1; u <= lim; u++) {
        int pot = deg[u];
        for (int k = 0; k < adjn[u] && pot < 2; k++) { int x = adj[u][k]; if (x > v && deg[x] < 2) pot++; }
        if (pot < 2) return 0;
    }
    return 1;
}

static void rec(int v) {
    if (v == V) { int t = eh_tour(); nTour += t; guarda(t); return; }
    if (v == v_corte) { if ((cont_corte++ % partes) != parte) return; }
    int need = 2 - deg[v];
    if (need == 0) { rec(v + 1); return; }
    int cand[8], ce[8], nc = 0;
    for (int k = 0; k < adjn[v]; k++) { int w = adj[v][k]; if (w > v && deg[w] < 2) { cand[nc] = w; ce[nc] = adje[v][k]; nc++; } }
    if (need == 1) {
        for (int i = 0; i < nc; i++) { liga(v, cand[i], ce[i]); if (viavel(v)) rec(v + 1); desliga(v, cand[i], ce[i]); }
    } else {
        for (int i = 0; i < nc; i++) for (int j = i + 1; j < nc; j++) {
            liga(v, cand[i], ce[i]); liga(v, cand[j], ce[j]);
            if (viavel(v)) rec(v + 1);
            desliga(v, cand[j], ce[j]); desliga(v, cand[i], ce[i]);
        }
    }
}

/* ---------------- ciclos ---------------- */
typedef struct { u128 c, m1; int L; } Mov;
static Mov *mov = NULL; static int nmov = 0, capmov = 0;
static int path[64], inpath[256];
static int Lalvo;

static int cmpu128(const void *a, const void *b) { u128 x = *(const u128 *)a, y = *(const u128 *)b; return x < y ? -1 : x > y; }

static int eid_of(int a, int b) { for (int k = 0; k < adjn[a]; k++) if (adj[a][k] == b) return adje[a][k]; return -1; }

static void dfs_ciclo(int s, int len) {
    int x = path[len - 1];
    if (len == Lalvo) {
        if (eid_of(x, s) >= 0 && path[1] < path[len - 1]) {
            u128 c = 0, m1 = 0;
            for (int i = 0; i < len; i++) { int e = eid_of(path[i], path[(i + 1) % len]); c |= BIT(e); if (i % 2 == 0) m1 |= BIT(e); }
            if (nmov == capmov) { capmov = capmov ? 2 * capmov : 1024; mov = realloc(mov, capmov * sizeof(Mov)); }
            mov[nmov].c = c; mov[nmov].m1 = m1; mov[nmov].L = len; nmov++;
        }
        return;
    }
    for (int k = 0; k < adjn[x]; k++) { int y = adj[x][k]; if (y > s && !inpath[y]) { inpath[y] = 1; path[len] = y; dfs_ciclo(s, len + 1); inpath[y] = 0; } }
}

static int ini_L[40], fim_L[40]; /* faixa de mov[] de cada comprimento */
static void gera_ciclos(int L) {
    Lalvo = L; ini_L[L] = nmov;
    for (int s = 0; s < V; s++) { path[0] = s; inpath[s] = 1; dfs_ciclo(s, 1); inpath[s] = 0; }
    fim_L[L] = nmov;
}

/* ---------------- álgebra linear F2 ---------------- */
static u128 piv[130]; static int npiv = 0; /* piv[h] com bit mais alto h, ou 0 */
static int topbit(u128 x) { int h = 127; while (h >= 0 && !((x >> h) & 1)) h--; return h; }
static u128 reduz(u128 x) { while (x) { int h = topbit(x); if (piv[h]) x ^= piv[h]; else return x; } return 0; }
static void insere(u128 x) { x = reduz(x); if (x) { piv[topbit(x)] = x; npiv++; } }
static u128 canon(u128 x) { for (int h = 127; h >= 0; h--) if (((x >> h) & 1) && piv[h]) x ^= piv[h]; return x; }

/* ---------------- busca e union-find ---------------- */
static long busca(u128 *S, size_t n, u128 x) {
    size_t lo = 0, hi = n;
    while (lo < hi) { size_t m = (lo + hi) / 2; if (S[m] < x) lo = m + 1; else hi = m; }
    return (lo < n && S[lo] == x) ? (long)lo : -1;
}
static int32_t *pai;
static int32_t acha(int32_t x) { while (pai[x] != x) { pai[x] = pai[pai[x]]; x = pai[x]; } return x; }
static int une(int32_t a, int32_t b) { a = acha(a); b = acha(b); if (a == b) return 0; if (a < b) pai[b] = a; else pai[a] = b; return 1; }

static void resumo(const char *rot, const char *conj, u128 *S, size_t n, double grau_medio, long isol_grau) {
    int32_t *tam = calloc(n, sizeof(int32_t)); size_t nc = 0, maior = 0, isol = 0;
    for (size_t i = 0; i < n; i++) tam[acha(i)]++;
    for (size_t i = 0; i < n; i++) if (tam[i]) { nc++; if ((size_t)tam[i] > maior) maior = tam[i]; if (tam[i] == 1) isol++; }
    printf("{\"tab\":\"%dx%d\",\"conj\":\"%s\",\"movs\":\"%s\",\"estados\":%zu,\"componentes\":%zu,\"maior\":%zu,\"isolados\":%zu", R, Cc, conj, rot, n, nc, maior, isol);
    if (grau_medio >= 0) printf(",\"trocas_validas_media\":%.4f,\"grau_zero\":%ld", grau_medio, isol_grau);
    if (nc > 1 && nc <= 64) { printf(",\"tamanhos\":["); int f = 1; for (size_t i = 0; i < n; i++) if (tam[i]) { printf("%s%d", f ? "" : ",", tam[i]); f = 0; } printf("]"); }
    printf("}\n"); fflush(stdout);
    free(tam); (void)S;
}

/* aplica movimentos [a,b) a partir dos estados i com filtro(i); retorna nº de fusões */
static long aplica(u128 *S, size_t n, int a, int b, const unsigned char *filtro, long *grau) {
    long fus = 0;
    for (size_t i = 0; i < n; i++) {
        if (filtro && !filtro[i]) continue;
        u128 f = S[i];
        for (int k = a; k < b; k++) {
            u128 x = f & mov[k].c;
            if (x != mov[k].m1 && x != (mov[k].c ^ mov[k].m1)) continue;
            long j = busca(S, n, f ^ mov[k].c);
            if (j < 0) continue;
            if (grau) grau[i]++;
            fus += une(i, j);
        }
    }
    return fus;
}

static void analisa(const char *conj, u128 *S, size_t n, int Lmax) {
    if (n == 0) { printf("{\"tab\":\"%dx%d\",\"conj\":\"%s\",\"estados\":0}\n", R, Cc, conj); return; }
    pai = malloc(n * sizeof(int32_t)); long *grau = calloc(n, sizeof(long));
    for (size_t i = 0; i < n; i++) pai[i] = i;
    double t0 = agora();
    aplica(S, n, ini_L[4], fim_L[4], NULL, grau);
    double gm = 0; long z = 0; for (size_t i = 0; i < n; i++) { gm += grau[i]; z += grau[i] == 0; }
    resumo("4", conj, S, n, gm / n, z);
    /* componentes por losangos dentro de cada classe linear (coset de span(losangos)) */
    {
        /* reaproveita: classe = canon(F) já com piv = span(losangos) (feito em main) */
        /* conta pares (classe, raiz) distintos: ordena chaves classe^raiz combinadas */
        typedef struct { u128 c; int32_t r; } P; P *p = malloc(n * sizeof(P));
        for (size_t i = 0; i < n; i++) { p[i].c = canon(S[i]); p[i].r = acha(i); }
        int cmpP(const void *a, const void *b) { const P *x = a, *y = b; if (x->c != y->c) return x->c < y->c ? -1 : 1; return (x->r > y->r) - (x->r < y->r); }
        qsort(p, n, sizeof(P), cmpP);
        printf("{\"tab\":\"%dx%d\",\"conj\":\"%s\",\"comp_losango_por_classe\":[", R, Cc, conj);
        size_t i = 0; int first = 1;
        while (i < n) {
            size_t j = i; long ncomp = 0, nest = 0; int32_t ult = -1;
            while (j < n && p[j].c == p[i].c) { if (p[j].r != ult) { ncomp++; ult = p[j].r; } nest++; j++; }
            /* paridades H+,V+ do primeiro estado da classe (checadas constantes em main) */
            printf("%s[%ld,%ld]", first ? "" : ",", nest, ncomp); first = 0; i = j;
        }
        printf("]}\n"); free(p);
    }
    /* losangos+hexágonos: grau recontado do zero; une() é idempotente */
    for (size_t i = 0; i < n; i++) grau[i] = 0;
    aplica(S, n, ini_L[4], fim_L[6], NULL, grau);
    gm = 0; z = 0; for (size_t i = 0; i < n; i++) { gm += grau[i]; z += grau[i] == 0; }
    resumo("4+6", conj, S, n, gm / n, z);
    fprintf(stderr, "[%s] 4 e 4+6: %.1fs\n", conj, agora() - t0);
    /* camadas seguintes */
    char rot[64] = "4+6";
    for (int L = 8; L <= Lmax; L += 2) {
        int32_t *tam = calloc(n, sizeof(int32_t)); int32_t rmax = 0; size_t nc = 0;
        for (size_t i = 0; i < n; i++) tam[acha(i)]++;
        for (size_t i = 0; i < n; i++) if (tam[i]) { nc++; if (tam[i] > tam[rmax]) rmax = i; }
        if (nc == 1) { free(tam); break; }
        unsigned char *fl = malloc(n); for (size_t i = 0; i < n; i++) fl[i] = acha(i) != rmax;
        free(tam);
        if (fim_L[L] == 0 && ini_L[L] == 0) gera_ciclos(L);
        double t1 = agora();
        aplica(S, n, ini_L[L], fim_L[L], fl, NULL);
        free(fl);
        snprintf(rot + strlen(rot), sizeof(rot) - strlen(rot), "+%d", L);
        resumo(rot, conj, S, n, -1, 0);
        fprintf(stderr, "[%s] +%d (%d ciclos): %.1fs\n", conj, L, fim_L[L] - ini_L[L], agora() - t1);
    }
    free(pai); free(grau);
}

int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "uso: camadas R C [Lmax] [so_tours]\n"); return 1; }
    R = atoi(argv[1]); Cc = atoi(argv[2]); int Lmax = argc > 3 ? atoi(argv[3]) : 10; so_tours = argc > 4 ? atoi(argv[4]) : 0;
    V = R * Cc; E = 0;
    static const int M[8][2] = {{1,2},{2,1},{-1,2},{-2,1},{1,-2},{2,-1},{-1,-2},{-2,-1}};
    for (int v = 0; v < V; v++) adjn[v] = 0;
    for (int u = 0; u < V; u++) {
        int lu = u % R, cu = u / R;
        for (int k = 0; k < 8; k++) {
            int l = lu + M[k][0], c = cu + M[k][1];
            if (l < 0 || l >= R || c < 0 || c >= Cc) continue;
            int w = c * R + l;
            if (u < w) {
                if (E >= 127) { fprintf(stderr, "E > 127\n"); return 1; }
                eu[E] = u; ew[E] = w;
                int dl = l - lu, dc = c - cu;
                etipo[E] = (abs(dl) == 1 ? 0 : 2) + (dl * dc > 0 ? 0 : 1);
                adj[u][adjn[u]] = w; adje[u][adjn[u]] = E; adjn[u]++;
                adj[w][adjn[w]] = u; adje[w][adjn[w]] = E; adjn[w]++;
                E++;
            }
        }
    }
    /* componentes do grafo para beta1 */
    int comp = 0, *vis = calloc(V, sizeof(int)), *st = malloc(V * sizeof(int));
    for (int s = 0; s < V; s++) if (!vis[s]) { comp++; int sp = 0; st[sp++] = s; vis[s] = 1; while (sp) { int x = st[--sp]; for (int k = 0; k < adjn[x]; k++) if (!vis[adj[x][k]]) { vis[adj[x][k]] = 1; st[sp++] = adj[x][k]; } } }
    int beta1 = E - V + comp;

    double t0 = agora();
    for (int v = 0; v < V; v++) deg[v] = 0;
    /* modos extras:
     *   so_tours=3 parte partes arq : enumera só a parte, grava os tours (binário u128) em arq e sai
     *   so_tours=2 arq1 arq2 ...    : não enumera; carrega os tours dos arquivos e analisa só os tours */
    if (so_tours == 3) {
        parte = atoi(argv[5]); partes = atoi(argv[6]); v_corte = V / 3; so_tours = 1;
        cur = 0; rec(0);
        FILE *fo = fopen(argv[7], "wb"); fwrite(F, sizeof(u128), nF, fo); fclose(fo);
        fprintf(stderr, "parte %d/%d: %zu tours, %.1fs\n", parte, partes, nF, agora() - t0);
        return 0;
    }
    if (so_tours == 2) {
        so_tours = 1;
        for (int a = 5; a < argc; a++) {
            FILE *fi = fopen(argv[a], "rb"); fseek(fi, 0, SEEK_END); size_t k = ftell(fi) / sizeof(u128); fseek(fi, 0, SEEK_SET);
            F = realloc(F, (nF + k) * sizeof(u128)); Ftour = realloc(Ftour, nF + k);
            if (fread(F + nF, sizeof(u128), k, fi) != k) { fprintf(stderr, "erro de leitura\n"); return 1; }
            memset(Ftour + nF, 1, k); nF += k; nTour += k; fclose(fi);
        }
    } else {
    cur = 0; rec(0);
    }
    double tenum = agora() - t0;
    fprintf(stderr, "enumeracao %dx%d: %zu guardados, %zu tours, %.1fs\n", R, Cc, nF, nTour, tenum);

    gera_ciclos(4); gera_ciclos(6);
    int n4 = fim_L[4] - ini_L[4], n6 = fim_L[6] - ini_L[6];
    /* dim span(4+6) */
    memset(piv, 0, sizeof piv); npiv = 0;
    for (int k = 0; k < nmov; k++) insere(mov[k].c);
    int dim46 = npiv;
    memset(piv, 0, sizeof piv); npiv = 0;
    for (int k = ini_L[4]; k < fim_L[4]; k++) insere(mov[k].c);
    int dim4 = npiv;

    /* separa conjuntos, ordena */
    size_t nT = 0;
    for (size_t i = 0; i < nF; i++) nT += Ftour[i];
    u128 *T = malloc((nT ? nT : 1) * sizeof(u128)); size_t q = 0;
    for (size_t i = 0; i < nF; i++) if (Ftour[i]) T[q++] = F[i];
    free(Ftour);
    qsort(T, nT, sizeof(u128), cmpu128);
    if (!so_tours) qsort(F, nF, sizeof(u128), cmpu128);

    /* classes lineares e paridades H+, V+ */
    u128 mH = 0, mV = 0, mHm = 0, mVm = 0;
    for (int e = 0; e < E; e++) { if (etipo[e] == 0) mH |= BIT(e); if (etipo[e] == 2) mV |= BIT(e); if (etipo[e] == 1) mHm |= BIT(e); if (etipo[e] == 3) mVm |= BIT(e); }
    /* (a) os losangos anulam #H+ e #V+ mod 2? */
    int anula = 1;
    for (int k = ini_L[4]; k < fim_L[4]; k++) { u128 c = mov[k].c; int h = 0, w = 0; for (int e = 0; e < E; e++) if ((c >> e) & 1) { h ^= (mH >> e) & 1; w ^= (mV >> e) & 1; } if (h || w) anula = 0; }
    /* (b) hexágonos que trocam H+ / V+ */
    int hexH = 0, hexV = 0;
    for (int k = ini_L[6]; k < fim_L[6]; k++) { u128 c = mov[k].c; int h = 0, w = 0; for (int e = 0; e < E; e++) if ((c >> e) & 1) { h ^= (mH >> e) & 1; w ^= (mV >> e) & 1; } hexH += h; hexV += w; }

    printf("{\"tab\":\"%dx%d\",\"V\":%d,\"E\":%d,\"beta1\":%d,\"n_losangos\":%d,\"n_hexagonos\":%d,\"dim_span_losangos\":%d,\"dim_span_los_hex\":%d,\"codim_losangos\":%d,\"codim_los_hex\":%d,\"losangos_anulam_Hp_Vp\":%d,\"hex_mudam_Hp\":%d,\"hex_mudam_Vp\":%d,\"n_2fatores\":%s%zu,\"n_tours\":%zu,\"t_enum\":%.1f}\n",
           R, Cc, V, E, beta1, n4, n6, dim4, dim46, beta1 - dim4, beta1 - dim46, anula, hexH, hexV, so_tours ? "-" : "", so_tours ? (size_t)1 : nF, nT, tenum);

    for (int pass = 0; pass < 2; pass++) {
        if (pass == 0 && so_tours) continue;
        u128 *S = pass ? T : F; size_t n = pass ? nT : nF; const char *nome = pass ? "tours" : "2fatores";
        /* classe -> contagem, e (H+,V+) é função da classe? */
        typedef struct { u128 c; int hv; } K; K *kk = malloc((n ? n : 1) * sizeof(K));
        for (size_t i = 0; i < n; i++) {
            u128 f = S[i]; int h = 0, w = 0;
            for (int e = 0; e < E; e++) if ((f >> e) & 1) { h ^= (mH >> e) & 1; w ^= (mV >> e) & 1; }
            kk[i].c = canon(f); kk[i].hv = h | (w << 1);
        }
        int cmpK(const void *a, const void *b) { const K *x = a, *y = b; if (x->c != y->c) return x->c < y->c ? -1 : 1; return x->hv - y->hv; }
        qsort(kk, n, sizeof(K), cmpK);
        printf("{\"tab\":\"%dx%d\",\"conj\":\"%s\",\"classes\":[", R, Cc, nome);
        size_t i = 0; int first = 1, ncl = 0, consist = 1; long porhv[4] = {0, 0, 0, 0};
        while (i < n) {
            size_t j = i; while (j < n && kk[j].c == kk[i].c) { if (kk[j].hv != kk[i].hv) consist = 0; j++; }
            printf("%s{\"n\":%zu,\"Hp\":%d,\"Vp\":%d}", first ? "" : ",", j - i, kk[i].hv & 1, kk[i].hv >> 1); first = 0; ncl++;
            for (size_t t = i; t < j; t++) porhv[kk[t].hv]++;
            i = j;
        }
        printf("],\"n_classes\":%d,\"HpVp_constante_na_classe\":%d,\"por_HpVp\":{\"00\":%ld,\"10\":%ld,\"01\":%ld,\"11\":%ld}}\n", ncl, consist, porhv[0], porhv[1], porhv[2], porhv[3]);
        free(kk);
        analisa(nome, S, n, Lmax);
    }
    return 0;
}
