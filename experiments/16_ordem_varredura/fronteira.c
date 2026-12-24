// Contador de ciclos hamiltonianos por busca de fronteira (frontier-based search, estilo SIMPATH /
// Graphillion) em ORDEM DE ARESTAS ARBITRARIA.
//
// Entrada (stdin): N M, depois M linhas "u v" na ordem em que as arestas sao decididas.
// Estado: para cada vertice da fronteira (ja tocado por alguma aresta decidida e ainda com aresta por
// decidir), em ordem crescente de id: 0 = grau 0, 1 = grau 2, 2+k = ponta do caminho k (k renumerado
// por ordem de aparicao). 4 bits por vertice, ate 32 vertices na fronteira (u128).
// Ciclo: fechar um ciclo so e aceito se cobre tudo (todos os vertices ja entraram na fronteira e todo
// vertice da fronteira fica com grau 2); nesse caso o peso vai direto para o total (as arestas restantes
// ficam todas fora). Por isso nao ha "bit de ciclo fechado" no estado: o unico estado fechado valido e
// terminal.
// Pesos: contagem exata mod 2^64.
// Saida (stdout): uma linha por aresta "t largura estados" e, no fim, "TOTAL max soma contagem".
// Variavel STOP=t: para depois de t passos (para medir so o regime estacionario de faixas longas).
// Variavel MAXST: aborta (exit 3) se algum passo passar desse numero de estados.
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
typedef unsigned __int128 u128;
static const u128 VAZIO = ~(u128)0;
typedef struct { u128 k; uint64_t w; } Ent;
typedef struct { Ent *t; size_t cap, n; } Mapa;
static size_t hsh(u128 k) { uint64_t a = (uint64_t)k, b = (uint64_t)(k >> 64);
    uint64_t h = a * 0x9E3779B97F4A7C15ULL ^ (b + 0x632BE59BD9B4E019ULL) * 0xC2B2AE3D27D4EB4FULL;
    h ^= h >> 29; h *= 0xBF58476D1CE4E5B9ULL; h ^= h >> 32; return (size_t)h; }
static void mapa_ini(Mapa *m, size_t cap) { m->cap = cap; m->n = 0; m->t = malloc(cap * sizeof(Ent));
    if (!m->t) { fprintf(stderr, "sem memoria\n"); exit(2); }
    for (size_t i = 0; i < cap; i++) m->t[i].k = VAZIO; }
static void mapa_add(Mapa *m, u128 k, uint64_t w);
static void cresce(Mapa *m) { Mapa n2; mapa_ini(&n2, m->cap * 2);
    for (size_t i = 0; i < m->cap; i++) if (m->t[i].k != VAZIO) mapa_add(&n2, m->t[i].k, m->t[i].w);
    free(m->t); *m = n2; }
static void mapa_add(Mapa *m, u128 k, uint64_t w) {
    if (m->n * 10 >= m->cap * 7) cresce(m);
    size_t i = hsh(k) & (m->cap - 1);
    while (m->t[i].k != VAZIO && m->t[i].k != k) i = (i + 1) & (m->cap - 1);
    if (m->t[i].k == VAZIO) { m->t[i].k = k; m->t[i].w = 0; m->n++; }
    m->t[i].w += w; }

#define MAXV 1024
#define MAXF 32
int N, M, *EA, *EB, first[MAXV], last[MAXV];
// fronteira depois do passo t: lista ordenada de vertices
int **F, *nF;
int lab[MAXV];

static u128 enc(const int *Fl, int nf) {
    int mp[16]; for (int i = 0; i < 16; i++) mp[i] = -1; int nx = 0; u128 k = 0;
    for (int i = 0; i < nf; i++) { int v = lab[Fl[i]];
        if (v >= 2) { int l = v - 2; if (mp[l] < 0) mp[l] = nx++; v = 2 + mp[l]; }
        k |= (u128)v << (4 * i); }
    return k; }

int main(void) {
    if (scanf("%d %d", &N, &M) != 2) return 1;
    EA = malloc(M * sizeof(int)); EB = malloc(M * sizeof(int));
    for (int v = 0; v < N; v++) { first[v] = -1; last[v] = -1; }
    for (int t = 0; t < M; t++) { if (scanf("%d %d", &EA[t], &EB[t]) != 2) return 1;
        int e[2] = {EA[t], EB[t]};
        for (int j = 0; j < 2; j++) { if (first[e[j]] < 0) first[e[j]] = t; last[e[j]] = t; } }
    int maxfirst = 0; for (int v = 0; v < N; v++) { if (first[v] < 0) { printf("TOTAL 0 0 0 isolado\n"); return 0; }
        if (first[v] > maxfirst) maxfirst = first[v]; }
    F = malloc((M + 1) * sizeof(int *)); nF = calloc(M + 1, sizeof(int));
    // F[0] = fronteira inicial (vazia); F[t+1] = depois do passo t
    F[0] = malloc(sizeof(int));
    for (int t = 0; t < M; t++) {
        F[t + 1] = malloc((nF[t] + 2) * sizeof(int)); int n = 0;
        // vertices v com first[v] <= t < last[v], em ordem crescente de id
        int tmp[MAXV], nt = 0;
        for (int i = 0; i < nF[t]; i++) tmp[nt++] = F[t][i];
        if (first[EA[t]] == t) tmp[nt++] = EA[t];
        if (first[EB[t]] == t) tmp[nt++] = EB[t];
        for (int i = 0; i < nt; i++) if (last[tmp[i]] > t) F[t + 1][n++] = tmp[i];
        // ordena (insercao)
        for (int i = 1; i < n; i++) { int x = F[t + 1][i], j = i - 1; while (j >= 0 && F[t + 1][j] > x) { F[t + 1][j + 1] = F[t + 1][j]; j--; } F[t + 1][j + 1] = x; }
        nF[t + 1] = n;
        if (n > MAXF) { printf("TOTAL -1 -1 0 fronteira>%d\n", MAXF); return 0; }
    }
    int stop = getenv("STOP") ? atoi(getenv("STOP")) : M;   // para depois de STOP passos (regime estacionario)
    size_t maxst_lim = getenv("MAXST") ? strtoull(getenv("MAXST"), 0, 10) : (size_t)40000000;
    Mapa cur; mapa_ini(&cur, 16); mapa_add(&cur, 0, 1);
    uint64_t total = 0; size_t maxst = 1; double soma = 1;
    for (int t = 0; t < M; t++) {
        int a = EA[t], b = EB[t];
        int *Fp = F[t], np = nF[t], *Fn = F[t + 1], nn = nF[t + 1];
        int sai_a = last[a] == t, sai_b = last[b] == t, todos_entraram = maxfirst <= t;
        Mapa nx; mapa_ini(&nx, cur.cap);
        for (size_t i = 0; i < cur.cap; i++) { Ent *E = &cur.t[i]; if (E->k == VAZIO) continue;
            for (int j = 0; j < np; j++) lab[Fp[j]] = (int)((E->k >> (4 * j)) & 15);
            if (first[a] == t) lab[a] = 0;
            if (first[b] == t) lab[b] = 0;
            int la = lab[a], lb = lab[b];
            // ramo fora
            if ((!sai_a || la == 1) && (!sai_b || lb == 1)) mapa_add(&nx, enc(Fn, nn), E->w);
            // ramo dentro
            if (la == 1 || lb == 1) continue;
            if (la == 0 && lb == 0) { lab[a] = lab[b] = 15; }
            else if (la == 0) { lab[a] = lb; lab[b] = 1; }
            else if (lb == 0) { lab[b] = la; lab[a] = 1; }
            else if (la == lb) {   // fecha ciclo
                if (!todos_entraram) goto restaura;
                lab[a] = lab[b] = 1; int ok = 1;
                for (int j = 0; j < np; j++) if (lab[Fp[j]] != 1) { ok = 0; break; }
                if (ok) total += E->w;
                goto restaura;
            } else { for (int j = 0; j < np; j++) if (lab[Fp[j]] == lb) lab[Fp[j]] = la; lab[a] = lab[b] = 1; }
            if ((sai_a && lab[a] != 1) || (sai_b && lab[b] != 1)) goto restaura;
            mapa_add(&nx, enc(Fn, nn), E->w);
        restaura: ;
        }
        free(cur.t); cur = nx;
        if (cur.n > maxst) maxst = cur.n;
        soma += (double)cur.n;
        printf("%d %d %zu\n", t, nn, cur.n);
        if (t + 1 >= stop && stop < M) { printf("TOTAL %zu %.0f 0 parado_em %d\n", maxst, soma, t); return 0; }
        if (cur.n > maxst_lim) { printf("TOTAL -2 -2 0 excede_MAXST passo %d\n", t); fflush(stdout); return 3; }
    }
    printf("TOTAL %zu %.0f %llu\n", maxst, soma, (unsigned long long)total);
    return 0;
}
