/* gerador_dnc.c — COPIA de ../08_heuristicas/dnc_blocos/c2008/gerador.c (commit HEAD) com UMA mudanca:
 * se a variavel de ambiente TOURS_SAIDA estiver definida, cada tour novo e gravado nesse arquivo
 * (uma linha: a sequencia dos V vertices, v = linha*n + coluna). Nada mais foi alterado.
 *
 * gerador.c — gera K tours fechados distintos do cavalo n×n.
 *
 * Uso: gerador n K seed timeout_s modo [tam] [poda]
 *   modo = bt   backtracking direto com MRV sobre o tabuleiro todo
 *                (baseline: mesmo algoritmo do core, parando em K tours)
 *   modo = dnc  um bloco por vez em ordem serpentina, blocos de lados `tam`
 *                (ex.: "6,4"). Checkpoint por bloco = posição na trilha de
 *                desfazer. Bloco travado: reinicia só ele com orçamento
 *                dobrado e ordem de valores aleatória; depois de 4 falhas
 *                (ou se o bloco esgotar), recua. A distância do recuo dobra
 *                a cada recuo causado pelo mesmo bloco (1, 2, 4, ... blocos)
 *                e volta a 1 quando ele fecha: sem isso a busca entra em
 *                livelock (j esgota, j-1 refaz sem falhar, j esgota de novo).
 *   poda       liga o teste de 2-conexidade (motor.h)
 *
 * Saída (uma linha): tours, nós, tempo, tempo até o 1º, timeout, reinícios.
 */
#include "motor.h"

#define ORC_BASE 2000
#define FALHAS_RECUAR 4

static double prazo;
static int estourou_prazo = 0;
static long long nos = 0;

/* ---- tours distintos: hash 64-bit da sequência canônica ---- */
static unsigned long long *hs; static long hcap, hn;
static int *seq, *nb;

static unsigned long long hash_tour(void) {
    /* vizinhos ativos de cada vértice */
    for (int v = 0; v < V; v++) nb[2 * v] = nb[2 * v + 1] = -1;
    for (int e = 0; e < E; e++) if (fixd[e] == ACTIVE) {
        int u = eu[e], w = ew[e];
        nb[2 * u + (nb[2 * u] >= 0)] = w;
        nb[2 * w + (nb[2 * w] >= 0)] = u;
    }
    int a = nb[0], b = nb[1];
    int prev = 0, cur = a < b ? a : b;
    unsigned long long h = 1469598103934665603ULL;
    for (int i = 1; i < V; i++) {
        seq[i] = cur;
        h = (h ^ (unsigned long long)cur) * 1099511628211ULL;
        int n0 = nb[2 * cur], n1 = nb[2 * cur + 1];
        int nx = n0 != prev ? n0 : n1;
        prev = cur; cur = nx;
    }
    return h | 1ULL;
}

static FILE *saida_tours = NULL;
static int registrar(void) {
    unsigned long long h = hash_tour();
    long i = (long)(h & (hcap - 1));
    while (hs[i]) { if (hs[i] == h) return 0; i = (i + 1) & (hcap - 1); }
    hs[i] = h; hn++;
    if (saida_tours) {   /* hash_tour preencheu seq[1..V-1] a partir do vertice 0 */
        fprintf(saida_tours, "0");
        for (int k = 1; k < V; k++) fprintf(saida_tours, " %d", seq[k]);
        fprintf(saida_tours, "\n"); fflush(saida_tours);
    }
    return 1;
}

/* ---- baseline: backtracking direto ---- */
static long K;
static long tours = 0;
static double t_primeiro = -1, t0g;

static int bt(void) {
    if ((++nos & 4095) == 0 && agora() > prazo) { estourou_prazo = 1; return 1; }
    int fv;
    int e = escolher(NULL, 0, &fv);
    if (e < 0) {
        if (completo() && registrar()) {
            tours++;
            if (t_primeiro < 0) t_primeiro = agora() - t0g;
        }
        return tours >= K;
    }
    for (int k = 0; k < 2; k++) {
        int val = k ? 1 - fv : fv;
        long a = ntr, b = ntrb;
        int r = passo(e, val);
        if (r == 1) { if (bt()) { desfazer(a, b); return 1; } }
        else if (r == 2 && registrar()) {
            tours++;
            if (t_primeiro < 0) t_primeiro = agora() - t0g;
            if (tours >= K) { desfazer(a, b); return 1; }
        }
        desfazer(a, b);
    }
    return 0;
}

/* ---- DnC por blocos ---- */
static int nb_blocos;
static int **bv; static int *bn;

static int resolver(int j, long orc, long *cont, int explorar) {
    if (++*cont > orc) return -1;
    if ((++nos & 4095) == 0 && agora() > prazo) { estourou_prazo = 1; return -1; }
    int fv;
    int e = escolher(bv[j], bn[j], &fv);
    if (e < 0) {
        for (int i = 0; i < bn[j]; i++) if (deg[bv[j][i]] != 2) return 0;
        return 1;
    }
    if (explorar && (xs() & 1)) fv = 1 - fv;
    for (int k = 0; k < 2; k++) {
        int val = k ? 1 - fv : fv;
        long a = ntr, b = ntrb;
        int r = passo(e, val);
        if (r == 2) return 1;
        if (r == 1) {
            int s = resolver(j, orc, cont, explorar);
            if (s == 1) return 1;
            if (s == -1) { desfazer(a, b); return -1; }
        }
        desfazer(a, b);
    }
    return 0;
}

static int lados(int n, const int *tam, int nt, int *out) {
    /* melhor[x] = partição de x preferindo o maior lado */
    int *de = malloc(sizeof(int) * (n + 1));
    for (int x = 0; x <= n; x++) de[x] = -1;
    de[0] = 0;
    for (int x = 1; x <= n; x++)
        for (int i = 0; i < nt; i++)
            if (x - tam[i] >= 0 && de[x - tam[i]] >= 0) { de[x] = tam[i]; break; }
    if (de[n] < 0) { free(de); return 0; }
    int k = 0;
    for (int x = n; x > 0; x -= de[x]) out[k++] = de[x];
    /* ordem decrescente */
    for (int i = 0; i < k; i++) for (int j2 = i + 1; j2 < k; j2++)
        if (out[j2] > out[i]) { int t = out[i]; out[i] = out[j2]; out[j2] = t; }
    free(de);
    return k;
}

int main(int argc, char **argv) {
    if (argc < 6) {
        fprintf(stderr, "uso: %s n K seed timeout bt|dnc [tam] [poda]\n", argv[0]);
        return 1;
    }
    int n = atoi(argv[1]);
    K = atol(argv[2]);
    rs ^= (unsigned long long)atoll(argv[3]) * 0x9E3779B97F4A7C15ULL;
    for (int i = 0; i < 8; i++) xs();
    double timeout = atof(argv[4]);
    int dnc = strcmp(argv[5], "dnc") == 0;
    int tam[8] = {6, 4}, nt = 2;
    for (int i = 6; i < argc; i++) {
        if (strcmp(argv[i], "poda") == 0) usar_poda = 1;
        else {
            nt = 0;
            char *s = argv[i];
            while (*s && nt < 8) { tam[nt++] = (int)strtol(s, &s, 10); if (*s == ',') s++; }
            for (int a = 0; a < nt; a++) for (int b = a + 1; b < nt; b++)
                if (tam[b] > tam[a]) { int t = tam[a]; tam[a] = tam[b]; tam[b] = t; }
        }
    }
    montar(n, n);
    if (getenv("TOURS_SAIDA")) saida_tours = fopen(getenv("TOURS_SAIDA"), "a");
    hcap = 1; while (hcap < 4 * K + 16) hcap <<= 1;
    hs = calloc(hcap, sizeof(unsigned long long));
    seq = malloc(sizeof(int) * V); nb = malloc(sizeof(int) * 2 * V);

    t0g = agora();
    prazo = t0g + timeout;
    long reinicios = 0, recuos = 0;
    int r0 = inicial();
    if (r0 == 0) { printf("tours=0 inviavel\n"); return 0; }

    if (!dnc) {
        bt();
    } else {
        int ls[64];
        int k1 = lados(n, tam, nt, ls);
        if (!k1) { printf("erro: %d nao se parte nos lados dados\n", n); return 1; }
        nb_blocos = k1 * k1;
        bv = malloc(sizeof(int *) * nb_blocos); bn = calloc(nb_blocos, sizeof(int));
        int ini[64]; ini[0] = 0;
        for (int i = 1; i < k1; i++) ini[i] = ini[i - 1] + ls[i - 1];
        int jb = 0;
        for (int bi = 0; bi < k1; bi++)
            for (int bj0 = 0; bj0 < k1; bj0++) {
                int bj = (bi % 2) ? k1 - 1 - bj0 : bj0;   /* serpentina */
                bv[jb] = malloc(sizeof(int) * ls[bi] * ls[bj]);
                for (int r = ini[bi]; r < ini[bi] + ls[bi]; r++)
                    for (int c = ini[bj]; c < ini[bj] + ls[bj]; c++)
                        bv[jb][bn[jb]++] = r * n + c;
                jb++;
            }
        long *ck_a = malloc(sizeof(long) * (nb_blocos + 1));
        long *ck_b = malloc(sizeof(long) * (nb_blocos + 1));
        long *orc = malloc(sizeof(long) * nb_blocos);
        int *falhas = calloc(nb_blocos, sizeof(int));
        int *expl = calloc(nb_blocos, sizeof(int));
        int *salto = malloc(sizeof(int) * nb_blocos);
        for (int i = 0; i < nb_blocos; i++) salto[i] = 1;
        for (int i = 0; i < nb_blocos; i++) orc[i] = ORC_BASE;
        int j = 0;
        ck_a[0] = ntr; ck_b[0] = ntrb;
        if (r0 == 2) { registrar(); tours = 1; }
        while (tours < K && !estourou_prazo) {
            if (agora() > prazo) { estourou_prazo = 1; break; }
            long cont = 0;
            int ok = resolver(j, orc[j], &cont, expl[j]);
            if (estourou_prazo) break;
            if (ok == 1) {
                orc[j] = ORC_BASE; falhas[j] = 0; salto[j] = 1;
                if (completo()) {
                    if (registrar()) {
                        tours++;
                        if (t_primeiro < 0) t_primeiro = agora() - t0g;
                    }
                    int jr = (int)(xs() % (unsigned long long)(j + 1));
                    for (int i = jr; i < nb_blocos; i++) expl[i] = 1;
                    j = jr;
                    desfazer(ck_a[j], ck_b[j]);
                    continue;
                }
                if (j < nb_blocos - 1) {
                    j++;
                    ck_a[j] = ntr; ck_b[j] = ntrb;
                    continue;
                }
                ok = 0;   /* último bloco sem tour completo: não deveria ocorrer */
            }
            desfazer(ck_a[j], ck_b[j]);
            expl[j] = 1; reinicios++;
            falhas[j]++; orc[j] *= 2;
            if (ok == 0 || falhas[j] >= FALHAS_RECUAR) {
                falhas[j] = 0; orc[j] = ORC_BASE;
                if (j > 0) {
                    int volta = salto[j];
                    salto[j] = salto[j] * 2 > nb_blocos ? nb_blocos : salto[j] * 2;
                    recuos++;
                    j = j - volta < 0 ? 0 : j - volta;
                    for (int i = j; i < nb_blocos; i++) expl[i] = 1;
                    desfazer(ck_a[j], ck_b[j]);
                }
            }
        }
    }
    double dt = agora() - t0g;
    printf("n=%d modo=%s%s tours=%ld nos=%lld t=%.6f t_primeiro=%.6f timeout=%d "
           "reinicios=%ld recuos=%ld podas=%lld\n",
           n, dnc ? "dnc" : "bt", usar_poda ? "+poda" : "", tours, nos, dt,
           t_primeiro, estourou_prazo, reinicios, recuos, podas);
    return 0;
}
