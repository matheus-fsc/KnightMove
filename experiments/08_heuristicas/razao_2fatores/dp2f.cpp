// dp2f.cpp: número EXATO de 2-fatores (subgrafos geradores 2-regulares) do
// grafo do cavalo R x C, por programação dinâmica de perfil.
//
// Casas em ordem de coluna: (r,c) -> c*R + r. Ao processar a casa v, escolhe-se
// o subconjunto das arestas "para trás" (vizinhos já processados, nas colunas
// c-1 e c-2). Estado: graus (0,1,2) das últimas 2R+2 casas, em base 3. A casa
// que sai da janela, (r-2, c-2) em relação a v, não tem vizinho futuro e
// precisa ter grau 2.
// Saída: R C, o número exato (ou NA se passar de ~1e38), o valor em long double
// e a etiqueta exato/so_aproximado.
// Uso: dp2f R C      (use R <= C; memória cresce como 3^(2R+2) no pior caso)
// Escrito para a auditoria de 24/12/2026.
#include <bits/stdc++.h>
using namespace std;
typedef unsigned __int128 u128;
string dec(u128 x) { if (!x) return "0"; string s; while (x) { s += char('0' + (int)(x % 10)); x /= 10; } reverse(s.begin(), s.end()); return s; }

int main(int argc, char** argv) {
    int R = atoi(argv[1]), C = atoi(argv[2]);
    int W = 2 * R + 2, V = R * C;
    // potências de 3
    vector<uint64_t> p3(W + 1, 1); for (int i = 1; i <= W; i++) p3[i] = p3[i - 1] * 3;
    // estado: dígito i = grau da casa v-1-i (i = 0 é a mais recente)
    // contagem módulo 2^128 (exata se o total < 2^128) e, em paralelo, em long double
    // para saber a magnitude: os estados intermediários podem passar de 2^128 sem
    // problema, porque só há somas.
    unordered_map<uint64_t, pair<u128, long double>> cur, nxt; cur[0] = {1, 1.0L};
    for (int v = 0; v < V; v++) {
        int c = v / R, r = v % R;
        // vizinhos para trás: deslocamento d = v - u em [1, W-1]... só os que existem
        vector<int> tras;
        for (auto [dr, dc] : vector<pair<int,int>>{{-2, -1}, {-1, -2}, {1, -2}, {2, -1}}) {
            int r2 = r + dr, c2 = c + dc; if (r2 < 0 || r2 >= R || c2 < 0) continue;
            int u = c2 * R + r2; tras.push_back(v - u); // 1..2R+2
        }
        nxt.clear(); nxt.reserve(cur.size() * 2);
        int k = tras.size();
        for (auto& [st, cnt] : cur) {
            for (int msk = 0; msk < (1 << k); msk++) {
                int g = __builtin_popcount(msk); if (g > 2) continue;
                uint64_t s2 = st; bool ok = true;
                for (int j = 0; j < k && ok; j++) if (msk >> j & 1) {
                    int pos = tras[j] - 1; // dígito da casa u = v - tras[j]
                    int d = (s2 / p3[pos]) % 3; if (d == 2) ok = false; else s2 += p3[pos];
                }
                if (!ok) continue;
                // a casa que sai da janela (dígito W-1) precisa ter grau 2 (se existir)
                if (v - W >= 0) { int d = (s2 / p3[W - 1]) % 3; if (d != 2) continue; }
                uint64_t s3 = (s2 % p3[W - 1]) * 3 + g; // desloca e põe v com grau g
                auto& alvo = nxt[s3]; alvo.first += cnt.first; alvo.second += cnt.second;
            }
        }
        swap(cur, nxt);
    }
    // fim: as casas na janela precisam ter grau 2
    u128 tot = 0; long double totD = 0;
    for (auto& [st, cnt] : cur) {
        bool ok = true; uint64_t s = st;
        for (int i = 0; i < min(W, V); i++) { if (s % 3 != 2) { ok = false; break; } s /= 3; }
        if (ok) { tot += cnt.first; totD += cnt.second; }
    }
    // exato só se o total (pela conta em long double) for bem menor que 2^128
    bool exato = totD < 1e38L;
    printf("%d %d %s %.12Le %s\n", R, C, exato ? dec(tot).c_str() : "NA", totD, exato ? "exato" : "so_aproximado");
}
