// gen_cil.c — transições da matriz de transferência de 2-FATORES num cilindro (linhas mod h, colunas = tempo)
// para um conjunto qualquer de direções de aresta (dc, dr), dc ∈ {0,1,2} (dc=0: aresta vertical na coluna nova).
// Estado = graus (0,1,2) das P últimas colunas (P = max dc, ou 1 se só há dc ≤ 1). Ao entrar a coluna c+1:
//   fase 1: a coluna mais velha (que sai da janela) recebe suas arestas dc=P para a coluna nova e precisa fechar grau 2;
//   fase 2: (se P=2) a coluna do meio recebe arestas dc=1 para a coluna nova (grau ≤ 2);
//   fase 3: arestas verticais (dc=0, dr>0) dentro da coluna nova (grau ≤ 2).
// Saída binária: int64 n; registros {int32 s, int32 s', uint8 cnt[ndir]} (contagem de arestas por direção).
// Uso: ./gen_cil modelo h arquivo     modelo ∈ {cavalo, quadrada, rei, triangular}
// Poda: não emite transições para estados com vértice que não pode mais fechar grau 2 (só muda a rede quadrada).
// Codificação do estado: dígito (j*h + r) = grau da linha r na j-ésima coluna da janela (j=0 a mais velha).
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static int h, P, ndir, dc[8], dr[8]; static long S;
static int deg[3][32];           // deg[j][r]: j=0..P-1 janela atual, j=P coluna nova
static int cnt[8];   // cnt[6], cnt[7]: arestas verticais (dc=0) com linha de baixo r par / ímpar (para a torção)
typedef struct { int s, sp; unsigned char k[8]; } Rec;
static Rec *buf; static long nb = 0, cap = 0; static long s_atual;
static int pares[64][3], np_;    // lista de (dir, linha) para as fases
static int nf_all, nf_P;   // nº de direções para a frente (dc>=1) e com dc==P
static void emite(void){
  // poda: vértice que não consegue mais chegar a grau 2 com as arestas futuras possíveis
  for (int r = 0; r < h; r++) { if (deg[P][r] + nf_all < 2) return; if (P == 2 && deg[1][r] + nf_P < 2) return; }
  long sp = 0;
  for (int j = P; j >= 1; j--) for (int r = h - 1; r >= 0; r--) sp = sp * 3 + deg[j][r];
  if (nb == cap) { cap = cap ? cap * 2 : 1 << 20; buf = realloc(buf, cap * sizeof(Rec)); }
  buf[nb].s = (int)s_atual; buf[nb].sp = (int)sp; for (int i = 0; i < 8; i++) buf[nb].k[i] = (i < ndir || i >= 6) ? cnt[i] : 0; nb++;
}
static void fase3(int r, int i);
static void fase2(int r, int i);
// fase 1: vértice r da coluna mais velha (j=0), direção i (dc==P)
static void fase1(int r, int i){
  if (r == h) { if (P == 2) fase2(0, 0); else fase3(0, 0); return; }
  if (i == ndir) { if (deg[0][r] == 2) fase1(r + 1, 0); return; }
  fase1(r, i + 1);                                   // sem a aresta
  if (dc[i] != P) return;
  int t = ((r + dr[i]) % h + h) % h;
  if (deg[0][r] < 2 && deg[P][t] < 2) { deg[0][r]++; deg[P][t]++; cnt[i]++; fase1(r, i + 1); deg[0][r]--; deg[P][t]--; cnt[i]--; }
}
// fase 2: vértice r da coluna do meio (j=1), direção i (dc==1), só quando P==2
static void fase2(int r, int i){
  if (r == h) { fase3(0, 0); return; }
  if (i == ndir) { fase2(r + 1, 0); return; }
  fase2(r, i + 1);
  if (dc[i] != 1) return;
  int t = ((r + dr[i]) % h + h) % h;
  if (deg[1][r] < 2 && deg[P][t] < 2) { deg[1][r]++; deg[P][t]++; cnt[i]++; fase2(r, i + 1); deg[1][r]--; deg[P][t]--; cnt[i]--; }
}
// fase 3: arestas verticais na coluna nova
static void fase3(int r, int i){
  if (r == h) { emite(); return; }
  if (i == ndir) { fase3(r + 1, 0); return; }
  fase3(r, i + 1);
  if (dc[i] != 0) return;
  int t = ((r + dr[i]) % h + h) % h;
  int pr = (dr[i] > 0 ? r : t) % 2;   // paridade da linha de baixo da aresta
  if (deg[P][r] < 2 && deg[P][t] < 2) { deg[P][r]++; deg[P][t]++; cnt[i]++; cnt[6 + pr]++; fase3(r, i + 1); deg[P][r]--; deg[P][t]--; cnt[i]--; cnt[6 + pr]--; }
}
int main(int argc, char **argv){
  if (argc < 4) { fprintf(stderr, "uso: modelo h arquivo\n"); return 1; }
  h = atoi(argv[2]);
  if (!strcmp(argv[1], "cavalo")) { int a[][2] = {{2,1},{2,-1},{1,2},{1,-2}}; ndir = 4; for (int i = 0; i < 4; i++){dc[i]=a[i][0];dr[i]=a[i][1];} }
  else if (!strcmp(argv[1], "quadrada")) { int a[][2] = {{1,0},{0,1}}; ndir = 2; for (int i = 0; i < 2; i++){dc[i]=a[i][0];dr[i]=a[i][1];} }
  else if (!strcmp(argv[1], "rei")) { int a[][2] = {{1,0},{0,1},{1,1},{1,-1}}; ndir = 4; for (int i = 0; i < 4; i++){dc[i]=a[i][0];dr[i]=a[i][1];} }
  else if (!strcmp(argv[1], "triangular")) { int a[][2] = {{1,0},{0,1},{1,1}}; ndir = 3; for (int i = 0; i < 3; i++){dc[i]=a[i][0];dr[i]=a[i][1];} }
  else { fprintf(stderr, "modelo desconhecido\n"); return 1; }
  P = 1; for (int i = 0; i < ndir; i++) if (dc[i] > P) P = dc[i];
  S = 1; for (int i = 0; i < P * h; i++) S *= 3;
  nf_all = nf_P = 0; for (int i = 0; i < ndir; i++) { if (dc[i] >= 1) nf_all++; if (dc[i] == P) nf_P++; }
  for (s_atual = 0; s_atual < S; s_atual++) {
    long q = s_atual; for (int j = 0; j < P; j++) for (int r = 0; r < h; r++) { deg[j][r] = q % 3; q /= 3; }
    memset(deg[P], 0, sizeof deg[P]); memset(cnt, 0, sizeof cnt);
    fase1(0, 0);
  }
  FILE *f = fopen(argv[3], "wb"); fwrite(&nb, sizeof nb, 1, f); fwrite(&ndir, sizeof ndir, 1, f); fwrite(buf, sizeof(Rec), nb, f); fclose(f);
  fprintf(stderr, "%s h=%d P=%d estados=%ld transicoes=%ld\n", argv[1], h, P, S, nb);
  return 0;
}
