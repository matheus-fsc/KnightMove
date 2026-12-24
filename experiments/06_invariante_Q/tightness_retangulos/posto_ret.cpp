// posto_ret.cpp: cota inferior e cota superior para rank Ham(R x C) no plano.
//
// Cota superior: propagação de grau. Uma casa com exatamente 2 arestas não
// proibidas força as duas; uma casa com 2 forçadas proíbe as demais. Toda
// diferença T+T' vive no espaço de ciclos do grafo das arestas "livres"
// (nem forçadas nem proibidas). Logo rank Ham <= 1 + dim Z(livres).
//
// Cota inferior: cadeia de flips sobre passeios (ciclos alternados de
// comprimento 4 e 6, ou só 6 com --hex). Cada flip aceito T -> T' dá o vetor
// T+T' (o próprio ciclo alternado); o posto desses vetores, mais 1 (o passeio
// inicial, que usa arestas de canto), é cota inferior de rank Ham.
//
// Uso: posto_ret R C segundos [hex=0|1] [semente]
// Saída: uma linha com beta1, cotas e o veredito IGUAL/diferente.
// Escrito para a auditoria de 24/12/2026, independente de sh.cpp/r2.cpp/t.cpp.
#include <bits/stdc++.h>
using namespace std;
typedef bitset<1280> Vet;

int R, C, V, E;
vector<pair<int,int>> ar;           // arestas (u,v)
vector<vector<pair<int,int>>> viz;  // (vizinho, id da aresta)
map<pair<int,int>,int> idAr;

int aresta(int u, int v) { auto it = idAr.find({min(u,v), max(u,v)}); return it == idAr.end() ? -1 : it->second; }

struct Base {                         // eliminação gaussiana incremental sobre GF(2)
    vector<Vet> piv; vector<char> tem; int posto = 0;
    Base(int n) : piv(n), tem(n, 0) {}
    bool soma(Vet x) {
        for (int i = (int)piv.size() - 1; i >= 0; i--) if (x[i]) {
            if (!tem[i]) { tem[i] = 1; piv[i] = x; posto++; return true; }
            x ^= piv[i];
        }
        return false;
    }
};

mt19937_64 rng;

// passeio como vizinhos: nb[v][0], nb[v][1]
bool umCiclo(const vector<array<int,2>>& nb) {
    int ant = -1, x = 0, k = 0;
    do { int y = nb[x][0] != ant ? nb[x][0] : nb[x][1]; ant = x; x = y; k++; } while (x != 0 && k <= V);
    return k == V;
}

// semente: DFS com Warnsdorff aleatorizado e limite de nós, com reinícios
vector<int> ordem; vector<char> usado; long nos;
bool dfs() {
    if (++nos > 400000) return false;
    int x = ordem.back();
    if ((int)ordem.size() == V) return aresta(x, ordem[0]) >= 0;
    // poda: o início precisa de pelo menos um vizinho livre
    int livresIni = 0; for (auto [y, e] : viz[ordem[0]]) livresIni += !usado[y];
    if (livresIni == 0) return false;
    vector<pair<long,int>> cand;
    for (auto [y, e] : viz[x]) if (!usado[y]) {
        int g = 0; for (auto [z, f] : viz[y]) g += !usado[z];
        cand.push_back({(long)g * 1000000 + (long)(rng() % 1000000), y});
    }
    sort(cand.begin(), cand.end());
    for (auto [p, y] : cand) {
        ordem.push_back(y); usado[y] = 1;
        if (dfs()) return true;
        usado[y] = 0; ordem.pop_back();
    }
    return false;
}
bool semente(vector<array<int,2>>& nb) {
    for (int t = 0; t < 20000; t++) {
        ordem.assign(1, (int)(rng() % V)); usado.assign(V, 0); usado[ordem[0]] = 1; nos = 0;
        if (dfs()) {
            nb.assign(V, {-1, -1});
            for (int i = 0; i < V; i++) {
                int a = ordem[i], b = ordem[(i + 1) % V];
                nb[a][nb[a][0] < 0 ? 0 : 1] = b; nb[b][nb[b][0] < 0 ? 0 : 1] = a;
            }
            return true;
        }
    }
    return false;
}

int main(int argc, char** argv) {
    if (argc < 4) { fprintf(stderr, "uso: posto_ret R C segundos [hex] [semente]\n"); return 1; }
    R = atoi(argv[1]); C = atoi(argv[2]); double lim = atof(argv[3]);
    int soHex = argc > 4 ? atoi(argv[4]) : 0; rng.seed(argc > 5 ? atoll(argv[5]) : 12345);
    V = R * C; viz.assign(V, {});
    for (int r = 0; r < R; r++) for (int c = 0; c < C; c++)
        for (int dr = -2; dr <= 2; dr++) for (int dc = -2; dc <= 2; dc++) {
            if (abs(dr * dc) != 2) continue;
            int r2 = r + dr, c2 = c + dc; if (r2 < 0 || r2 >= R || c2 < 0 || c2 >= C) continue;
            int u = r * C + c, v = r2 * C + c2; if (u > v) continue;
            idAr[{u, v}] = ar.size(); ar.push_back({u, v});
        }
    E = ar.size();
    if (E > 1280) { fprintf(stderr, "E grande demais\n"); return 1; }
    for (int i = 0; i < E; i++) { viz[ar[i].first].push_back({ar[i].second, i}); viz[ar[i].second].push_back({ar[i].first, i}); }
    int beta1 = E - V + 1;

    // ---- cota superior: propagação de grau
    vector<int> st(E, 0); // 0 livre, 1 forçada, -1 proibida
    for (bool mud = true; mud;) {
        mud = false;
        for (int x = 0; x < V; x++) {
            int f = 0, naoP = 0;
            for (auto [y, e] : viz[x]) { f += st[e] == 1; naoP += st[e] != -1; }
            if (naoP < 2 || f > 2) { printf("%dx%d sem passeio (propagação contraditória)\n", R, C); return 0; }
            if (naoP == 2) for (auto [y, e] : viz[x]) if (st[e] == 0) { st[e] = 1; mud = true; }
            if (f == 2) for (auto [y, e] : viz[x]) if (st[e] == 0) { st[e] = -1; mud = true; }
        }
    }
    int nF = 0, nP = 0; for (int e = 0; e < E; e++) { nF += st[e] == 1; nP += st[e] == -1; }
    // dim Z(livres) = E_l - V_l + componentes (só casas com aresta livre)
    vector<int> pai(V); iota(pai.begin(), pai.end(), 0);
    function<int(int)> acha = [&](int x) { return pai[x] == x ? x : pai[x] = acha(pai[x]); };
    vector<char> toca(V, 0); int El = 0;
    for (int e = 0; e < E; e++) if (st[e] == 0) { El++; toca[ar[e].first] = toca[ar[e].second] = 1; pai[acha(ar[e].first)] = acha(ar[e].second); }
    int Vl = 0, comp = 0; for (int x = 0; x < V; x++) if (toca[x]) { Vl++; comp += acha(x) == x; }
    int dimZl = El - Vl + comp;
    int cotaSup = 1 + dimZl;

    // ---- ciclos alternados candidatos (4 e 6, ou só 6)
    vector<vector<int>> ciclos; // listas de ids de aresta em ordem cíclica
    {
        set<vector<int>> vistos; vector<int> cam;
        function<void(int,int)> anda = [&](int s, int L) {
            int x = cam.back();
            if ((int)cam.size() == L) {
                int e = aresta(x, s); if (e < 0 || cam[1] > cam.back()) return;
                vector<int> es; for (int i = 0; i < L; i++) es.push_back(aresta(cam[i], cam[(i + 1) % L]));
                vector<int> ch = es; sort(ch.begin(), ch.end());
                if (vistos.insert(ch).second) ciclos.push_back(es);
                return;
            }
            for (auto [y, e] : viz[x]) if (y > s && find(cam.begin(), cam.end(), y) == cam.end()) { cam.push_back(y); anda(s, L); cam.pop_back(); }
        };
        for (int L = soHex ? 6 : 4; L <= 6; L += 2) for (int s = 0; s < V; s++) { cam = {s}; anda(s, L); }
    }

    vector<array<int,2>> nb;
    if (!semente(nb)) { printf("%dx%d sem semente\n", R, C); return 0; }
    auto vetorDe = [&](const vector<array<int,2>>& t) { Vet x; for (int v = 0; v < V; v++) for (int k = 0; k < 2; k++) if (v < t[v][k]) x[aresta(v, t[v][k])] = 1; return x; };
    Vet T = vetorDe(nb);
    Base B(E);
    auto t0 = chrono::steady_clock::now();
    long aceitos = 0, desdeNovo = 0, sementes = 1;
    auto tempo = [&] { return chrono::duration<double>(chrono::steady_clock::now() - t0).count(); };
    while (1 + B.posto < cotaSup && tempo() < lim) {
        if (desdeNovo > 300000) { if (semente(nb)) { T = vetorDe(nb); sementes++; } desdeNovo = 0; }
        desdeNovo++;
        const auto& q = ciclos[rng() % ciclos.size()];
        int L = q.size(); bool alt = true;
        for (int i = 0; i < L && alt; i++) alt = T[q[i]] != T[q[(i + 1) % L]];
        if (!alt) continue;
        auto nb2 = nb;
        // remove as arestas do ciclo que estão no passeio, adiciona as outras
        for (int e : q) if (T[e]) { auto [u, v] = ar[e]; for (int w : {u, v}) { int o = w == u ? v : u; if (nb2[w][0] == o) nb2[w][0] = -1; else nb2[w][1] = -1; } }
        for (int e : q) if (!T[e]) { auto [u, v] = ar[e]; for (int w : {u, v}) { int o = w == u ? v : u; if (nb2[w][0] < 0) nb2[w][0] = o; else nb2[w][1] = o; } }
        if (!umCiclo(nb2)) continue;
        nb = nb2; Vet h; for (int e : q) { T.flip(e); h[e] = 1; }
        aceitos++;
        if (B.soma(h)) desdeNovo = 0;
    }
    int cotaInf = 1 + B.posto;
    printf("%2dx%-2d beta1=%d  cota_inf=%d  cota_sup=%d  deficit=[%d,%d]  forcadas=%d proibidas=%d  %s  (aceitos=%ld sementes=%ld %.1fs%s)\n",
           R, C, beta1, cotaInf, cotaSup, beta1 - cotaSup, beta1 - cotaInf, nF, nP,
           cotaInf == cotaSup ? "IGUAL" : "diferente", aceitos, sementes, tempo(), soHex ? " so hexagonos" : "");
}
