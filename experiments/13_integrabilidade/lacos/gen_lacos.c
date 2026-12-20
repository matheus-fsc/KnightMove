// gen_lacos.c — matriz de transferência do modelo de laços O(n) (2-fatores com peso n por ciclo) do CAVALO
// no cilindro (linhas mod h, colunas = tempo), em base de CONECTIVIDADE, setor de 0 defeitos.
// Estado: janela de 2 colunas (j=0 a mais velha, j=1), 2h casas; cada casa tem grau 0/1/2 e, se grau 1,
// o parceiro (a outra ponta do seu caminho aberto). Código da casa: 0, 2 (graus) ou 3+parceiro (grau 1).
// Coluna nova (j=2): fase 1 = arestas dc=2 de j=0 (que precisa fechar grau 2), fase 2 = arestas dc=1 de j=1.
// Ao ligar duas pontas do mesmo caminho fecha-se um laço: conta k[4] (peso n^k[4] aplicado depois).
// BFS a partir do vácuo (todas as casas com grau 2, nenhum fio aberto): só estados alcançáveis, 0 defeitos.
// Saída: <base>.bin = int64 nt; int32 ns; int32 h; registros {int32 s, int32 s', uint8 k[8]}
//        (k[0..3] arestas por direção, k[4] laços fechados);  <base>.est = ns × 2h bytes (códigos das casas).
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
static int h, n2; static const int dcs[4] = {2, 2, 1, 1}, drs[4] = {1, -1, 2, -2};
typedef struct { int s, sp; unsigned char k[8]; } Rec;
static Rec *buf; static long nb = 0, cap = 0;
// tabela hash de estados (chave = códigos de 4 bits empacotados)
static uint64_t *chave; static int *idv; static long hcap = 1 << 24; static int ns = 0; static uint64_t *lista; static long lcap = 0;
static int busca(uint64_t k){
  uint64_t x = k * 0x9E3779B97F4A7C15ull; long i = (long)(x >> 40) & (hcap - 1);
  while (idv[i] >= 0) { if (chave[i] == k) return idv[i]; i = (i + 1) & (hcap - 1); }
  if (ns >= hcap / 2) { fprintf(stderr, "tabela cheia\n"); exit(1); }
  chave[i] = k; idv[i] = ns; if (ns == lcap) { lcap = lcap ? lcap * 2 : 1 << 16; lista = realloc(lista, lcap * 8); } lista[ns] = k; return ns++;
}
static int g[3][16], pa[3][16];   // grau e parceiro (índice global j*h+r) das casas da janela + coluna nova
static int cnt[5], s_atual;
static void liga(int u, int v){    // aresta u–v (índices globais), atualiza conectividade
  int ju = u / h, ru = u % h, jv = v / h, rv = v % h;
  int du = g[ju][ru], dv = g[jv][rv];
  if (du == 0 && dv == 0) { pa[ju][ru] = v; pa[jv][rv] = u; }
  else if (du == 1 && dv == 0) { int a = pa[ju][ru]; pa[jv][rv] = a; pa[a / h][a % h] = v; }
  else if (du == 0 && dv == 1) { int a = pa[jv][rv]; pa[ju][ru] = a; pa[a / h][a % h] = u; }
  else { int a = pa[ju][ru], b = pa[jv][rv];
    if (a == v) cnt[4]++;                                  // fechou um laço
    else { pa[a / h][a % h] = b; pa[b / h][b % h] = a; } }
  g[ju][ru]++; g[jv][rv]++;
}
static void emite(void){
  for (int r = 0; r < h; r++) { if (g[2][r] + 4 < 2) return; if (g[1][r] + 2 < 2) return; }  // (nunca poda no cavalo)
  uint64_t k = 0;
  for (int j = 2; j >= 1; j--) for (int r = h - 1; r >= 0; r--) {
    int c = g[j][r] == 1 ? 3 + (pa[j][r] - h) : g[j][r];  // desloca: coluna 1 -> 0, 2 -> 1
    k = (k << 4) | (uint64_t)c; }
  int sp = busca(k);
  if (nb == cap) { cap = cap ? cap * 2 : 1 << 22; buf = realloc(buf, cap * sizeof(Rec)); }
  buf[nb].s = s_atual; buf[nb].sp = sp; memset(buf[nb].k, 0, 8); for (int i = 0; i < 5; i++) buf[nb].k[i] = cnt[i]; nb++;
}
typedef struct { int g[3][16], pa[3][16], cnt[5]; } Salvo;
static void salva(Salvo *z){ memcpy(z->g, g, sizeof g); memcpy(z->pa, pa, sizeof pa); memcpy(z->cnt, cnt, sizeof cnt); }
static void restaura(Salvo *z){ memcpy(g, z->g, sizeof g); memcpy(pa, z->pa, sizeof pa); memcpy(cnt, z->cnt, sizeof cnt); }
static void fase2(int r, int i);
static void fase1(int r, int i){
  if (r == h) { fase2(0, 0); return; }
  if (i == 4) { if (g[0][r] == 2) fase1(r + 1, 0); return; }
  fase1(r, i + 1);
  if (dcs[i] != 2) return;
  int t = ((r + drs[i]) % h + h) % h;
  if (g[0][r] < 2 && g[2][t] < 2) { Salvo z; salva(&z); liga(0 * h + r, 2 * h + t); cnt[i]++; fase1(r, i + 1); restaura(&z); }
}
static void fase2(int r, int i){
  if (r == h) { emite(); return; }
  if (i == 4) { fase2(r + 1, 0); return; }
  fase2(r, i + 1);
  if (dcs[i] != 1) return;
  int t = ((r + drs[i]) % h + h) % h;
  if (g[1][r] < 2 && g[2][t] < 2) { Salvo z; salva(&z); liga(1 * h + r, 2 * h + t); cnt[i]++; fase2(r, i + 1); restaura(&z); }
}
int main(int argc, char **argv){
  if (argc < 3) { fprintf(stderr, "uso: h base\n"); return 1; }
  h = atoi(argv[1]); n2 = 2 * h;
  chave = malloc(hcap * 8); idv = malloc(hcap * sizeof(int)); memset(idv, -1, hcap * sizeof(int));
  uint64_t vac = 0; for (int i = 0; i < n2; i++) vac = (vac << 4) | 2; busca(vac);
  for (s_atual = 0; s_atual < ns; s_atual++) {                  // BFS
    uint64_t k = lista[s_atual];
    for (int j = 0; j < 2; j++) for (int r = 0; r < h; r++) {
      int c = (k >> (4 * (j * h + r))) & 15;
      if (c >= 3) { g[j][r] = 1; pa[j][r] = c - 3; } else { g[j][r] = c; pa[j][r] = -1; } }
    for (int r = 0; r < h; r++) { g[2][r] = 0; pa[2][r] = -1; }
    memset(cnt, 0, sizeof cnt); fase1(0, 0);
  }
  char nome[512]; snprintf(nome, sizeof nome, "%s.bin", argv[2]);
  FILE *f = fopen(nome, "wb"); fwrite(&nb, 8, 1, f); fwrite(&ns, 4, 1, f); fwrite(&h, 4, 1, f); fwrite(buf, sizeof(Rec), nb, f); fclose(f);
  snprintf(nome, sizeof nome, "%s.est", argv[2]); f = fopen(nome, "wb");
  for (int s = 0; s < ns; s++) for (int i = 0; i < n2; i++) { unsigned char c = (lista[s] >> (4 * i)) & 15; fwrite(&c, 1, 1, f); }
  fclose(f);
  fprintf(stderr, "cavalo-lacos h=%d estados=%d transicoes=%ld\n", h, ns, nb);
  return 0;
}
