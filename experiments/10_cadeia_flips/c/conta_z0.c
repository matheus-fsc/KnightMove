/* conta_z0.c — conta EXATAMENTE os tours fechados do cavalo n×n que evitam um conjunto A de arestas.
 *
 * Uso: conta_z0 n arq_A idx P D
 *   arq_A : arquivo texto com índices de aresta (numeração de core/knight_tours.build_graph):
 *           "e" proíbe a aresta e, "+e" força a aresta e
 *   idx,P : este processo conta só as subárvores de profundidade D cujo número de ordem ≡ idx (mod P)
 *   D     : profundidade (em decisões de ramificação) onde a árvore é repartida entre processos
 *
 * A soma das saídas dos P processos é Z(0). A parte rasa (profundidade < D) é
 * percorrida por todos os processos, de forma idêntica (escolha determinística);
 * tours completos achados na parte rasa só são contados pelo processo 0.
 */
#include "motor.h"

static long long ciclos = 0, fixacoes = 0, sub = 0;
static int IDX, P, D;

static void busca(int prof) {
    int fv;
    int e = escolher(NULL, 0, &fv);
    if (e < 0) {
        if (completo() && (prof >= D ? 1 : IDX == 0)) ciclos++;
        return;
    }
    if (prof == D) {                 /* raiz de uma subárvore: é deste processo? */
        if ((sub++ % P) != IDX) return;
    }
    for (int k = 0; k < 2; k++) {
        int val = k ? 1 - fv : fv;
        long a = ntr, b = ntrb;
        fixacoes++;
        int r = passo(e, val);
        if (r == 1) busca(prof + 1);
        else if (r == 2 && (prof >= D ? 1 : IDX == 0)) ciclos++;
        desfazer(a, b);
    }
}

int main(int argc, char **argv) {
    if (argc < 6) { fprintf(stderr, "uso: %s n arq_A idx P D\n", argv[0]); return 1; }
    int n = atoi(argv[1]);
    IDX = atoi(argv[3]); P = atoi(argv[4]); D = atoi(argv[5]);
    deterministico = 1;
    montar(n, n);
    double t0 = agora();
    int r = inicial();
    if (r == 2) { printf("%lld\n", IDX == 0 ? 1LL : 0LL); return 0; }
    if (r == 0) { printf("0\n"); return 0; }
    FILE *f = fopen(argv[2], "r");
    if (!f) { fprintf(stderr, "não abriu %s\n", argv[2]); return 1; }
    int e, nA = 0;
    char tok[32];
    while (fscanf(f, "%31s", tok) == 1) {
        nA++;
        int val = tok[0] == '+' ? 1 : 0;
        e = atoi(tok[0] == '+' ? tok + 1 : tok);
        if (e < 0 || e >= E) { fprintf(stderr, "aresta fora do intervalo: %d\n", e); return 1; }
        if (fixd[e] == (val ? ACTIVE : INACTIVE)) continue;
        if (fixd[e] != FREE) { printf("0\n"); return 0; }
        int st = passo(e, val);
        if (st == 0) { printf("0\n"); return 0; }
        if (st == 2) { printf("%lld\n", IDX == 0 ? 1LL : 0LL); return 0; }
    }
    fclose(f);
    busca(0);
    fprintf(stderr, "[%d/%d] n=%d |A|=%d ciclos=%lld fixacoes=%lld subarvores=%lld t=%.2fs\n",
            IDX, P, n, nA, ciclos, fixacoes, sub, agora() - t0);
    printf("%lld\n", ciclos);
    return 0;
}
