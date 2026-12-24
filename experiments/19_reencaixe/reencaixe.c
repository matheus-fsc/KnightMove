// reencaixe.c -- cadeia de "reencaixe" (Gibbs por bloco / heat bath) sobre tours fechados do
// cavalo numa faixa R x L.
//
// Movimento: sorteia a uniforme em [0, L-c]; a janela W = colunas [a, a+c). Toda aresta com
// pelo menos uma ponta em W e' livre; as demais (fora de W) ficam congeladas. Entre todos os
// preenchimentos das arestas livres que, junto com as congeladas, dao UM ciclo hamiltoniano,
// sorteia um uniformemente (matriz de transferencia local: conta de tras para frente, sorteia
// para frente). A janela e' sorteada independentemente do estado, e cada bloco e' uma projecao
// sobre a uniforme condicionada, logo a uniforme sobre os tours e' estacionaria (e a cadeia e'
// reversivel).
//
// A logica de estado e transicao (dec/enc/transicao/desloca) e' copiada de
// ../15_amostrador_exato/amostrador.c (que por sua vez vem de tmE.c):
//   estado = 3R casas das colunas j-2, j-1, j; 4 bits por casa:
//     0 = grau 0, 1 = grau 2, 2+k = grau 1, ponta do caminho k (canonico); bit 127 = ciclo fechado.
// Condicoes de contorno (novas aqui):
//   * esquerda: estado inicial na fronteira da coluna a = graus das casas das colunas a-2, a-1
//     pelas arestas congeladas com as duas pontas < a, e o pareamento das pontas dos caminhos
//     congelados da esquerda (achado andando pelo tour);
//   * arestas forcadas: as da coluna a+c para a+c+1 (as duas pontas fora de W) entram com o valor
//     atual;
//   * direita: na fronteira final J = min(a+c+2, L) (colunas J-2, J-1), cada casa precisa de
//     grau_estado + grau_direita = 2, e o pareamento do estado alternado com o pareamento dos
//     caminhos congelados da direita tem de formar UM ciclo (se J = L, o estado final e' o fechado).
//
// uso:
//   reencaixe R L c movimentos a_cada semente arq_inicial arq_saida [VERIFICA=1]
//     arq_inicial: uma linha em hexadecimal no formato do amostrador.c (bit i = decisao i)
//     arq_saida: binario; a cada a_cada movimentos grava o tour (W palavras uint64, bit i = decisao i)
//   reencaixe R L c 0 ...: so imprime a tabela bit -> aresta em arq_saida (texto)
// variaveis de ambiente: VERIFICA=1 confere o ciclo hamiltoniano depois de cada movimento.
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
#include <time.h>

typedef unsigned __int128 u128;
static const u128 VAZIO = ~(u128)0;

static int R, L, NV, ne, ea[64], eb[64], fin[64];
static int capv[32];   // capacidade de grau por casa do estado (2, ou 2 - grau_direita nas casas da fronteira final)

static double agora(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec + 1e-9 * t.tv_nsec; }
static void *xmalloc(size_t n) { void *p = malloc(n ? n : 1); if (!p) { fprintf(stderr, "sem memoria (%zu bytes)\n", n); exit(1); } return p; }

// ---------------- estados (copiado de amostrador.c / tmE.c) ----------------
static void dec(u128 k, int *c, int *f) { for (int i = 0; i < NV; i++) c[i] = (int)((k >> (4 * i)) & 15); *f = (int)(k >> 127); }
static u128 enc(int *c, int nv, int f) {
    int mp[32]; for (int i = 0; i < 32; i++) mp[i] = -1; int nx = 0; u128 k = 0;
    for (int i = 0; i < nv; i++) { int v = c[i];
        if (v >= 2) { int l = v - 2; if (mp[l] < 0) mp[l] = nx++; v = 2 + mp[l]; }
        k |= (u128)v << (4 * i); }
    if (f) k |= (u128)1 << 127; return k; }
static int transicao(u128 k, int e, u128 *ko, u128 *ki) {
    int c[32], f, r = 0; dec(k, c, &f); int a = ea[e], b = eb[e], fe = fin[e];
    if (fe < 0 || c[fe] == 1) { *ko = k; r |= 1; }
    else if (fe != a) return 0;
    int da = c[a] == 0 ? 0 : c[a] == 1 ? 2 : 1, db = c[b] == 0 ? 0 : c[b] == 1 ? 2 : 1;
    if (f || da == 2 || db == 2) return r;
    if (da + 1 > capv[a] || db + 1 > capv[b]) return r;   // poda pelo contorno da direita (novo)
    if (da == 0 && db == 0) { c[a] = c[b] = 2 + 14; }
    else if (da == 0) { c[a] = c[b]; c[b] = 1; }
    else if (db == 0) { c[b] = c[a]; c[a] = 1; }
    else if (c[a] == c[b]) { f = 1; c[a] = c[b] = 1; }
    else { int old = c[b], nw = c[a]; for (int j = 0; j < NV; j++) if (c[j] == old) c[j] = nw; c[a] = c[b] = 1; }
    if (fe >= 0 && c[fe] != 1) return r;
    *ki = enc(c, NV, f); return r | 2;
}
static int desloca(u128 k, u128 *nk) {
    int c[32], f; dec(k, c, &f);
    for (int j = 0; j < R; j++) if (c[j] != 1) return 0;
    if (f) for (int j = R; j < NV; j++) if (c[j] != 1) return 0;
    *nk = enc(c + R, 2 * R, f); return 1;
}

// ---------------- tabela de espalhamento persistente (carimbo por camada) ----------------
static u128 *hk; static int32_t *hv; static uint32_t *hs; static size_t hcap; static uint32_t carimbo = 0;
static size_t hsh(u128 k) { uint64_t a = (uint64_t)k, b = (uint64_t)(k >> 64);
    uint64_t h = a * 0x9E3779B97F4A7C15ULL ^ (b + 0x632BE59BD9B4E019ULL) * 0xC2B2AE3D27D4EB4FULL;
    h ^= h >> 29; h *= 0xBF58476D1CE4E5B9ULL; h ^= h >> 32; return (size_t)h; }
static void h_ini(size_t cap) { hcap = cap; hk = xmalloc(cap * sizeof(u128)); hv = xmalloc(cap * 4); hs = calloc(cap, 4); carimbo = 0; }

// ---------------- camadas ----------------
static u128 *Pst = NULL; static int32_t *Pch = NULL; static double *Pf = NULL; static size_t Pcap = 0;
static int64_t ini_camada[1024]; static int64_t ncam[1024];
static void garante(size_t n) { if (n <= Pcap) return; size_t c = Pcap ? Pcap : 1 << 16; while (c < n) c *= 2;
    Pst = realloc(Pst, c * sizeof(u128)); Pch = realloc(Pch, c * 2 * 4); Pf = realloc(Pf, c * 8);
    if (!Pst || !Pch || !Pf) { fprintf(stderr, "sem memoria nas camadas\n"); exit(1); } Pcap = c; }
static int64_t ptopo;    // proximo indice livre
// insere k na camada que comeca em base; devolve indice local
static int32_t insere(u128 k, int64_t base) {
    if ((size_t)(ptopo - base) * 2 + 2 >= hcap) { fprintf(stderr, "camada grande demais para a tabela\n"); exit(1); }
    size_t i = hsh(k) & (hcap - 1);
    while (hs[i] == carimbo) { if (hk[i] == k) return hv[i]; i = (i + 1) & (hcap - 1); }
    hs[i] = carimbo; hk[i] = k; garante(ptopo + 1); Pst[ptopo] = k; hv[i] = (int32_t)(ptopo - base); ptopo++; return hv[i];
}

// ---------------- RNG xoshiro256** ----------------
static uint64_t rs[4];
static uint64_t rotl(uint64_t x, int k) { return (x << k) | (x >> (64 - k)); }
static uint64_t rnd(void) { uint64_t r = rotl(rs[1] * 5, 7) * 9, t = rs[1] << 17;
    rs[2] ^= rs[0]; rs[3] ^= rs[1]; rs[1] ^= rs[2]; rs[0] ^= rs[3]; rs[2] ^= t; rs[3] = rotl(rs[3], 45); return r; }
static void semear(uint64_t s) { for (int i = 0; i < 4; i++) { s += 0x9E3779B97F4A7C15ULL; uint64_t z = s;
    z = (z ^ (z >> 30)) * 0xBF58476D1CE4E5B9ULL; z = (z ^ (z >> 27)) * 0x94D049BB133111EBULL; rs[i] = z ^ (z >> 31); } }
static double unif01(void) { return (rnd() >> 11) * 0x1.0p-53; }

// ---------------- tour ----------------
static uint8_t *tb;      // tb[j*ne+t]
static int *nb;          // nb[2*v], v = col*R + row
static int existe(int j, int t) { int ca = ea[t] < R ? j - 2 : j - 1; return ca >= 0 && j < L; }
static void pontas(int j, int t, int *u, int *w) {
    *u = ea[t] < R ? (j - 2) * R + ea[t] : (j - 1) * R + (ea[t] - R); *w = j * R + (eb[t] - 2 * R); }
static void nb_add(int u, int w) { if (nb[2 * u] < 0) nb[2 * u] = w; else nb[2 * u + 1] = w; }
static void reconstroi_nb(int clo, int chi) {   // recalcula nb das casas das colunas [clo, chi]
    if (clo < 0) clo = 0; if (chi > L - 1) chi = L - 1;
    for (int v = clo * R; v < (chi + 1) * R; v++) nb[2 * v] = nb[2 * v + 1] = -1;
    int jmax = chi + 2 < L - 1 ? chi + 2 : L - 1;
    for (int j = clo; j <= jmax; j++) for (int t = 0; t < ne; t++) if (tb[j * ne + t]) {
        int u, w; pontas(j, t, &u, &w);
        if (u / R >= clo && u / R <= chi) nb_add(u, w);
        if (w / R >= clo && w / R <= chi) nb_add(w, u); }
}
static int confere(void) {   // ciclo hamiltoniano?
    int NC = R * L; for (int v = 0; v < NC; v++) if (nb[2 * v] < 0 || nb[2 * v + 1] < 0) return 0;
    int g = 0; for (int i = 0; i < L * ne; i++) g += tb[i]; if (g != NC) return 0;
    int prev = -1, cur = 0, cnt = 0;
    do { int nx = nb[2 * cur] != prev ? nb[2 * cur] : nb[2 * cur + 1]; prev = cur; cur = nx; cnt++; } while (cur != 0 && cnt <= NC);
    return cnt == NC;
}

// ---------------- um movimento de reencaixe ----------------
static int64_t est_tot = 0, mov_tot = 0; static double logcont_tot = 0; static int64_t mudou_tot = 0;
static int degR[32], rpar[32], Jfim; static u128 kfim;
static int compat(u128 k) {
    if (Jfim == L) return k == kfim;
    if (k >> 127) return 0;
    int c[32], f; dec(k, c, &f); int nj = 0, sp[32];
    for (int i = 0; i < 2 * R; i++) { int d = c[i] == 0 ? 0 : c[i] == 1 ? 2 : 1; if (d + degR[i] != 2) return 0; if (d == 1) nj++; sp[i] = -1; }
    if (nj == 0) return 0;
    for (int i = 0; i < 2 * R; i++) if (c[i] >= 2) for (int j = i + 1; j < 2 * R; j++) if (c[j] == c[i]) { sp[i] = j; sp[j] = i; }
    int i0 = -1; for (int i = 0; i < 2 * R; i++) if (c[i] >= 2) { i0 = i; break; }
    int cur = i0, vis = 0;
    do { int p = sp[cur]; if (p < 0) return 0; int q = rpar[p]; if (q < 0) return 0; cur = q; vis += 2; } while (cur != i0 && vis <= 2 * R);
    return vis == nj;
}

static void movimento(int c) {
    int a = (int)(rnd() % (uint64_t)(L - c + 1));
    int J = a + c + 2 < L ? a + c + 2 : L; Jfim = J;
    // --- estado inicial (esquerda) ---
    int cc[32]; for (int i = 0; i < NV; i++) cc[i] = 0;
    int lab = 0;
    for (int i = 0; i < 2 * R; i++) {
        int col = a - 2 + i / R, row = i % R;
        if (col < 0) { cc[i] = 1; continue; }
        int v = col * R + row, d = (nb[2 * v] / R < a) + (nb[2 * v + 1] / R < a);
        if (d == 2) cc[i] = 1; else if (d == 0) cc[i] = 0;
        else if (cc[i] == 0) {   // ponta ainda sem rotulo: anda ate a outra ponta
            int prev = v, cur = nb[2 * v] / R < a ? nb[2 * v] : nb[2 * v + 1];
            for (;;) { int cl = cur / R;
                if (cl < a - 2 || (nb[2 * cur] / R < a && nb[2 * cur + 1] / R < a)) {
                    int nx = nb[2 * cur] != prev ? nb[2 * cur] : nb[2 * cur + 1]; prev = cur; cur = nx; }
                else break; }
            int k = (cur / R - (a - 2)) * R + cur % R;
            cc[i] = cc[k] = 2 + lab++; }
    }
    // --- contorno da direita ---
    for (int i = 0; i < 2 * R; i++) { degR[i] = 0; rpar[i] = -1; }
    if (J < L) {
        for (int i = 0; i < 2 * R; i++) { int v = (J - 2 + i / R) * R + i % R; degR[i] = (nb[2 * v] / R >= J) + (nb[2 * v + 1] / R >= J); }
        for (int i = 0; i < 2 * R; i++) if (degR[i] == 1 && rpar[i] < 0) {
            int v = (J - 2 + i / R) * R + i % R, prev = v, cur = nb[2 * v] / R >= J ? nb[2 * v] : nb[2 * v + 1];
            for (;;) { int cl = cur / R; int k = (cl - (J - 2)) * R + cur % R;
                if (cl >= J || degR[k] == 2) { int nx = nb[2 * cur] != prev ? nb[2 * cur] : nb[2 * cur + 1]; prev = cur; cur = nx; }
                else break; }
            int k = (cur / R - (J - 2)) * R + cur % R; rpar[i] = k; rpar[k] = i; }
    } else { int z[32]; for (int i = 0; i < 2 * R; i++) z[i] = 1; kfim = enc(z, 2 * R, 1); }
    // --- passada para frente ---
    int nst = 0;   // passos: (J-a) colunas x (ne arestas + 1 deslocamento)
    ptopo = 0; garante(1); Pst[0] = enc(cc, 2 * R, 0); ptopo = 1;
    ini_camada[0] = 0; ncam[0] = 1;
    int passo_j[1024], passo_t[1024];
    for (int j = a; j < J; j++) for (int t = 0; t <= ne; t++) {
        int64_t b0 = ini_camada[nst], n0 = ncam[nst], b1 = ptopo; carimbo++;
        if (carimbo == 0) { memset(hs, 0, hcap * 4); carimbo = 1; }
        passo_j[nst] = j; passo_t[nst] = t;
        int forc = -1;
        if (t < ne) { int cl = ea[t] < R ? j - 2 : j - 1;   // aresta livre <=> uma ponta em W
            int livre = (cl >= a && cl < a + c) || (j >= a && j < a + c);
            if (!livre) forc = existe(j, t) ? tb[j * ne + t] : 0; }
        if (t == 0) for (int i = 0; i < NV; i++) { int col = j - 2 + i / R; capv[i] = 2;
            if (J < L && col >= J - 2) capv[i] = 2 - degR[(col - (J - 2)) * R + i % R]; }
        garante(ptopo + 2 * n0 + 2);
        for (int64_t x = 0; x < n0; x++) {
            u128 k = Pst[b0 + x]; int32_t o = -1, in = -1;
            if (t < ne) { u128 ko, ki; int r = transicao(k, t, &ko, &ki);
                if (forc == 0) r &= 1; else if (forc == 1) r &= 2;
                if (r & 1) o = insere(ko, b1); if (r & 2) in = insere(ki, b1); }
            else { u128 nk; if (desloca(k, &nk)) o = insere(nk, b1); }
            Pch[2 * (b0 + x)] = o; Pch[2 * (b0 + x) + 1] = in;
        }
        nst++; ini_camada[nst] = b1; ncam[nst] = ptopo - b1;
    }
    est_tot += ptopo;
    // --- para tras ---
    { int64_t b = ini_camada[nst]; for (int64_t x = 0; x < ncam[nst]; x++) Pf[b + x] = compat(Pst[b + x]); }
    for (int s = nst - 1; s >= 0; s--) { int64_t b = ini_camada[s], b1 = ini_camada[s + 1];
        for (int64_t x = 0; x < ncam[s]; x++) { int32_t o = Pch[2 * (b + x)], in = Pch[2 * (b + x) + 1];
            Pf[b + x] = (o >= 0 ? Pf[b1 + o] : 0) + (in >= 0 ? Pf[b1 + in] : 0); } }
    if (!(Pf[0] >= 1)) { fprintf(stderr, "ERRO: nenhum preenchimento (a=%d c=%d), f=%g\n", a, c, Pf[0]); exit(2); }
    logcont_tot += log(Pf[0]); mov_tot++;
    // --- sorteio para frente ---
    int64_t x = 0; int mudou = 0;
    for (int s = 0; s < nst; s++) { int64_t b = ini_camada[s], b1 = ini_camada[s + 1];
        int32_t o = Pch[2 * (b + x)], in = Pch[2 * (b + x) + 1]; int j = passo_j[s], t = passo_t[s];
        if (t == ne) { x = o; continue; }
        double fo = o >= 0 ? Pf[b1 + o] : 0, fi = in >= 0 ? Pf[b1 + in] : 0;
        int entra = fi > 0 && unif01() * (fo + fi) < fi;
        if (existe(j, t)) { if (tb[j * ne + t] != entra) mudou++; tb[j * ne + t] = (uint8_t)entra; }
        else if (entra) { fprintf(stderr, "ERRO: aresta inexistente escolhida\n"); exit(2); }
        x = entra ? in : o; }
    mudou_tot += mudou;
    reconstroi_nb(a - 2, J - 1);
}

int main(int argc, char **argv) {
    if (argc < 9) { fprintf(stderr, "uso: %s R L c movimentos a_cada semente arq_inicial arq_saida\n", argv[0]); return 1; }
    R = atoi(argv[1]); L = atoi(argv[2]); int c = atoi(argv[3]); int64_t M = atoll(argv[4]); int64_t A = atoll(argv[5]);
    semear(strtoull(argv[6], 0, 10)); const char *fi = argv[7], *fo = argv[8];
    NV = 3 * R;
    for (int rr = 0; rr < R; rr++) for (int r = 0; r < R; r++) if (abs(r - rr) == 1) { ea[ne] = rr; eb[ne] = 2 * R + r; ne++; }
    for (int r = 0; r < R; r++) for (int rr = 0; rr < R; rr++) if (abs(r - rr) == 2) { ea[ne] = R + rr; eb[ne] = 2 * R + r; ne++; }
    for (int e = 0; e < ne; e++) fin[e] = -1;
    for (int v = 0; v < R; v++) { int ult = -1; for (int e = 0; e < ne; e++) if (ea[e] == v) ult = e; if (ult >= 0) fin[ult] = v; }
    int NB = L * ne, W = (NB + 63) / 64;
    if (M == 0) { FILE *F = fopen(fo, "w");
        for (int j = 0; j < L; j++) for (int t = 0; t < ne; t++) if (existe(j, t)) { int u, w; pontas(j, t, &u, &w);
            fprintf(F, "%d %d %d %d %d\n", j * ne + t, u % R, u / R, w % R, w / R); }
        fclose(F); return 0; }
    if (c < 1 || c > L) { fprintf(stderr, "c invalido\n"); return 1; }
    tb = calloc(NB, 1); nb = xmalloc(sizeof(int) * 2 * R * L);
    { FILE *F = fopen(fi, "r"); if (!F) { fprintf(stderr, "sem arquivo inicial\n"); return 1; }
      char *buf = xmalloc(NB + 16); if (!fgets(buf, NB + 16, F)) return 1; fclose(F);
      int nh = 0; while (buf[nh] && buf[nh] != '\n') nh++;
      for (int h = 0; h < nh; h++) { char ch = buf[nh - 1 - h]; int v = ch <= '9' ? ch - '0' : ch - 'a' + 10;
          for (int q = 0; q < 4; q++) if ((v >> q) & 1) { int i = 4 * h + q; if (i < NB) tb[i] = 1; } } free(buf); }
    reconstroi_nb(0, L - 1);
    if (!confere()) { fprintf(stderr, "tour inicial invalido\n"); return 1; }
    h_ini((size_t)1 << 23);
    int verif = getenv("VERIFICA") != NULL;
    FILE *F = fopen(fo, "wb"); uint64_t *w = xmalloc(8 * W);
    double t0 = agora(); int64_t ruins = 0;
    for (int64_t m = 1; m <= M; m++) {
        movimento(c);
        if (verif && !confere()) { ruins++; fprintf(stderr, "movimento %lld deu tour invalido\n", (long long)m); return 3; }
        if (A > 0 && m % A == 0) { memset(w, 0, 8 * W); for (int i = 0; i < NB; i++) if (tb[i]) w[i >> 6] |= 1ULL << (i & 63);
            fwrite(w, 8, W, F); }
    }
    double dt = agora() - t0; fclose(F);
    printf("{\"R\": %d, \"L\": %d, \"c\": %d, \"movimentos\": %lld, \"a_cada\": %lld, \"segundos\": %.4f, \"us_por_movimento\": %.4f, "
           "\"estados_por_movimento\": %.1f, \"log_preenchimentos_medio\": %.4f, \"arestas_trocadas_por_movimento\": %.4f, \"verificado\": %d}\n",
           R, L, c, (long long)M, (long long)A, dt, 1e6 * dt / M, (double)est_tot / mov_tot, logcont_tot / mov_tot, (double)mudou_tot / mov_tot, verif);
    return 0;
}
