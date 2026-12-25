// checador.c: checador inteiro independente da cota por faixas (experimento 26).
//
// Escrito do zero, sem reaproveitar lb.c. Diferencas de projeto em relacao a lb.c:
//   * a coluna nova e processada CASA POR CASA (cada casa nova escolhe de 0 a 2 arestas para tras),
//     e nao aresta por aresta;
//   * o estado guarda, para cada casa de grau 1, o INDICE DA OUTRA PONTA do seu caminho ("mate"),
//     e nao rotulos de caminho;
//   * pesos inteiros u128 com teste de estouro em toda soma e todo produto; nenhum ponto flutuante
//     entra na conferencia (so aparece em linhas de relatorio marcadas "informativo");
//   * a entrada e processada em blocos, entao a memoria fica no tamanho do vetor, nao do meio da coluna.
//
// Janela no meio de uma coluna: 3R casas, indice = deslocamento*R + linha, com deslocamento
// 0 = coluna c-1, 1 = coluna c, 2 = coluna c+1 (a nova). Estado de fronteira (entre colunas): 2R casas
// (colunas c, c+1 depois do deslocamento). Valor da casa: LIVRE (grau 0), CHEIO (grau 2) ou o indice
// da outra ponta (grau 1). Empacotamento: 5 bits por casa (0 livre, 1 cheio, 2+indice); bit 127 marca
// "fechou o ciclo" (so no modo de contagem).
//
// Arquivos do lb (lbx.c): estado u128 em 4 bits por casa, casas 0..R-1 = coluna mais velha,
// R..2R-1 = coluna mais nova; 0 = grau 0, 1 = grau 2, 2+k = ponta do caminho k (rotulos canonicos
// por ordem de aparicao). O checador converte na leitura e confere a conversao de volta.
//
// Modos:
//   checador conta R Lmax
//       N(R x L) exato para L = 1..Lmax (para validar a dinamica contra contagens conhecidas).
//   checador verifica R cert.bin s1.bin|nenhum P Q [falhas.txt]
//       cert.bin: u64 n, depois n x (u64 lo, u64 hi, u64 peso) com peso inteiro > 0 (o vetor x de S).
//       Calcula z = ((x T) restrito a S1) T restrito a S, em inteiros, e confere Q*z(s) >= P*x(s)
//       para todo s em S. Restringir so diminui z, entao a conferencia continua valida.
//   checador alcanca R cert.bin a
//       BFS sem pesos a partir do estado inicial, a colunas, sem restricao; confere S contido na camada a.
//   checador alcanca_semente R cert.bin s1.bin|nenhum hi_hex lo_hex Jmax
//       Camada inicial = {semente}; itera camada <- ((camada T) cap S1) T cap S e para quando cobre S.
//   checador passeio R cert.bin a Bmax semente_aleatoria tentativas
//       Busca um passeio fechado explicito de R x (a+b) cujo prefixo de a colunas termina num estado de S.
//       Imprime as arestas; o script confere_passeio.py confere tudo de novo, de forma independente.
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <time.h>

typedef unsigned __int128 u128;
typedef uint64_t u64;

#define LIVRE (-1)
#define CHEIO (-2)
#define BIT_FECHOU (((u128)1) << 127)

static int R;

static void morre(const char *m) { fprintf(stderr, "ERRO: %s\n", m); exit(2); }
static u128 soma(u128 a, u128 b) { u128 r; if (__builtin_add_overflow(a, b, &r)) morre("estouro em soma u128"); return r; }
static u128 mult(u128 a, u128 b) { u128 r; if (__builtin_mul_overflow(a, b, &r)) morre("estouro em produto u128"); return r; }
static double seg(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec + 1e-9 * t.tv_nsec; }

static void imprime_u128(FILE *f, u128 x) {
    char b[50]; int i = 49; b[i] = 0;
    if (x == 0) { fputs("0", f); return; }
    while (x) { b[--i] = (char)('0' + (int)(x % 10)); x /= 10; }
    fputs(b + i, f);
}

// ---------------- empacotamento proprio ----------------
static u128 empacota(const signed char *m, int n) {
    u128 k = 0;
    for (int i = n - 1; i >= 0; i--) {
        int c = m[i] == LIVRE ? 0 : m[i] == CHEIO ? 1 : m[i] + 2;
        k = (k << 5) | (u128)c;
    }
    return k;
}
static void desempacota(u128 k, signed char *m, int n) {
    for (int i = 0; i < n; i++) { int c = (int)(k & 31); k >>= 5; m[i] = c == 0 ? LIVRE : c == 1 ? CHEIO : (signed char)(c - 2); }
}

// ---------------- conversao do formato do lb ----------------
static int de_lb(u128 lk, signed char *m) {
    int pos[16][2], cnt[16] = {0};
    if (R * 8 < 128 && (lk >> (8 * R)) != 0) return 0;
    for (int i = 0; i < 2 * R; i++) {
        int c = (int)((lk >> (4 * i)) & 15);
        if (c == 0) m[i] = LIVRE; else if (c == 1) m[i] = CHEIO;
        else { int l = c - 2; if (cnt[l] >= 2) return 0; pos[l][cnt[l]++] = i; }
    }
    for (int l = 0; l < 16; l++) {
        if (cnt[l] == 1) return 0;
        if (cnt[l] == 2) { m[pos[l][0]] = (signed char)pos[l][1]; m[pos[l][1]] = (signed char)pos[l][0]; }
    }
    return 1;
}
static u128 para_lb(const signed char *m) {
    int rot[32]; int nx = 0; u128 k = 0;
    for (int i = 0; i < 2 * R; i++) {
        int c;
        if (m[i] == LIVRE) c = 0; else if (m[i] == CHEIO) c = 1;
        else { int p = m[i]; if (p > i) { rot[i] = nx++; c = 2 + rot[i]; } else c = 2 + rot[p]; }
        k |= (u128)c << (4 * i);
    }
    return k;
}

// ---------------- tabela hash propria (enderecamento aberto) ----------------
typedef struct { u128 *k; u128 *v; size_t cap, n; } Tab;
static const u128 VAZ = ~(u128)0;
static u64 espalha(u128 k) {
    u64 a = (u64)k, b = (u64)(k >> 64);
    u64 h = a ^ (b * 0xff51afd7ed558ccdULL + 0x9e3779b97f4a7c15ULL);
    h ^= h >> 33; h *= 0xc4ceb9fe1a85ec53ULL; h ^= h >> 33; h += b ^ (b >> 31);
    h *= 0xff51afd7ed558ccdULL; h ^= h >> 29;
    return h;
}
static size_t pot2(size_t n) { size_t c = 64; while (c < n) c <<= 1; return c; }
static void tab_ini(Tab *t, size_t cap) {
    t->cap = pot2(cap); t->n = 0;
    t->k = malloc(t->cap * sizeof(u128)); t->v = malloc(t->cap * sizeof(u128));
    if (!t->k || !t->v) morre("sem memoria");
    for (size_t i = 0; i < t->cap; i++) t->k[i] = VAZ;
}
static void tab_livre(Tab *t) { free(t->k); free(t->v); t->k = t->v = NULL; t->cap = t->n = 0; }
static void tab_poe(Tab *t, u128 k, u128 v, int booleano);
static void tab_cresce(Tab *t) {
    Tab n2; tab_ini(&n2, t->cap * 2);
    for (size_t i = 0; i < t->cap; i++) if (t->k[i] != VAZ) {
        size_t j = espalha(t->k[i]) & (n2.cap - 1);
        while (n2.k[j] != VAZ) j = (j + 1) & (n2.cap - 1);
        n2.k[j] = t->k[i]; n2.v[j] = t->v[i]; n2.n++;
    }
    tab_livre(t); *t = n2;
}
static void tab_poe(Tab *t, u128 k, u128 v, int booleano) {
    if ((t->n + 1) * 10 > t->cap * 7) tab_cresce(t);
    size_t j = espalha(k) & (t->cap - 1);
    while (t->k[j] != VAZ && t->k[j] != k) j = (j + 1) & (t->cap - 1);
    if (t->k[j] == VAZ) { t->k[j] = k; t->v[j] = 0; t->n++; }
    t->v[j] = booleano ? 1 : soma(t->v[j], v);
}
static long tab_acha(const Tab *t, u128 k) {
    if (t->cap == 0) return -1;
    size_t j = espalha(k) & (t->cap - 1);
    while (t->k[j] != VAZ) { if (t->k[j] == k) return (long)j; j = (j + 1) & (t->cap - 1); }
    return -1;
}

// ---------------- dinamica: uma aresta ----------------
// liga a casa a a casa b (ambas com grau < 2). Retorna 1 se a aresta fecharia um ciclo (nada e alterado).
static int liga(signed char *m, int a, int b) {
    if (m[a] == LIVRE && m[b] == LIVRE) { m[a] = (signed char)b; m[b] = (signed char)a; return 0; }
    if (m[a] == LIVRE) { int p = m[b]; m[b] = CHEIO; m[a] = (signed char)p; m[p] = (signed char)a; return 0; }
    if (m[b] == LIVRE) { int p = m[a]; m[a] = CHEIO; m[b] = (signed char)p; m[p] = (signed char)b; return 0; }
    if (m[a] == b) return 1;
    int pa = m[a], pb = m[b];
    m[a] = CHEIO; m[b] = CHEIO; m[pa] = (signed char)pb; m[pb] = (signed char)pa;
    return 0;
}

// vizinhos para tras da casa nova da linha r: (c, r-2), (c, r+2), (c-1, r-1), (c-1, r+1)
static int vizinhos(int r, int *nb) {
    int q = 0;
    if (r - 2 >= 0) nb[q++] = R + r - 2;
    if (r + 2 < R) nb[q++] = R + r + 2;
    if (r - 1 >= 0) nb[q++] = r - 1;
    if (r + 1 < R) nb[q++] = r + 1;
    return q;
}

// confere as casas da coluna c-1 que ficaram completas depois de processar a linha r; e o fechamento.
static int aceita(const signed char *m, int r, int fechou) {
    if (r >= 1 && m[r - 1] != CHEIO) return 0;
    if (r == R - 1 && m[R - 1] != CHEIO) return 0;
    if (fechou) for (int i = 0; i < 3 * R; i++) if (m[i] != CHEIO) return 0;
    return 1;
}

// Enumera as escolhas da casa nova da linha r a partir da janela m. Para cada escolha valida chama cb.
// fechar_ok: permite a aresta que fecha o ciclo (so na ultima casa da ultima coluna, modo de contagem).
// arestas: se nao nulo, recebe as arestas escolhidas (pares de indices da janela).
typedef void (*CbCasa)(const signed char *m2, int fechou, int na, const int *ar, void *ctx);
static void escolhas(const signed char *m, int r, int fechar_ok, CbCasa cb, void *ctx) {
    int nb[4], q = vizinhos(r, nb), v = 2 * R + r;
    int cand[4], nc = 0;
    for (int i = 0; i < q; i++) if (m[nb[i]] != CHEIO) cand[nc++] = nb[i];
    signed char m2[32]; int ar[4];
    // nenhuma aresta
    memcpy(m2, m, 3 * R);
    if (aceita(m2, r, 0)) cb(m2, 0, 0, ar, ctx);
    // uma aresta
    for (int i = 0; i < nc; i++) {
        memcpy(m2, m, 3 * R);
        liga(m2, v, cand[i]);
        ar[0] = v; ar[1] = cand[i];
        if (aceita(m2, r, 0)) cb(m2, 0, 1, ar, ctx);
    }
    // duas arestas
    for (int i = 0; i < nc; i++) for (int j = i + 1; j < nc; j++) {
        memcpy(m2, m, 3 * R);
        liga(m2, v, cand[i]);
        int fechou = 0;
        if (liga(m2, v, cand[j])) {
            if (!(fechar_ok && r == R - 1)) continue;
            m2[v] = CHEIO; m2[cand[j]] = CHEIO; fechou = 1;
        }
        ar[0] = v; ar[1] = cand[i]; ar[2] = v; ar[3] = cand[j];
        if (aceita(m2, r, fechou)) cb(m2, fechou, 2, ar, ctx);
    }
}

// fronteira (2R casas) -> janela (3R casas, coluna nova livre)
static void abre(const signed char *b, signed char *m) {
    memcpy(m, b, 2 * R);
    for (int i = 2 * R; i < 3 * R; i++) m[i] = LIVRE;
}
// janela -> fronteira (desloca uma coluna); exige coluna c-1 cheia (ja garantido por aceita)
static void fecha_coluna(const signed char *m, signed char *b) {
    for (int i = 0; i < 2 * R; i++) {
        int x = m[R + i];
        b[i] = (signed char)(x >= 0 ? x - R : x);
        if (x >= 0 && x < R) morre("ponta apontando para coluna finalizada");
    }
}

// ---------------- passo de coluna em blocos, com pesos ----------------
typedef void (*Saida)(u128 k, u128 v, void *ctx);
typedef struct { Tab *B; u128 val; int booleano; } CtxMapa;
static void cb_mapa(const signed char *m2, int fechou, int na, const int *ar, void *vctx) {
    (void)na; (void)ar; CtxMapa *c = vctx;
    u128 k = empacota(m2, 3 * R); if (fechou) k |= BIT_FECHOU;
    tab_poe(c->B, k, c->val, c->booleano);
}
static size_t BLOCO = (size_t)1 << 20;

static void coluna_bloco(const u128 *ks, const u128 *vs, size_t n, int fechar, int booleano, Saida out, void *ctx) {
    Tab A; tab_ini(&A, 2 * n + 64);
    signed char b[32], m[32];
    for (size_t i = 0; i < n; i++) { desempacota(ks[i], b, 2 * R); abre(b, m); tab_poe(&A, empacota(m, 3 * R), vs[i], booleano); }
    for (int r = 0; r < R; r++) {
        Tab B; tab_ini(&B, 3 * A.n + 64);
        CtxMapa c = { &B, 0, booleano };
        for (size_t i = 0; i < A.cap; i++) if (A.k[i] != VAZ) {
            if (A.k[i] & BIT_FECHOU) morre("estado fechado no meio da coluna");
            desempacota(A.k[i], m, 3 * R); c.val = A.v[i];
            escolhas(m, r, fechar, cb_mapa, &c);
        }
        tab_livre(&A); A = B;
    }
    for (size_t i = 0; i < A.cap; i++) if (A.k[i] != VAZ) {
        int f = (A.k[i] & BIT_FECHOU) != 0;
        desempacota(A.k[i] & ~BIT_FECHOU, m, 3 * R); fecha_coluna(m, b);
        u128 k = empacota(b, 2 * R); if (f) k |= BIT_FECHOU;
        out(k, A.v[i], ctx);
    }
    tab_livre(&A);
}
static void coluna(const u128 *ks, const u128 *vs, size_t n, int fechar, int booleano, Saida out, void *ctx) {
    for (size_t i = 0; i < n; i += BLOCO) coluna_bloco(ks + i, vs + i, n - i < BLOCO ? n - i : BLOCO, fechar, booleano, out, ctx);
}
// extrai (k, v) de uma tabela em vetores
static size_t extrai(const Tab *t, u128 **ks, u128 **vs) {
    *ks = malloc((t->n + 1) * sizeof(u128)); *vs = malloc((t->n + 1) * sizeof(u128));
    if (!*ks || !*vs) morre("sem memoria");
    size_t q = 0;
    for (size_t i = 0; i < t->cap; i++) if (t->k[i] != VAZ) { (*ks)[q] = t->k[i]; (*vs)[q] = t->v[i]; q++; }
    return q;
}

static u128 estado_inicial(void) { signed char b[32]; for (int i = 0; i < 2 * R; i++) b[i] = CHEIO; return empacota(b, 2 * R); }

// ---------------- modo conta ----------------
typedef struct { Tab *T; int booleano; const Tab *filtro; } CtxAcum;
static void sai_acum(u128 k, u128 v, void *vctx) {
    CtxAcum *c = vctx;
    if (c->filtro && tab_acha(c->filtro, k) < 0) return;
    tab_poe(c->T, k, v, c->booleano);
}
static int modo_conta(int Lmax) {
    Tab V; tab_ini(&V, 64); tab_poe(&V, estado_inicial(), 1, 0);
    signed char b[32]; for (int i = 0; i < 2 * R; i++) b[i] = CHEIO;
    u128 kfim = empacota(b, 2 * R) | BIT_FECHOU;
    for (int L = 1; L <= Lmax; L++) {
        u128 *ks, *vs; size_t n = extrai(&V, &ks, &vs);
        // fechando na coluna L
        Tab F; tab_ini(&F, 64); CtxAcum cf = { &F, 0, NULL };
        coluna(ks, vs, n, 1, 0, sai_acum, &cf);
        long j = tab_acha(&F, kfim);
        printf("N(%dx%d) = ", R, L); imprime_u128(stdout, j >= 0 ? F.v[j] : 0); printf("   (estados entre colunas: %zu)\n", n);
        fflush(stdout);
        // sem fechar (vetor da coluna L)
        Tab W; tab_ini(&W, 2 * n); CtxAcum cw = { &W, 0, NULL };
        coluna(ks, vs, n, 0, 0, sai_acum, &cw);
        tab_livre(&F); tab_livre(&V); free(ks); free(vs); V = W;
    }
    return 0;
}

// ---------------- leitura de arquivos ----------------
typedef struct { size_t n; u128 *k; u64 *x; u128 *lbk; } Cert;
static void le_cert(const char *nome, Cert *c) {
    FILE *f = fopen(nome, "rb"); if (!f) morre("nao abriu cert");
    u64 n; if (fread(&n, 8, 1, f) != 1) morre("cert curto");
    c->n = n; c->k = malloc(n * sizeof(u128)); c->x = malloc(n * 8); c->lbk = malloc(n * sizeof(u128));
    if (!c->k || !c->x || !c->lbk) morre("sem memoria");
    signed char m[32];
    for (u64 i = 0; i < n; i++) {
        u64 r[3]; if (fread(r, 8, 3, f) != 3) morre("cert curto");
        u128 lk = ((u128)r[1] << 64) | r[0];
        if (!de_lb(lk, m)) morre("estado invalido no cert");
        if (para_lb(m) != lk) morre("conversao lb <-> mate nao fecha (rotulo nao canonico?)");
        if (r[2] == 0) morre("peso zero no cert (deveria ter saido de S)");
        c->lbk[i] = lk; c->k[i] = empacota(m, 2 * R); c->x[i] = r[2];
    }
    fclose(f);
}
static void le_s1(const char *nome, Tab *t) {
    FILE *f = fopen(nome, "rb"); if (!f) morre("nao abriu s1");
    u64 n; if (fread(&n, 8, 1, f) != 1) morre("s1 curto");
    tab_ini(t, n * 10 / 7 + 64);
    signed char m[32];
    for (u64 i = 0; i < n; i++) {
        u64 r[2]; if (fread(r, 8, 2, f) != 2) morre("s1 curto");
        u128 lk = ((u128)r[1] << 64) | r[0];
        if (!de_lb(lk, m)) morre("estado invalido em s1");
        tab_poe(t, empacota(m, 2 * R), 1, 1);
    }
    fclose(f);
}
static void indexa(const Cert *c, Tab *H) {
    tab_ini(H, c->n * 10 / 7 + 64);
    for (size_t i = 0; i < c->n; i++) {
        if (tab_acha(H, c->k[i]) >= 0) morre("estado repetido no cert");
        tab_poe(H, c->k[i], (u128)i, 0);
    }
}

// ---------------- modo verifica ----------------
typedef struct { const Tab *H0; u128 *z; } CtxZ;
static void sai_z(u128 k, u128 v, void *vctx) {
    CtxZ *c = vctx; long j = tab_acha(c->H0, k);
    if (j < 0) return;
    size_t i = (size_t)c->H0->v[j]; c->z[i] = soma(c->z[i], v);
}
static int modo_verifica(const char *fc, const char *fs1, u64 P, u64 Q, const char *ffal) {
    double t0 = seg();
    Cert c; le_cert(fc, &c);
    Tab H0; indexa(&c, &H0);
    Tab H1 = {0}; int restr = strcmp(fs1, "nenhum") != 0;
    if (restr) le_s1(fs1, &H1);
    u64 xmax = 0; for (size_t i = 0; i < c.n; i++) if (c.x[i] > xmax) xmax = c.x[i];
    printf("S: %zu estados, max x = %llu; S1: %s (%zu estados)\n", c.n, (unsigned long long)xmax, restr ? fs1 : "sem restricao", restr ? H1.n : (size_t)0);
    fflush(stdout);
    // passo 1: y = x T (cap S1)
    u128 *vs = malloc(c.n * sizeof(u128)); for (size_t i = 0; i < c.n; i++) vs[i] = c.x[i];
    Tab Y; tab_ini(&Y, c.n * 2); CtxAcum cy = { &Y, 0, restr ? &H1 : NULL };
    coluna(c.k, vs, c.n, 0, 0, sai_acum, &cy);
    free(vs); if (restr) tab_livre(&H1);
    printf("passo 1: %zu estados em y (%.1f s)\n", Y.n, seg() - t0); fflush(stdout);
    // passo 2: z = y T (cap S)
    u128 *yk, *yv; size_t ny = extrai(&Y, &yk, &yv); tab_livre(&Y);
    u128 *z = calloc(c.n, sizeof(u128)); if (!z) morre("sem memoria");
    CtxZ cz = { &H0, z };
    coluna(yk, yv, ny, 0, 0, sai_z, &cz);
    free(yk); free(yv);
    printf("passo 2: feito (%.1f s)\n", seg() - t0); fflush(stdout);
    // conferencia inteira
    size_t falhas = 0, imin = 0; FILE *ff = ffal ? fopen(ffal, "w") : NULL;
    for (size_t i = 0; i < c.n; i++) {
        u128 esq = mult((u128)Q, z[i]), dir = mult((u128)P, (u128)c.x[i]);
        if (esq < dir) {
            falhas++;
            if (ff) { u64 hi = (u64)(c.lbk[i] >> 64), lo = (u64)c.lbk[i]; fprintf(ff, "%016llx %016llx\n", (unsigned long long)hi, (unsigned long long)lo); }
        }
        // argmin exato de z/x por produto cruzado (z < 2^100 e x < 2^64 cabem? confere com mult)
        if (i > 0) {
            // z[i]/x[i] < z[imin]/x[imin]  <=>  z[i]*x[imin] < z[imin]*x[i]
            u128 a, b2;
            if (__builtin_mul_overflow(z[i], (u128)c.x[imin], &a) || __builtin_mul_overflow(z[imin], (u128)c.x[i], &b2)) {
                long double ra = (long double)z[i] / c.x[i], rb = (long double)z[imin] / c.x[imin];   // informativo
                if (ra < rb) imin = i;
            } else if (a < b2) imin = i;
        }
    }
    if (ff) fclose(ff);
    printf("P/Q = %llu/%llu\n", (unsigned long long)P, (unsigned long long)Q);
    printf("estados com Q*z < P*x: %zu de %zu\n", falhas, c.n);
    printf("minimo de z/x no estado %016llx%016llx: z = ", (unsigned long long)(u64)(c.lbk[imin] >> 64), (unsigned long long)(u64)c.lbk[imin]);
    imprime_u128(stdout, z[imin]); printf(", x = %llu", (unsigned long long)c.x[imin]);
    printf("  (informativo: z/x = %.12Lg)\n", (long double)z[imin] / c.x[imin]);
    printf("RESULTADO: %s  (tempo %.1f s)\n", falhas == 0 ? "PASSOU" : "FALHOU", seg() - t0);
    return falhas == 0 ? 0 : 1;
}

// ---------------- modo alcanca ----------------
static int cobre(const Tab *camada, const Cert *c, size_t *faltam) {
    size_t f = 0; for (size_t i = 0; i < c->n; i++) if (tab_acha(camada, c->k[i]) < 0) f++;
    *faltam = f; return f == 0;
}
static int modo_alcanca(const char *fc, int a) {
    double t0 = seg();
    Cert c; le_cert(fc, &c);
    Tab V; tab_ini(&V, 64); tab_poe(&V, estado_inicial(), 1, 1);
    for (int col = 1; col <= a; col++) {
        u128 *ks, *vs; size_t n = extrai(&V, &ks, &vs); tab_livre(&V);
        tab_ini(&V, 2 * n); CtxAcum cv = { &V, 1, NULL };
        coluna(ks, vs, n, 0, 1, sai_acum, &cv); free(ks); free(vs);
        printf("coluna %d: %zu estados alcancaveis (%.1f s)\n", col, V.n, seg() - t0); fflush(stdout);
    }
    size_t f; int ok = cobre(&V, &c, &f);
    printf("estados de S fora da camada %d: %zu de %zu\nRESULTADO: %s\n", a, f, c.n, ok ? "PASSOU (a) com a = coluna dada" : "FALHOU");
    return ok ? 0 : 1;
}
static int modo_alcanca_semente(const char *fc, const char *fs1, u128 semente_lb, int Jmax) {
    double t0 = seg();
    Cert c; le_cert(fc, &c);
    Tab H0; indexa(&c, &H0);
    Tab H1 = {0}; int restr = strcmp(fs1, "nenhum") != 0;
    if (restr) le_s1(fs1, &H1);
    signed char m[32]; if (!de_lb(semente_lb, m)) morre("semente invalida");
    u128 sk = empacota(m, 2 * R);
    if (tab_acha(&H0, sk) < 0) morre("semente fora de S");
    Tab V; tab_ini(&V, 64); tab_poe(&V, sk, 1, 1);
    for (int j = 1; j <= Jmax; j++) {
        u128 *ks, *vs; size_t n = extrai(&V, &ks, &vs); tab_livre(&V);
        Tab Y; tab_ini(&Y, 2 * n); CtxAcum cy = { &Y, 1, restr ? &H1 : NULL };
        coluna(ks, vs, n, 0, 1, sai_acum, &cy); free(ks); free(vs);
        n = extrai(&Y, &ks, &vs); tab_livre(&Y);
        tab_ini(&V, 2 * n); CtxAcum cv = { &V, 1, &H0 };
        coluna(ks, vs, n, 0, 1, sai_acum, &cv); free(ks); free(vs);
        size_t f; int ok = cobre(&V, &c, &f);
        printf("passo duplo %d: camada com %zu estados de S, faltam %zu (%.1f s)\n", j, V.n, f, seg() - t0); fflush(stdout);
        if (ok) { printf("RESULTADO: PASSOU, S inteiro alcancado %d colunas depois da semente\n", 2 * j); return 0; }
    }
    printf("RESULTADO: FALHOU em %d passos duplos\n", Jmax); return 1;
}

// ---------------- modo passeio (busca de um passeio explicito) ----------------
typedef struct { signed char b[32]; int na; int ar[2 * 16][2]; } Suc;   // estado seguinte + arestas da coluna
typedef struct { Suc *v; size_t n, cap; } ListaSuc;
static void suc_poe(ListaSuc *L, const Suc *s) {
    if (L->n == L->cap) { L->cap = L->cap ? 2 * L->cap : 256; L->v = realloc(L->v, L->cap * sizeof(Suc)); if (!L->v) morre("sem memoria"); }
    L->v[L->n++] = *s;
}
typedef struct { ListaSuc *L; Suc atual; int fechar; int r; } CtxGera;
static void gera_rec(const signed char *m, int r, CtxGera *g);
static void cb_gera(const signed char *m2, int fechou, int na, const int *ar, void *vctx) {
    CtxGera *g = vctx; int r = g->r; int na0 = g->atual.na;
    for (int e = 0; e < na; e++) { g->atual.ar[g->atual.na][0] = ar[2 * e]; g->atual.ar[g->atual.na][1] = ar[2 * e + 1]; g->atual.na++; }
    if (r == R - 1) {
        if (!g->fechar || fechou) { Suc s = g->atual; fecha_coluna(m2, s.b); if (fechou) s.b[31] = 1; else s.b[31] = 0; suc_poe(g->L, &s); }
    } else { gera_rec(m2, r + 1, g); g->r = r; }
    g->atual.na = na0;
}
static void gera_rec(const signed char *m, int r, CtxGera *g) { g->r = r; escolhas(m, r, g->fechar, cb_gera, g); }
static void sucessores(const signed char *b, int fechar, ListaSuc *L) {
    signed char m[32]; abre(b, m); L->n = 0;
    CtxGera g; g.L = L; g.atual.na = 0; g.fechar = fechar; gera_rec(m, 0, &g);
}
static u64 rng = 88172645463325252ULL;
static u64 aleat(void) { rng ^= rng << 13; rng ^= rng >> 7; rng ^= rng << 17; return rng; }

static int Bmax_g, a_g; static const Tab *H0_g;
static Suc caminho[256]; static Tab *visit_g; static long orcamento;
// completa: a partir da fronteira b na coluna col, tenta fechar exatamente em col+resta colunas
static int completa(const signed char *b, int col, int resta) {
    if (--orcamento < 0) return 0;
    ListaSuc L = {0}; sucessores(b, resta == 1, &L);
    if (resta == 1) {
        for (size_t i = 0; i < L.n; i++) if (L.v[i].b[31]) { caminho[col] = L.v[i]; free(L.v); return 1; }
        free(L.v); return 0;
    }
    for (size_t i = L.n; i > 1; i--) { size_t j = aleat() % i; Suc t = L.v[i - 1]; L.v[i - 1] = L.v[j]; L.v[j] = t; }
    for (size_t i = 0; i < L.n; i++) {
        u128 k = empacota(L.v[i].b, 2 * R) ^ ((u128)resta << 120);
        if (tab_acha(&visit_g[0], k) >= 0) continue;     // ja sabido que falha com esse resto
        if (completa(L.v[i].b, col + 1, resta - 1)) { caminho[col] = L.v[i]; free(L.v); return 1; }
        tab_poe(&visit_g[0], k, 1, 1);
    }
    free(L.v); return 0;
}
static Tab visitP; static long orc_pref;
// busca em profundidade (ordem aleatoria) ate a coluna a, lembrando estados que ja falharam
static int prefixo(const signed char *b, int col, u128 *sfinal, int *bfinal) {
    if (col == a_g) {
        if (tab_acha(H0_g, empacota(b, 2 * R)) < 0) return 0;
        for (int bb = 1; bb <= Bmax_g; bb++) {
            tab_livre(&visit_g[0]); tab_ini(&visit_g[0], 1024); orcamento = 200000;
            if (completa(b, col, bb)) { *sfinal = para_lb(b); *bfinal = bb; return 1; }
        }
        return 0;
    }
    if (--orc_pref < 0) return 0;
    ListaSuc L = {0}; sucessores(b, 0, &L);
    for (size_t i = L.n; i > 1; i--) { size_t j = aleat() % i; Suc t = L.v[i - 1]; L.v[i - 1] = L.v[j]; L.v[j] = t; }
    for (size_t i = 0; i < L.n; i++) {
        u128 k = empacota(L.v[i].b, 2 * R) ^ ((u128)(col + 1) << 112);
        if (tab_acha(&visitP, k) >= 0) continue;
        if (prefixo(L.v[i].b, col + 1, sfinal, bfinal)) { caminho[col] = L.v[i]; free(L.v); return 1; }
        tab_poe(&visitP, k, 1, 1);
        if (orc_pref < 0) break;
    }
    free(L.v); return 0;
}
static int modo_passeio(const char *fc, int a, int Bmax, u64 semente, long tentativas) {
    Cert c; le_cert(fc, &c); Tab H0; indexa(&c, &H0);
    H0_g = &H0; a_g = a; Bmax_g = Bmax; rng ^= semente * 0x9E3779B97F4A7C15ULL + 1;
    Tab vis[1]; tab_ini(&vis[0], 1024); visit_g = vis;
    signed char b[32]; for (int i = 0; i < 2 * R; i++) b[i] = CHEIO;
    for (long t = 1; t <= tentativas; t++) {
        u128 sf; int bf; tab_ini(&visitP, 1024); orc_pref = 20000;
        int achou = prefixo(b, 0, &sf, &bf); tab_livre(&visitP);
        if (achou) {
            printf("# passeio fechado de %d x %d: prefixo de a=%d colunas termina no estado de S %016llx%016llx; completamento b=%d (tentativa %ld)\n",
                   R, a + bf, a, (unsigned long long)(u64)(sf >> 64), (unsigned long long)(u64)sf, bf, t);
            printf("R %d L %d a %d b %d estado %016llx %016llx\n", R, a + bf, a, bf, (unsigned long long)(u64)(sf >> 64), (unsigned long long)(u64)sf);
            // arestas: transicao para a coluna col+1 (1-indexada): janela (col-1, col, col+1)
            for (int col = 0; col < a + bf; col++) {
                Suc *s = &caminho[col];
                for (int e = 0; e < s->na; e++) {
                    int u = s->ar[e][0], w = s->ar[e][1];
                    int cu = col - 1 + u / R, ru = u % R, cw = col - 1 + w / R, rw = w % R;   // coluna nova = col+1 (1-indexada)
                    printf("%d %d %d %d\n", cu, ru, cw, rw);
                }
            }
            return 0;
        }
    }
    printf("RESULTADO: nenhum passeio achado em %ld tentativas\n", tentativas); return 1;
}

int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "uso: ver cabecalho de checador.c\n"); return 2; }
    R = atoi(argv[2]);
    if (R < 3 || R > 8) morre("R fora de 3..8");
    char *bl = getenv("BLOCO"); if (bl) BLOCO = (size_t)atol(bl);
    if (!strcmp(argv[1], "conta") && argc == 4) return modo_conta(atoi(argv[3]));
    if (!strcmp(argv[1], "verifica") && argc >= 7) return modo_verifica(argv[3], argv[4], strtoull(argv[5], 0, 10), strtoull(argv[6], 0, 10), argc > 7 ? argv[7] : NULL);
    if (!strcmp(argv[1], "alcanca") && argc == 5) return modo_alcanca(argv[3], atoi(argv[4]));
    if (!strcmp(argv[1], "alcanca_semente") && argc == 8) {
        u128 s = ((u128)strtoull(argv[5], 0, 16) << 64) | strtoull(argv[6], 0, 16);
        return modo_alcanca_semente(argv[3], argv[4], s, atoi(argv[7]));
    }
    if (!strcmp(argv[1], "passeio") && argc == 8) return modo_passeio(argv[3], atoi(argv[4]), atoi(argv[5]), strtoull(argv[6], 0, 10), atol(argv[7]));
    fprintf(stderr, "modo ou argumentos invalidos\n"); return 2;
}
