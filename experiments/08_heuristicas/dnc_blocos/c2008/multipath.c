/* multipath.c — conta todos os ciclos hamiltonianos do cavalo n×m.
 *
 * Uso: multipath n m [mrv|atual] [seed] [poda]
 * Ver motor.h para o algoritmo.
 */
#include "motor.h"

static long long ciclos = 0, fixacoes = 0;

static void busca(void) {
    int fv;
    int e = escolher(NULL, 0, &fv);
    if (e < 0) { if (completo()) ciclos++; return; }
    for (int k = 0; k < 2; k++) {
        int val = k ? 1 - fv : fv;
        long a = ntr, b = ntrb;
        fixacoes++;
        int r = passo(e, val);
        if (r == 1) busca();
        else if (r == 2) ciclos++;
        desfazer(a, b);
    }
}

int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "uso: %s n m [mrv|atual] [seed] [poda]\n", argv[0]); return 1; }
    if (argc > 3) mrv = strcmp(argv[3], "atual") != 0;
    if (argc > 4) rs ^= (unsigned long long)atoll(argv[4]) * 0x9E3779B97F4A7C15ULL;
    if (argc > 5) usar_poda = strcmp(argv[5], "poda") == 0;
    montar(atoi(argv[1]), atoi(argv[2]));
    double t0 = agora();
    int r = inicial();
    if (r == 1) busca();
    else if (r == 2) ciclos++;
    double dt = agora() - t0;
    printf("%dx%d %s%s ciclos=%lld fixacoes=%lld podas=%lld chamadas_poda=%lld t=%.6f s\n",
           N, M, mrv ? "mrv" : "atual", usar_poda ? "+poda" : "",
           ciclos, fixacoes, podas, chamadas_poda, dt);
    return 0;
}
