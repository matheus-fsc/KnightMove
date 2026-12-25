// portas.c: conferencias do Teorema A (experimento 26): reflexao das linhas e passeios com portas.
//
// Reaproveita a dinamica do checador.c SEM altera-lo: o arquivo e incluido inteiro e o seu main e
// renomeado. Toda a conferencia nova usa as funcoes ja validadas (escolhas, coluna, sucessores,
// empacota, de_lb, para_lb).
//
// Reflexao das linhas: sigma(r) = R-1-r. No formato "mate" do checador a casa i da fronteira tem
// coluna i/R e linha i%R; sigma leva a casa i a (i/R)*R + (R-1-i%R) e o valor m[i] (LIVRE, CHEIO ou o
// indice da outra ponta) vai para m'[sigma(i)] = sigma(m[i]). Como o formato mate nao tem rotulos, nao
// ha relabelamento: a chave empacotada de m' e canonica.
//
// Modos:
//   portas reflete R cert.bin [hi_hex lo_hex]
//       Confere sigma(S) = S varrendo os estados do certificado (S finito, sigma injetiva: basta
//       sigma(S) contido em S). Se uma semente (formato lb) for dada, imprime sigma(semente) no
//       formato lb e diz se esta em S.
//   portas sigma R hi_hex lo_hex
//       Imprime sigma(estado) no formato lb (usado por testa_reflexao.py).
//   portas camadas R m [porta]
//       Camadas exatas a partir do estado inicial, colunas 1..m (sem restricao). Em cada coluna
//       confere que a camada e invariante por sigma. Com "porta", calcula tambem a camada das
//       configuracoes que contem a porta esquerda (1,0)-(3,1) (linha, coluna 0-indexada) e compara
//       com a camada sem exigencia (forca bruta da condicao (a') em alturas pequenas).
//   portas passeio R cert.bin|nenhum a b semente tentativas aresta...
//       Busca em profundidade (ordem aleatoria, como `checador passeio`) por um passeio fechado de
//       R x (a+b) que contem todas as arestas dadas (cada uma "c1,r1,c2,r2", colunas a partir de 1,
//       linhas a partir de 0) e cujo prefixo de a colunas termina num estado de S (se cert.bin for
//       dado). Imprime no formato de `checador passeio`, para o confere_passeio.py.
#define main main_checador
#include "checador.c"
#undef main

static int sig_casa(int i) { return (i / R) * R + (R - 1 - i % R); }
static u128 reflete_mate(u128 k) {
    signed char m[32], m2[32];
    desempacota(k, m, 2 * R);
    for (int i = 0; i < 2 * R; i++) {
        int v = m[i];
        m2[sig_casa(i)] = (signed char)(v >= 0 ? sig_casa(v) : v);
    }
    return empacota(m2, 2 * R);
}

static int modo_reflete(const char *fc, int tem_sem, u128 sem_lb) {
    double t0 = seg();
    Cert c; le_cert(fc, &c);
    Tab H0; indexa(&c, &H0);
    printf("S: %zu estados (leitura e indice %.1f s)\n", c.n, seg() - t0); fflush(stdout);
    size_t fora = 0, fixos = 0;
    for (size_t i = 0; i < c.n; i++) {
        u128 r = reflete_mate(c.k[i]);
        if (r == c.k[i]) fixos++;
        if (reflete_mate(r) != c.k[i]) morre("sigma nao e involucao");
        if (tab_acha(&H0, r) < 0) {
            if (fora < 5) { u64 hi = (u64)(c.lbk[i] >> 64), lo = (u64)c.lbk[i]; printf("fora: %016llx%016llx\n", (unsigned long long)hi, (unsigned long long)lo); }
            fora++;
        }
    }
    printf("estados s de S com sigma(s) fora de S: %zu de %zu; pontos fixos de sigma: %zu (%.1f s)\n", fora, c.n, fixos, seg() - t0);
    if (tem_sem) {
        signed char m[32]; if (!de_lb(sem_lb, m)) morre("semente invalida");
        u128 rk = reflete_mate(empacota(m, 2 * R));
        desempacota(rk, m, 2 * R); u128 rl = para_lb(m);
        printf("sigma(semente) no formato lb: %016llx %016llx, em S: %s\n", (unsigned long long)(u64)(rl >> 64), (unsigned long long)(u64)rl, tab_acha(&H0, rk) >= 0 ? "sim" : "nao");
    }
    printf("RESULTADO: %s\n", fora == 0 ? "PASSOU, sigma(S) = S" : "FALHOU");
    return fora == 0 ? 0 : 1;
}

// ---- camadas exatas, com e sem a porta esquerda ----
static int tem_aresta(const Suc *s, int col, int c1, int r1, int c2, int r2) {
    // transicao col (0-indexada) produz a coluna col+1 (1-indexada); janela = colunas col-1, col, col+1
    int o1 = c1 - (col - 1), o2 = c2 - (col - 1);
    if (o1 < 0 || o1 > 2 || o2 < 0 || o2 > 2) return 0;
    int u = o1 * R + r1, w = o2 * R + r2;
    for (int e = 0; e < s->na; e++)
        if ((s->ar[e][0] == u && s->ar[e][1] == w) || (s->ar[e][0] == w && s->ar[e][1] == u)) return 1;
    return 0;
}
static size_t invariante(const Tab *V) {
    size_t fora = 0;
    for (size_t i = 0; i < V->cap; i++) if (V->k[i] != VAZ && tab_acha(V, reflete_mate(V->k[i])) < 0) fora++;
    return fora;
}
static void passo_bool(Tab *V) {
    u128 *ks, *vs; size_t n = extrai(V, &ks, &vs); tab_livre(V);
    tab_ini(V, 2 * n + 64); CtxAcum cv = { V, 1, NULL };
    coluna(ks, vs, n, 0, 1, sai_acum, &cv); free(ks); free(vs);
}
static int modo_camadas(int m, int porta) {
    Tab V; tab_ini(&V, 64); tab_poe(&V, estado_inicial(), 1, 1);
    Tab W = {0};   // camada das configuracoes com a porta esquerda
    int ok = 1;
    for (int col = 1; col <= m; col++) {
        if (porta && col == 2) {
            // W = sucessores da camada 1 que usam a aresta (col 1, linha 1)-(col 2, linha 3)
            tab_ini(&W, 1024);
            for (size_t i = 0; i < V.cap; i++) if (V.k[i] != VAZ) {
                signed char b[32]; desempacota(V.k[i], b, 2 * R);
                ListaSuc L = {0}; sucessores(b, 0, &L);
                for (size_t j = 0; j < L.n; j++) if (tem_aresta(&L.v[j], 1, 1, 1, 2, 3)) tab_poe(&W, empacota(L.v[j].b, 2 * R), 1, 1);
                free(L.v);
            }
        } else if (porta && col > 2) passo_bool(&W);
        passo_bool(&V);
        size_t f = invariante(&V);
        if (f) ok = 0;
        printf("coluna %d: %zu estados, %zu com sigma fora da camada", col, V.n, f);
        if (porta && col >= 2) {
            size_t falta = 0, sobra = 0;
            for (size_t i = 0; i < V.cap; i++) if (V.k[i] != VAZ && tab_acha(&W, V.k[i]) < 0) falta++;
            for (size_t i = 0; i < W.cap; i++) if (W.k[i] != VAZ && tab_acha(&V, W.k[i]) < 0) sobra++;
            if (sobra) ok = 0;
            printf("; com a porta esquerda: %zu estados, faltam %zu da camada (sobram %zu)", W.n, falta, sobra);
        }
        printf("\n"); fflush(stdout);
    }
    printf("RESULTADO: %s\n", ok ? "camadas invariantes por sigma" : "FALHOU");
    return ok ? 0 : 1;
}

// ---- passeio com arestas exigidas ----
#define MAXE 16
static int ne_g; static int ex_g[MAXE][4];
static int Lp_g;
// confere as arestas exigidas cuja coluna maior e col+1 (as unicas que esta transicao pode criar)
static int respeita(const Suc *s, int col) {
    for (int e = 0; e < ne_g; e++) {
        int cmax = ex_g[e][0] > ex_g[e][2] ? ex_g[e][0] : ex_g[e][2];
        if (cmax != col + 1) continue;
        if (!tem_aresta(s, col, ex_g[e][0], ex_g[e][1], ex_g[e][2], ex_g[e][3])) return 0;
    }
    return 1;
}
static Tab visC;
static int completa2(const signed char *b, int col, int resta) {
    if (--orcamento < 0) return 0;
    ListaSuc L = {0}; sucessores(b, resta == 1, &L);
    if (resta == 1) {
        for (size_t i = 0; i < L.n; i++) if (L.v[i].b[31] && respeita(&L.v[i], col)) { caminho[col] = L.v[i]; free(L.v); return 1; }
        free(L.v); return 0;
    }
    for (size_t i = L.n; i > 1; i--) { size_t j = aleat() % i; Suc t = L.v[i - 1]; L.v[i - 1] = L.v[j]; L.v[j] = t; }
    for (size_t i = 0; i < L.n; i++) {
        if (!respeita(&L.v[i], col)) continue;
        u128 k = empacota(L.v[i].b, 2 * R) ^ ((u128)resta << 120);
        if (tab_acha(&visC, k) >= 0) continue;
        if (completa2(L.v[i].b, col + 1, resta - 1)) { caminho[col] = L.v[i]; free(L.v); return 1; }
        tab_poe(&visC, k, 1, 1);
    }
    free(L.v); return 0;
}
static int bfix_g;
static int prefixo2(const signed char *b, int col, u128 *sfinal) {
    if (col == a_g) {
        if (H0_g && tab_acha(H0_g, empacota(b, 2 * R)) < 0) return 0;
        tab_livre(&visC); tab_ini(&visC, 1024); orcamento = 200000;
        if (completa2(b, col, bfix_g)) { *sfinal = para_lb(b); return 1; }
        return 0;
    }
    if (--orc_pref < 0) return 0;
    ListaSuc L = {0}; sucessores(b, 0, &L);
    for (size_t i = L.n; i > 1; i--) { size_t j = aleat() % i; Suc t = L.v[i - 1]; L.v[i - 1] = L.v[j]; L.v[j] = t; }
    for (size_t i = 0; i < L.n; i++) {
        if (!respeita(&L.v[i], col)) continue;
        u128 k = empacota(L.v[i].b, 2 * R) ^ ((u128)(col + 1) << 112);
        if (tab_acha(&visitP, k) >= 0) continue;
        if (prefixo2(L.v[i].b, col + 1, sfinal)) { caminho[col] = L.v[i]; free(L.v); return 1; }
        tab_poe(&visitP, k, 1, 1);
        if (orc_pref < 0) break;
    }
    free(L.v); return 0;
}
static int modo_passeio2(const char *fc, int a, int b, u64 semente, long tentativas) {
    Cert c; Tab H0;
    if (strcmp(fc, "nenhum")) { le_cert(fc, &c); indexa(&c, &H0); H0_g = &H0; } else H0_g = NULL;
    a_g = a; bfix_g = b; Lp_g = a + b; rng ^= semente * 0x9E3779B97F4A7C15ULL + 1;
    tab_ini(&visC, 1024);
    signed char e0[32]; for (int i = 0; i < 2 * R; i++) e0[i] = CHEIO;
    for (long t = 1; t <= tentativas; t++) {
        u128 sf; tab_ini(&visitP, 1024); orc_pref = 200000;
        int achou = prefixo2(e0, 0, &sf); tab_livre(&visitP);
        if (achou) {
            printf("# passeio fechado de %d x %d com %d arestas exigidas: prefixo de a=%d colunas termina no estado %016llx%016llx%s; completamento b=%d (tentativa %ld)\n",
                   R, a + b, ne_g, a, (unsigned long long)(u64)(sf >> 64), (unsigned long long)(u64)sf, H0_g ? " (em S)" : "", b, t);
            printf("R %d L %d a %d b %d estado %016llx %016llx\n", R, a + b, a, b, (unsigned long long)(u64)(sf >> 64), (unsigned long long)(u64)sf);
            for (int col = 0; col < a + b; col++) {
                Suc *s = &caminho[col];
                for (int e = 0; e < s->na; e++) {
                    int u = s->ar[e][0], w = s->ar[e][1];
                    printf("%d %d %d %d\n", col - 1 + u / R, u % R, col - 1 + w / R, w % R);
                }
            }
            return 0;
        }
    }
    printf("RESULTADO: nenhum passeio achado em %ld tentativas\n", tentativas); return 1;
}

int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "uso: ver cabecalho de portas.c\n"); return 2; }
    R = atoi(argv[2]);
    if (R < 3 || R > 8) morre("R fora de 3..8");
    char *bl = getenv("BLOCO"); if (bl) BLOCO = (size_t)atol(bl);
    if (!strcmp(argv[1], "reflete") && (argc == 4 || argc == 6)) {
        u128 s = 0; if (argc == 6) s = ((u128)strtoull(argv[4], 0, 16) << 64) | strtoull(argv[5], 0, 16);
        return modo_reflete(argv[3], argc == 6, s);
    }
    if (!strcmp(argv[1], "sigma") && argc == 5) {
        // imprime sigma(estado) no formato lb (para o teste geometrico em testa_reflexao.py)
        u128 s = ((u128)strtoull(argv[3], 0, 16) << 64) | strtoull(argv[4], 0, 16);
        signed char m[32]; if (!de_lb(s, m)) morre("estado invalido");
        desempacota(reflete_mate(empacota(m, 2 * R)), m, 2 * R); u128 r = para_lb(m);
        printf("%016llx %016llx\n", (unsigned long long)(u64)(r >> 64), (unsigned long long)(u64)r);
        return 0;
    }
    if (!strcmp(argv[1], "camadas") && argc >= 4) return modo_camadas(atoi(argv[3]), argc > 4 && !strcmp(argv[4], "porta"));
    if (!strcmp(argv[1], "passeio") && argc >= 8) {
        ne_g = 0;
        for (int i = 8; i < argc; i++) {
            if (ne_g >= MAXE) morre("arestas demais");
            int *e = ex_g[ne_g];
            if (sscanf(argv[i], "%d,%d,%d,%d", &e[0], &e[1], &e[2], &e[3]) != 4) morre("aresta mal escrita");
            int dc = abs(e[0] - e[2]), dr = abs(e[1] - e[3]);
            if (!((dc == 1 && dr == 2) || (dc == 2 && dr == 1))) morre("aresta exigida nao e salto de cavalo");
            ne_g++;
        }
        return modo_passeio2(argv[3], atoi(argv[4]), atoi(argv[5]), strtoull(argv[6], 0, 10), atol(argv[7]));
    }
    fprintf(stderr, "modo ou argumentos invalidos\n"); return 2;
}
