// enumera_ret.cpp: enumeração exata dos passeios fechados do cavalo em R x C.
// Cada passeio não orientado sai uma vez, como lista de ids de aresta (texto).
// A primeira linha traz "R C V E N"; depois as E arestas "u v" (casa = r*C+c);
// depois uma linha por passeio com os E bits em hexadecimal (bit i = aresta i).
// Uso: enumera_ret R C saida.txt
// Escrito para a auditoria de 24/12/2026.
#include <bits/stdc++.h>
using namespace std;
int R, C, V, E;
vector<pair<int,int>> ar; vector<vector<pair<int,int>>> viz; vector<vector<char>> adj;
vector<int> cam, livres; vector<char> usado; vector<vector<int>> saida; long total = 0;
int s0;
void grava() {
    vector<int> es;
    for (int i = 0; i < V; i++) { int a = cam[i], b = cam[(i + 1) % V];
        for (auto [y, e] : viz[a]) if (y == b) es.push_back(e); }
    saida.push_back(es); total++;
}
void dfs() {
    int x = cam.back();
    if ((int)cam.size() == V) { if (adj[x][s0] && cam[1] < x) grava(); return; }
    for (auto [y, e] : viz[x]) if (!usado[y]) {
        usado[y] = 1; cam.push_back(y);
        for (auto [z, f] : viz[y]) livres[z]--;
        bool ok = true;
        // casas não visitadas vizinhas de x perderam x como ponta: precisam de 2 opções
        for (auto [z, f] : viz[x]) if (!usado[z]) {
            int op = livres[z] + adj[z][y] + adj[z][s0];
            if (op < 2) { ok = false; break; }
        }
        if (ok) dfs();
        for (auto [z, f] : viz[y]) livres[z]++;
        cam.pop_back(); usado[y] = 0;
    }
}
int main(int argc, char** argv) {
    R = atoi(argv[1]); C = atoi(argv[2]); V = R * C; viz.assign(V, {}); adj.assign(V, vector<char>(V, 0));
    for (int r = 0; r < R; r++) for (int c = 0; c < C; c++) for (int dr = -2; dr <= 2; dr++) for (int dc = -2; dc <= 2; dc++) {
        if (abs(dr * dc) != 2) continue; int r2 = r + dr, c2 = c + dc;
        if (r2 < 0 || r2 >= R || c2 < 0 || c2 >= C) continue;
        int u = r * C + c, v = r2 * C + c2; if (u > v) continue;
        int id = ar.size(); ar.push_back({u, v}); viz[u].push_back({v, id}); viz[v].push_back({u, id}); adj[u][v] = adj[v][u] = 1;
    }
    E = ar.size(); usado.assign(V, 0); livres.assign(V, 0);
    for (int v = 0; v < V; v++) livres[v] = viz[v].size();
    s0 = 0; usado[0] = 1; cam = {0}; for (auto [z, f] : viz[0]) livres[z]--;
    dfs();
    FILE* f = fopen(argv[3], "w");
    fprintf(f, "%d %d %d %d %ld\n", R, C, V, E, total);
    for (auto [u, v] : ar) fprintf(f, "%d %d\n", u, v);
    for (auto& es : saida) {
        vector<unsigned> w((E + 31) / 32, 0); for (int e : es) w[e / 32] |= 1u << (e % 32);
        for (int i = (int)w.size() - 1; i >= 0; i--) fprintf(f, "%08x", w[i]); fprintf(f, "\n");
    }
    fclose(f); printf("%dx%d: %ld passeios fechados\n", R, C, total);
}
