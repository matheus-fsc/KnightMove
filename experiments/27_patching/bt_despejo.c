/* bt_despejo.c -- o mesmo backtracking direto do gerador.c do exp. 08 (modo bt: motor.h,
 * MRV, propagação R2, union-find), mas escreve as sequências dos K primeiros passeios
 * distintos, para medir quão parecidos são passeios consecutivos (diversidade.py).
 * Não mede tempo. Compilar com -I apontando para a cópia de c2008/motor.h (compilar.sh).
 *
 * Uso: bt_despejo n K semente saida.txt
 */
#include "motor.h"

static long K, tours = 0;
static FILE *out;
static int *nbv;

static void escreve(void) {
    for (int v = 0; v < V; v++) nbv[2 * v] = nbv[2 * v + 1] = -1;
    for (int e = 0; e < E; e++) if (fixd[e] == ACTIVE) {
        int u = eu[e], w = ew[e];
        nbv[2 * u + (nbv[2 * u] >= 0)] = w; nbv[2 * w + (nbv[2 * w] >= 0)] = u;
    }
    int ant = -1, x = 0;
    for (int i = 0; i < V; i++) { fprintf(out, "%d%c", x, i + 1 < V ? ' ' : '\n'); int y = nbv[2 * x] != ant ? nbv[2 * x] : nbv[2 * x + 1]; ant = x; x = y; }
}

static int bt(void) {
    int fv, e = escolher(NULL, 0, &fv);
    if (e < 0) { if (completo()) { escreve(); tours++; } return tours >= K; }
    for (int k = 0; k < 2; k++) {
        int val = k ? 1 - fv : fv;
        long a = ntr, b = ntrb;
        int r = passo(e, val);
        if (r == 1) { if (bt()) { desfazer(a, b); return 1; } }
        else if (r == 2) { escreve(); tours++; if (tours >= K) { desfazer(a, b); return 1; } }
        desfazer(a, b);
    }
    return 0;
}

int main(int argc, char **argv) {
    if (argc < 5) { fprintf(stderr, "uso: bt_despejo n K semente saida\n"); return 1; }
    int n = atoi(argv[1]); K = atol(argv[2]);
    rs ^= (unsigned long long)atoll(argv[3]) * 0x9E3779B97F4A7C15ULL;
    for (int i = 0; i < 8; i++) xs();
    montar(n, n); nbv = malloc(sizeof(int) * 2 * V);
    out = fopen(argv[4], "w");
    if (inicial() == 1) bt();
    fclose(out);
    fprintf(stderr, "%d passeios\n", (int)tours);
    return 0;
}
