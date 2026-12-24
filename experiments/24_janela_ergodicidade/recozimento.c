/* recozimento.c -- B3: leva cada passeio ate um alvo usando SO flips validos (ciclos de 4 e 6).
 *
 * Alvo = conjunto F de arestas. Sucesso quando F esta contido no passeio:
 *   - F = T0 inteiro (8x8, 10x10): sucesso <=> o passeio e T0;
 *   - F = T_L - {q} + {ax, by} (12x12, 14x14): sucesso <=> o passeio tem a forma g(t) (teste de R(n)).
 * Dinamica: banho termico sem rejeicao. A cada passo enumera todos os flips validos e escolhe um com
 * peso lambda^(variacao de |T inter F|). Cada passo e um flip valido, entao chegar ao alvo e PROVA de
 * que o passeio esta na mesma componente do alvo. Nao chegar e inconclusivo.
 * Tentativas: lista de (lambda, passos); para na primeira que chega.
 *
 * Uso: recozimento R C tours alvo semente max_casos lam1:passos1 [lam2:passos2 ...]
 *   alvo: arquivo com "m" e depois m linhas "u w" (vertices).
 * Saida: caso sucesso tentativa flips_ate_chegar faltando_no_fim tempo
 */
#include "cavalo.h"
#include <math.h>

int main(int argc, char **argv) {
    if (argc < 8) { fprintf(stderr, "uso: recozimento R C tours alvo semente max lam:passos ...\n"); return 1; }
    int R = atoi(argv[1]), C = atoi(argv[2]); uint64_t sem = strtoull(argv[5], NULL, 10); long maxc = atol(argv[6]);
    int ntent = argc - 7; double lam[16]; long passos[16];
    for (int i = 0; i < ntent; i++) { lam[i] = atof(argv[7 + i]); passos[i] = atol(strchr(argv[7 + i], ':') + 1); }
    monta_grafo(R, C);
    unsigned char tudo[1024]; memset(tudo, 1, sizeof(tudo)); lista_ciclos(tudo);
    FILE *A = fopen(argv[4], "r"); int m; if (fscanf(A, "%d", &m) != 1) return 1;
    unsigned char *naF = calloc(E_, 1);
    for (int i = 0; i < m; i++) { int u, w; if (fscanf(A, "%d %d", &u, &w) != 2) return 1; int e = aresta(u, w); if (e < 0) { fprintf(stderr, "alvo com nao-aresta\n"); return 1; } naF[e] = 1; }
    fclose(A);
    /* ganho de cada flip: depende da orientacao (qual metade sai) */
    int *g1 = malloc(sizeof(int) * ncic);   /* se as arestas pares saem e as impares entram */
    for (int z = 0; z < ncic; z++) { int g = 0; for (int i = 0; i < 2 * cic[z].k; i++) g += (i & 1) ? naF[cic[z].ed[i]] : -naF[cic[z].ed[i]]; g1[z] = g; }
    fprintf(stderr, "%dx%d: %d ciclos, |F| = %d\n", R, C, ncic, m);
    FILE *F = fopen(argv[3], "r"); int *seq = malloc(sizeof(int) * V_);
    Passeio *P = malloc(sizeof(Passeio)); int *val = malloc(sizeof(int) * ncic), *dg = malloc(sizeof(int) * ncic); double *w = malloc(sizeof(double) * ncic);
    long caso = 0; long confere = getenv("CONFERE") ? atol(getenv("CONFERE")) : 0;
    while (caso < maxc && le_seq(F, seq)) {
        double t0 = agora(); int ok = 0, tent = -1; long fl = -1; int falta = 0;
        for (int it = 0; it < ntent && !ok; it++) {
            semeia(sem * 7919 + caso * 104729 + it);
            if (!de_sequencia(P, seq) || !eh_hamiltoniano(P)) { fprintf(stderr, "passeio invalido\n"); return 1; }
            falta = 0; for (int e = 0; e < E_; e++) if (naF[e] && !TEM(P, e)) falta++;
            double pw[64]; for (int d = -6; d <= 6; d++) pw[d + 32] = pow(lam[it], d);
            long s;
            for (s = 0; s < passos[it] && falta > 0; s++) {
                int nv = 0; double tot = 0;
                calcula_pos(P);
                for (int z = 0; z < ncic; z++) {
                    int a = alterna(P, &cic[z]); if (!a) continue;
                    int okp = flip_valido_pos(P, &cic[z]);
                    if (confere > 0) {   /* conferencia do teste O(k) contra a caminhada O(V) */
                        int okw = tenta_flip(P, &cic[z]); if (okw) tenta_flip(P, &cic[z]);
                        if (okw != okp) { fprintf(stderr, "ERRO: teste por posicoes difere\n"); return 1; }
                    }
                    if (!okp) continue;
                    int d = (a == 1) ? g1[z] : -g1[z];
                    val[nv] = z; dg[nv] = d; w[nv] = pw[d + 32]; tot += w[nv]; nv++;
                }
                if (!nv) break;
                double x = unif() * tot; int j = 0; while (j < nv - 1 && x >= w[j]) { x -= w[j]; j++; }
                if (!tenta_flip(P, &cic[val[j]])) { fprintf(stderr, "ERRO: flip escolhido invalido\n"); return 1; }
                falta -= dg[j]; if (confere > 0) confere--;
            }
            if (falta == 0) { ok = 1; tent = it; fl = s; }
        }
        /* confere o sucesso de forma independente */
        if (ok) { for (int e = 0; e < E_; e++) if (naF[e] && !TEM(P, e)) { fprintf(stderr, "ERRO de contabilidade\n"); return 1; }
                  if (!eh_hamiltoniano(P)) { fprintf(stderr, "ERRO: nao hamiltoniano\n"); return 1; } }
        printf("%ld %d %d %ld %d %.2f\n", caso, ok, tent, fl, falta, agora() - t0); fflush(stdout);
        caso++;
    }
    return 0;
}
