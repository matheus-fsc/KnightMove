// Matriz de transferencia (aresta por aresta) para tours fechados do cavalo em faixas R x n.
// Estado: 3R vertices ativos (colunas c-2, c-1, c), 4 bits cada: 0 = grau 0, 1 = grau 2,
// 2+k = grau 1 na ponta do caminho k. Bit 127 = "ja fechou um ciclo".
// Pesos: contagem exata mod 2^64 (validacao) + double normalizado (crescimento).
// uso: tmR R nmax
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
typedef unsigned __int128 u128;
static const u128 VAZIO = ~(u128)0;
typedef struct { u128 k; double w; uint64_t x; } Ent;
typedef struct { Ent *t; size_t cap, n; } Mapa;
static size_t hsh(u128 k) { uint64_t a = (uint64_t)k, b = (uint64_t)(k >> 64);
    uint64_t h = a * 0x9E3779B97F4A7C15ULL ^ (b + 0x632BE59BD9B4E019ULL) * 0xC2B2AE3D27D4EB4FULL;
    h ^= h >> 29; h *= 0xBF58476D1CE4E5B9ULL; h ^= h >> 32; return (size_t)h; }
static void mapa_ini(Mapa *m, size_t cap) { m->cap = cap; m->n = 0; m->t = malloc(cap * sizeof(Ent));
    if (!m->t) { fprintf(stderr, "sem memoria\n"); exit(1); }
    for (size_t i = 0; i < cap; i++) m->t[i].k = VAZIO; }
static void mapa_add(Mapa *m, u128 k, double w, uint64_t x);
static void cresce(Mapa *m) { Mapa n2; mapa_ini(&n2, m->cap * 2);
    for (size_t i = 0; i < m->cap; i++) if (m->t[i].k != VAZIO) mapa_add(&n2, m->t[i].k, m->t[i].w, m->t[i].x);
    free(m->t); *m = n2; }
uint64_t PMOD = 0;
static void mapa_add(Mapa *m, u128 k, double w, uint64_t x) {
    if (m->n * 10 >= m->cap * 7) cresce(m);
    size_t i = hsh(k) & (m->cap - 1);
    while (m->t[i].k != VAZIO && m->t[i].k != k) i = (i + 1) & (m->cap - 1);
    if (m->t[i].k == VAZIO) { m->t[i].k = k; m->t[i].w = 0; m->t[i].x = 0; m->n++; }
    m->t[i].w += w;
    if (PMOD) { uint64_t s2 = m->t[i].x + x; if (s2 >= PMOD) s2 -= PMOD; m->t[i].x = s2; } else m->t[i].x += x; }
int R, NV, ne, ea[64], eb[64], fin[64];
int nf=0, fr1[16],fc1[16],fr2[16],fc2[16];
static void absv(int i,int col,int*r,int*c){ if(i<R){*r=i;*c=col-2;} else if(i<2*R){*r=i-R;*c=col-1;} else {*r=i-2*R;*c=col;} }
static int forcada(int e,int col){int r1,c1,r2,c2; absv(ea[e],col,&r1,&c1); absv(eb[e],col,&r2,&c2);
  for(int k=0;k<nf;k++){ if((fr1[k]==r1&&fc1[k]==c1&&fr2[k]==r2&&fc2[k]==c2)||(fr1[k]==r2&&fc1[k]==c2&&fr2[k]==r1&&fc2[k]==c1)) return 1;} return 0;}
static void dec(u128 k, int *c, int *f) { for (int i = 0; i < NV; i++) c[i] = (int)((k >> (4 * i)) & 15); *f = (int)(k >> 127); }
static u128 enc(int *c, int nv, int f) {   // canoniza rotulos por ordem de aparicao
    int mp[16]; for (int i = 0; i < 16; i++) mp[i] = -1; int nx = 0; u128 k = 0;
    for (int i = 0; i < nv; i++) { int v = c[i];
        if (v >= 2) { int l = v - 2; if (mp[l] < 0) mp[l] = nx++; v = 2 + mp[l]; }
        k |= (u128)v << (4 * i); }
    if (f) k |= (u128)1 << 127; return k; }
int main(int argc, char **argv) {
    R = atoi(argv[1]); int nmax = atoi(argv[2]); NV = 3 * R; if (getenv("PMOD")) PMOD = strtoull(getenv("PMOD"), 0, 10);
    for(int a=3;a+3<argc;a+=4){fr1[nf]=atoi(argv[a]);fc1[nf]=atoi(argv[a+1]);fr2[nf]=atoi(argv[a+2]);fc2[nf]=atoi(argv[a+3]);nf++;}
    for (int rr = 0; rr < R; rr++) for (int r = 0; r < R; r++)
        if (abs(r - rr) == 1) { ea[ne] = rr; eb[ne] = 2 * R + r; ne++; }
    for (int r = 0; r < R; r++) for (int rr = 0; rr < R; rr++)
        if (abs(r - rr) == 2) { ea[ne] = R + rr; eb[ne] = 2 * R + r; ne++; }
    // casa de c-2 finalizada depois da sua ultima aresta
    for (int e = 0; e < ne; e++) fin[e] = -1;
    for (int v = 0; v < R; v++) { int ult = -1; for (int e = 0; e < ne; e++) if (ea[e] == v) ult = e; if (ult >= 0) fin[ult] = v; }
    Mapa cur; mapa_ini(&cur, 1 << 10);
    int c[32], f; for (int i = 0; i < 2 * R; i++) c[i] = 1;
    mapa_add(&cur, enc(c, 2 * R, 0), 1.0, 1);
    double lognorm = 0; size_t maxst = 0;
    for (int n = 1; n <= nmax; n++) {
        // expande: coluna nova com grau 0 (codigos ja ficam 0 nos bits altos)
        for (int e = 0; e < ne; e++) {
            int fz = forcada(e, n - 1);
            Mapa nx; mapa_ini(&nx, cur.cap);
            for (size_t i = 0; i < cur.cap; i++) { Ent *E = &cur.t[i]; if (E->k == VAZIO) continue;
                dec(E->k, c, &f); int a = ea[e], b = eb[e];
                if (fz) { /* forçada: sem ramo 'fora' */ }
                else if (fin[e] < 0 || c[fin[e]] == 1) mapa_add(&nx, E->k, E->w, E->x);   // aresta fora
                else if (fin[e] != a) continue;   // casa finalizada sem grau 2 e esta aresta nao a toca
                int da = c[a] == 0 ? 0 : c[a] == 1 ? 2 : 1, db = c[b] == 0 ? 0 : c[b] == 1 ? 2 : 1;
                if (f || da == 2 || db == 2) continue;
                if (da == 0 && db == 0) { c[a] = c[b] = 2 + 14; }
                else if (da == 0) { c[a] = c[b]; c[b] = 1; }
                else if (db == 0) { c[b] = c[a]; c[a] = 1; }
                else if (c[a] == c[b]) { f = 1; c[a] = c[b] = 1; }
                else { int old = c[b], nw = c[a]; for (int j = 0; j < NV; j++) if (c[j] == old) c[j] = nw; c[a] = c[b] = 1; }
                if (fin[e] >= 0 && c[fin[e]] != 1) continue;
                mapa_add(&nx, enc(c, NV, f), E->w, E->x);
            }
            free(cur.t); cur = nx;
            if (cur.n > maxst) maxst = cur.n;
        }
        // finaliza coluna c-2 e desloca
        Mapa nx; mapa_ini(&nx, cur.cap); double tot = 0;
        for (size_t i = 0; i < cur.cap; i++) { Ent *E = &cur.t[i]; if (E->k == VAZIO) continue;
            dec(E->k, c, &f); int ok = 1;
            for (int j = 0; j < R; j++) if (c[j] != 1) ok = 0;
            if (ok && f) for (int j = R; j < NV; j++) if (c[j] != 1) ok = 0;
            if (!ok) continue;
            mapa_add(&nx, enc(c + R, 2 * R, f), E->w, E->x); tot += E->w; }
        free(cur.t); cur = nx;
        // contagem de tours fechados = estado (todos grau 2, fechou)
        for (int j = 0; j < 2 * R; j++) c[j] = 1;
        u128 kf = enc(c, 2 * R, 1); double wf = 0; uint64_t xf = 0;
        size_t i = hsh(kf) & (cur.cap - 1);
        while (cur.t[i].k != VAZIO) { if (cur.t[i].k == kf) { wf = cur.t[i].w; xf = cur.t[i].x; break; } i = (i + 1) & (cur.cap - 1); }
        printf("%d %d %.17g %llu %zu\n", R, n, wf > 0 ? log(wf) + lognorm : -INFINITY, (unsigned long long)xf, cur.n);
        fflush(stdout);
        // normaliza
        if (tot > 0) { for (size_t j = 0; j < cur.cap; j++) if (cur.t[j].k != VAZIO) cur.t[j].w /= tot; lognorm += log(tot); }
    }
    fprintf(stderr, "R=%d estados max (durante a coluna)=%zu\n", R, maxst);
    return 0;
}
