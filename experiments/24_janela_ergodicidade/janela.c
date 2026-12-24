/* janela.c -- B1: janela com borda fixa, enumeracao exata dos estados e componentes do grafo de flips.
 *
 * Dado um passeio T do R x C e uma janela W = k x l com canto (r0, c0):
 *   exterior  = arestas de T que NAO tem as duas pontas em W (fixas);
 *   estados   = todos os conjuntos S de arestas internas a W (as duas pontas em W) tais que
 *               exterior + S e um ciclo hamiltoniano do R x C;
 *   movimentos= ciclos de 4 e 6 do grafo do cavalo com todos os vertices em W, S -> S xor Z,
 *               quando o resultado ainda e estado (equivale a: exterior + S xor Z e passeio).
 * A enumeracao e por backtracking com graus prescritos (2 - grau exterior) e um vetor "parceiro" das
 * pontas de caminho: o exterior entra so pelo pareamento das suas pontas em W. Fechar um ciclo so e
 * permitido na ultima aresta.
 *
 * Uso: janela R C r0 c0 k l arquivo_tours [max_casos] [saida_pares]
 *   arquivo_tours: uma linha por passeio (sequencia dos R*C vertices, v = linha*C + coluna).
 * Saida (stdout), uma linha por passeio:
 *   caso nest ncomp npar_int maiores_comps... | desc_mesmo_par desc_par_dif
 *   (nest = no de estados; npar_int = no de pareamentos internos distintos; desc_* = no de pares
 *    nao ordenados de estados em componentes distintas, separados por mesmo pareamento ou nao)
 * saida_pares (opcional): para cada caso desconexo e cada componente que nao e a maior, uma linha
 *   "caso comp tam ham nA a1 .. nB b1 .." com S de um estado da componente e S do estado mais proximo
 *   (Hamming) na maior componente, como ids globais de aresta. Material do B2.
 */
#include "cavalo.h"

typedef unsigned __int128 u128;
static unsigned char inW[1024];
static int li[4096], nint, gl[128];          /* aresta global -> local e volta */
static int ord[256], nW, pos[1024];
static int deg[1024], par[1024], extdeg[1024];
static int fw[256][8], nfw[256];             /* arestas locais para vertices posteriores */
static int need_total, added;
static u128 cur;
static u128 *est; static long nest, capest;
static long limite_estados = 2000000;
static int estourou;

static void grava(void) {
    if (nest == capest) { capest = capest ? 2 * capest : 1024; est = realloc(est, sizeof(u128) * capest); }
    if (nest >= limite_estados) { estourou = 1; return; }
    est[nest++] = cur;
}

static void rec(int i);
/* escolhe 'falta' arestas de fw[i] a partir do indice j */
static void escolhe(int i, int j, int falta) {
    if (estourou) return;
    if (falta == 0) { rec(i + 1); return; }
    for (int t = j; t < nfw[i]; t++) {
        int le = fw[i][t], e = gl[le], u = eu_[e], w = ew_[e];
        if (deg[u] >= 2 || deg[w] >= 2) continue;
        int pu = deg[u] ? par[u] : u, pw = deg[w] ? par[w] : w;
        int fecha = (pu == w);
        if (fecha && added + 1 != need_total) continue;
        int spu = par[pu], spw = par[pw];
        deg[u]++; deg[w]++; added++; cur |= (u128)1 << le;
        if (!fecha) { par[pu] = pw; par[pw] = pu; }
        escolhe(i, t + 1, falta - 1);
        if (!fecha) { par[pu] = spu; par[pw] = spw; }
        deg[u]--; deg[w]--; added--; cur &= ~((u128)1 << le);
    }
}
static void rec(int i) {
    if (estourou) return;
    if (i == nW) { if (added == need_total) grava(); return; }
    int v = ord[i]; int falta = 2 - deg[v];
    if (falta < 0) return;
    if (falta > nfw[i]) return;
    escolhe(i, 0, falta);
}

/* hash de u128 -> indice */
static long *hk; static long hcap;
static size_t hh(u128 x) { uint64_t a = (uint64_t)x, b = (uint64_t)(x >> 64);
    uint64_t h = a * 0x9E3779B97F4A7C15ULL ^ (b + 0x632BE59BD9B4E019ULL) * 0xC2B2AE3D27D4EB4FULL; h ^= h >> 31; return h; }
static void hmonta(void) { hcap = 16; while (hcap < 2 * nest + 2) hcap <<= 1; hk = realloc(hk, sizeof(long) * hcap);
    for (long i = 0; i < hcap; i++) hk[i] = -1;
    for (long s = 0; s < nest; s++) { size_t i = hh(est[s]) & (hcap - 1); while (hk[i] >= 0) i = (i + 1) & (hcap - 1); hk[i] = s; } }
static long hbusca(u128 x) { size_t i = hh(x) & (hcap - 1); while (hk[i] >= 0) { if (est[hk[i]] == x) return hk[i]; i = (i + 1) & (hcap - 1); } return -1; }
static long *uf;
static long acha(long x) { while (uf[x] != x) { uf[x] = uf[uf[x]]; x = uf[x]; } return x; }

static int pc128(u128 x) { return __builtin_popcountll((uint64_t)x) + __builtin_popcountll((uint64_t)(x >> 64)); }

/* pareamento interno: para cada ponta b (grau exterior 1), a outra ponta do caminho interno */
static uint64_t pareamento(u128 s) {
    static int nbi[1024][2];
    for (int i = 0; i < nW; i++) { int v = ord[i]; nbi[v][0] = nbi[v][1] = -1; }
    for (int le = 0; le < nint; le++) if ((s >> le) & 1) { int e = gl[le], u = eu_[e], w = ew_[e];
        nbi[u][nbi[u][0] >= 0] = w; nbi[w][nbi[w][0] >= 0] = u; }
    uint64_t h = 1469598103934665603ULL;
    for (int i = 0; i < nW; i++) { int v = ord[i]; if (extdeg[v] != 1) continue;
        int prev = v, c = nbi[v][0];
        if (c < 0) { h = (h ^ 0xFFFF) * 1099511628211ULL; continue; }   /* nao ocorre */
        while (extdeg[c] != 1) { int nx = nbi[c][0] != prev ? nbi[c][0] : nbi[c][1]; prev = c; c = nx; }
        h = (h ^ (uint64_t)(v * 4096 + c)) * 1099511628211ULL; }
    return h;
}

int main(int argc, char **argv) {
    if (argc < 8) { fprintf(stderr, "uso: janela R C r0 c0 k l tours [max] [saida_pares]\n"); return 1; }
    int R = atoi(argv[1]), C = atoi(argv[2]), r0 = atoi(argv[3]), c0 = atoi(argv[4]), k = atoi(argv[5]), l = atoi(argv[6]);
    long maxc = argc > 8 ? atol(argv[8]) : 1000000000L;
    FILE *SP = argc > 9 ? fopen(argv[9], "a") : NULL;
    monta_grafo(R, C);
    memset(inW, 0, sizeof(inW)); nW = 0;
    for (int r = r0; r < r0 + k; r++) for (int c = c0; c < c0 + l; c++) { int v = r * C + c; inW[v] = 1; pos[v] = nW; ord[nW++] = v; }
    nint = 0;
    for (int e = 0; e < E_; e++) { li[e] = -1; if (inW[eu_[e]] && inW[ew_[e]]) { if (nint >= 128) { fprintf(stderr, "janela grande demais\n"); return 1; } li[e] = nint; gl[nint++] = e; } }
    for (int i = 0; i < nW; i++) nfw[i] = 0;
    for (int le = 0; le < nint; le++) { int e = gl[le], u = eu_[e], w = ew_[e]; int a = pos[u] < pos[w] ? pos[u] : pos[w]; fw[a][nfw[a]++] = le; }
    lista_ciclos(inW);
    int ncw = ncic; u128 *m1 = malloc(sizeof(u128) * ncw), *m2 = malloc(sizeof(u128) * ncw);
    for (int z = 0; z < ncw; z++) { m1[z] = m2[z] = 0; for (int i = 0; i < 2 * cic[z].k; i++) { u128 b = (u128)1 << li[cic[z].ed[i]]; if (i & 1) m2[z] |= b; else m1[z] |= b; } }
    fprintf(stderr, "janela %dx%d em (%d,%d) de %dx%d: %d arestas internas, %d ciclos\n", k, l, r0, c0, R, C, nint, ncw);
    FILE *F = fopen(argv[7], "r"); int *seq = malloc(sizeof(int) * V_); Passeio *T = malloc(sizeof(Passeio));
    long caso = 0; double t0 = agora();
    while (caso < maxc && le_seq(F, seq)) {
        if (!de_sequencia(T, seq) || !eh_hamiltoniano(T)) { fprintf(stderr, "passeio invalido no caso %ld\n", caso); return 1; }
        /* graus exteriores e parceiros */
        need_total = 0; added = 0; cur = 0; nest = 0; estourou = 0;
        for (int i = 0; i < nW; i++) { int v = ord[i], d = 0;
            for (int j = 0; j < 2; j++) { int w = T->nb[2 * v + j]; if (!inW[w]) d++; else if (li[aresta(v, w)] < 0) d++; }
            extdeg[v] = d; deg[v] = d; par[v] = v; need_total += 2 - d; }
        need_total /= 2;
        for (int i = 0; i < nW; i++) { int v = ord[i]; if (extdeg[v] != 1) continue;
            int w0 = -1; for (int j = 0; j < 2; j++) { int w = T->nb[2 * v + j]; if (!(inW[w] && li[aresta(v, w)] >= 0)) w0 = w; }
            int prev = v, c = w0;
            while (!(inW[c] && extdeg[c] == 1)) { int nx = T->nb[2 * c] != prev ? T->nb[2 * c] : T->nb[2 * c + 1]; prev = c; c = nx; }
            par[v] = c; }
        if (need_total == 0) { grava(); } else rec(0);
        if (estourou) { printf("%ld ESTOUROU %ld\n", caso, nest); caso++; continue; }
        /* confere: o S do proprio T esta entre os estados */
        u128 sT = 0; for (int le = 0; le < nint; le++) if (TEM(T, gl[le])) sT |= (u128)1 << le;
        hmonta();
        if (hbusca(sT) < 0) { fprintf(stderr, "ERRO: estado do proprio T ausente no caso %ld\n", caso); return 1; }
        uf = realloc(uf, sizeof(long) * (nest + 1));
        for (long s = 0; s < nest; s++) uf[s] = s;
        for (long s = 0; s < nest; s++) for (int z = 0; z < ncw; z++) {
            u128 x = est[s], y;
            if ((x & m1[z]) == m1[z] && (x & m2[z]) == 0) y = x ^ m1[z] ^ m2[z];
            else if ((x & m2[z]) == m2[z] && (x & m1[z]) == 0) y = x ^ m1[z] ^ m2[z];
            else continue;
            long t = hbusca(y); if (t >= 0) { long a = acha(s), b = acha(t); if (a != b) uf[a] = b; }
        }
        /* componentes, tamanhos e pareamentos */
        long *tam = calloc(nest, sizeof(long)); long ncomp = 0;
        for (long s = 0; s < nest; s++) { if (tam[acha(s)]++ == 0) ncomp++; }
        uint64_t *ph = malloc(sizeof(uint64_t) * nest); for (long s = 0; s < nest; s++) ph[s] = pareamento(est[s]);
        /* pares desconexos com mesmo pareamento: soma sobre pareamentos de (n^2 - soma n_c^2)/2 */
        /* ordena indices por (pareamento, componente) */
        long *ix = malloc(sizeof(long) * nest); for (long s = 0; s < nest; s++) ix[s] = s;
        /* insertion-sort basta? nest pode ser grande: usa qsort com globais */
        static uint64_t *Gph; static long *Guf; Gph = ph; Guf = uf;
        int cmp(const void *a, const void *b) { long x = *(const long *)a, y = *(const long *)b;
            if (Gph[x] != Gph[y]) return Gph[x] < Gph[y] ? -1 : 1; long cx = acha(x), cy = acha(y); return cx < cy ? -1 : cx > cy; }
        qsort(ix, nest, sizeof(long), cmp);
        long double mesmo = 0; long npar = 0;
        for (long a = 0; a < nest;) { long b = a; long double sq = 0;
            while (b < nest && ph[ix[b]] == ph[ix[a]]) { long c = b; while (c < nest && ph[ix[c]] == ph[ix[b]] && acha(ix[c]) == acha(ix[b])) c++; sq += (long double)(c - b) * (c - b); b = c; }
            long double n = b - a; mesmo += (n * n - sq) / 2; npar++; a = b; }
        long double tot = 0, sqc = 0; for (long s = 0; s < nest; s++) if (tam[s]) sqc += (long double)tam[s] * tam[s];
        tot = ((long double)nest * nest - sqc) / 2;
        /* maiores componentes */
        long *ts = malloc(sizeof(long) * (ncomp + 1)); long nt = 0; long maior = -1;
        for (long s = 0; s < nest; s++) if (tam[s]) { ts[nt++] = tam[s]; if (maior < 0 || tam[s] > tam[maior]) maior = s; }
        int cmpd(const void *a, const void *b) { long x = *(const long *)a, y = *(const long *)b; return x < y ? 1 : x > y ? -1 : 0; }
        qsort(ts, nt, sizeof(long), cmpd);
        printf("%ld %ld %ld %ld", caso, nest, ncomp, npar);
        for (long i = 0; i < nt && i < 6; i++) printf(" %ld", ts[i]);
        printf(" | %.0Lf %.0Lf\n", mesmo, tot - mesmo);
        if (SP && ncomp > 1) {
            for (long c = 0; c < nest; c++) if (tam[c] && c != maior) {
                long best = -1, bs = -1, bt = -1;
                for (long s = 0; s < nest; s++) if (acha(s) == c)
                    for (long t = 0; t < nest; t++) if (acha(t) == maior) { int h = pc128(est[s] ^ est[t]); if (best < 0 || h < best) { best = h; bs = s; bt = t; } }
                fprintf(SP, "%ld %ld %ld %ld %d", caso, c, tam[c], best, pc128(est[bs]));
                for (int le = 0; le < nint; le++) if ((est[bs] >> le) & 1) fprintf(SP, " %d", gl[le]);
                fprintf(SP, " %d", pc128(est[bt]));
                for (int le = 0; le < nint; le++) if ((est[bt] >> le) & 1) fprintf(SP, " %d", gl[le]);
                fprintf(SP, " %d\n", ph[bs] == ph[bt]);
            }
            fflush(SP);
        }
        free(tam); free(ph); free(ix); free(ts);
        caso++;
    }
    fprintf(stderr, "%ld casos em %.1fs\n", caso, agora() - t0);
    return 0;
}
