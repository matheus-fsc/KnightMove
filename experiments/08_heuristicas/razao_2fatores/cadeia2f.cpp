// cadeia2f.cpp: fração de 2-fatores que são passeios (um ciclo só), por uma
// cadeia de flips sobre 2-FATORES do grafo do cavalo R x C.
//
// Estado: um 2-fator (cada casa com 2 vizinhos). Proposta: sorteia um ciclo
// de comprimento 4 ou 6 do grafo; se ele alterna (arestas dentro/fora), troca.
// O resultado é sempre um 2-fator, a proposta é simétrica, então a
// distribuição estacionária é uniforme na componente do grafo de flips que
// contém o estado inicial. A conexidade desse grafo de flips sobre 2-fatores
// NÃO está provada; a validação é contra contagens exatas (dp2f + contagem de
// passeios) nos tabuleiros em que elas existem.
//
// Observável: o 2-fator tem um ciclo só? Média = r = N_passeios / N_2fatores.
// Erro: lotes (média por lote; desvio padrão entre lotes / sqrt(lotes)).
// Uso: cadeia2f R C propostas a_cada lotes semente
// Escrito para a auditoria de 24/12/2026.
#include <bits/stdc++.h>
using namespace std;
int R, C, V;
vector<vector<int>> viz;
map<pair<int,int>,int> idA; vector<pair<int,int>> ar;
int main(int argc, char** argv) {
    R = atoi(argv[1]); C = atoi(argv[2]); long P = atol(argv[3]); long cada = atol(argv[4]); int nl = atoi(argv[5]);
    mt19937_64 rng(atoll(argv[6]));
    V = R * C; viz.assign(V, {});
    for (int r = 0; r < R; r++) for (int c = 0; c < C; c++) for (int dr = -2; dr <= 2; dr++) for (int dc = -2; dc <= 2; dc++) {
        if (abs(dr * dc) != 2) continue; int r2 = r + dr, c2 = c + dc; if (r2 < 0 || r2 >= R || c2 < 0 || c2 >= C) continue;
        int u = r * C + c, v = r2 * C + c2; viz[u].push_back(v); if (u < v) { idA[{u, v}] = ar.size(); ar.push_back({u, v}); }
    }
    int E = ar.size();
    auto id = [&](int u, int v) { return idA[{min(u, v), max(u, v)}]; };
    // ciclos de 4 e 6 (listas de vértices), sem repetição
    vector<vector<int>> cic; set<vector<int>> vistos; vector<int> cam;
    function<void(int,int)> anda = [&](int s, int L) {
        int x = cam.back();
        if ((int)cam.size() == L) {
            if (!idA.count({min(x, s), max(x, s)}) || cam[1] > cam.back()) return;
            vector<int> k = cam; sort(k.begin(), k.end()); if (vistos.insert(k).second) cic.push_back(cam); return;
        }
        for (int y : viz[x]) if (y > s && find(cam.begin(), cam.end(), y) == cam.end()) { cam.push_back(y); anda(s, L); cam.pop_back(); }
    };
    for (int L = 4; L <= 6; L += 2) for (int s = 0; s < V; s++) { cam = {s}; anda(s, L); }
    // estado inicial: um 2-fator qualquer achado por emparelhamento? usa um passeio por DFS simples
    vector<char> dentro(E, 0);
    {
        vector<int> o; vector<char> u(V, 0); long nos = 0;
        function<bool()> dfs = [&]() -> bool {
            if (++nos > 2000000) return false;
            int x = o.back(); if ((int)o.size() == V) return idA.count({min(x, o[0]), max(x, o[0])}) > 0;
            vector<pair<long,int>> cd; for (int y : viz[x]) if (!u[y]) { int g = 0; for (int z : viz[y]) g += !u[z]; cd.push_back({g * 1000000L + (long)(rng() % 1000000), y}); }
            sort(cd.begin(), cd.end());
            for (auto [p, y] : cd) { o.push_back(y); u[y] = 1; if (dfs()) return true; u[y] = 0; o.pop_back(); }
            return false;
        };
        bool ok = false;
        for (int t = 0; t < 10000 && !ok; t++) { o = {(int)(rng() % V)}; fill(u.begin(), u.end(), 0); u[o[0]] = 1; nos = 0; ok = dfs(); }
        if (!ok) { printf("sem estado inicial\n"); return 0; }
        for (int i = 0; i < V; i++) dentro[id(o[i], o[(i + 1) % V])] = 1;
    }
    vector<array<int,2>> nb(V, {-1, -1});
    for (int e = 0; e < E; e++) if (dentro[e]) { auto [a, b] = ar[e]; nb[a][nb[a][0] < 0 ? 0 : 1] = b; nb[b][nb[b][0] < 0 ? 0 : 1] = a; }
    vector<int> marca(V, 0); int geracao = 0;
    auto nCiclos = [&]() {
        geracao++; int k = 0;
        for (int s = 0; s < V; s++) if (marca[s] != geracao) {
            k++; int ant = -1, x = s;
            do { marca[x] = geracao; int y = nb[x][0] != ant ? nb[x][0] : nb[x][1]; ant = x; x = y; } while (x != s);
        }
        return k;
    };
    vector<int> ce;
    auto flip = [&](const vector<int>& q) {
        int L = q.size(); ce.resize(L);
        for (int i = 0; i < L; i++) ce[i] = id(q[i], q[(i + 1) % L]);
        for (int i = 0; i < L; i++) if (dentro[ce[i]] == dentro[ce[(i + 1) % L]]) return false;
        for (int i = 0; i < L; i++) if (dentro[ce[i]]) { auto [a, b] = ar[ce[i]];
            if (nb[a][0] == b) nb[a][0] = -1; else nb[a][1] = -1; if (nb[b][0] == a) nb[b][0] = -1; else nb[b][1] = -1; }
        for (int i = 0; i < L; i++) if (!dentro[ce[i]]) { auto [a, b] = ar[ce[i]];
            if (nb[a][0] < 0) nb[a][0] = b; else nb[a][1] = b; if (nb[b][0] < 0) nb[b][0] = a; else nb[b][1] = a; }
        for (int i = 0; i < L; i++) dentro[ce[i]] ^= 1;
        return true;
    };
    for (long t = 0; t < P / 10; t++) flip(cic[rng() % cic.size()]); // aquecimento
    long porLote = P / nl; vector<double> mLote; double soma = 0; long n = 0; double mediaCic = 0;
    for (int l = 0; l < nl; l++) {
        long acerto = 0, amostras = 0;
        for (long t = 0; t < porLote; t++) {
            flip(cic[rng() % cic.size()]);
            if ((t + 1) % cada == 0) { int k = nCiclos(); acerto += (k == 1); amostras++; mediaCic += k; n++; }
        }
        mLote.push_back((double)acerto / amostras); soma += (double)acerto / amostras;
    }
    double m = soma / nl, v = 0; for (double x : mLote) v += (x - m) * (x - m); v /= (nl - 1);
    printf("%dx%d r=%.6f +- %.6f  (amostras=%ld, lotes=%d, ciclos medios por 2-fator=%.3f, ciclos de flip=%zu)\n",
           R, C, m, sqrt(v / nl), n, nl, mediaCic / n, cic.size());
}
