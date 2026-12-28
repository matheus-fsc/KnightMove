// cam2.c: conferencia das tabelas 2.1 a 2.4 da dissertacao de F. Otsuka (2022).
// Grafo do cavalo 6x6, coordenadas da dissertacao: v(x,y), x coluna, y linha, 1..6.
//  modo 1: numero de caminhos hamiltonianos de s a t;
//  modo 2: numero de pares disjuntos (alfa de a1 a a2, beta de b1 a b2) que cobrem as 36 casas.
//          Caminhos de uma casa (a1 == a2 ou b1 == b2) sao permitidos, como na dissertacao.
// Implementado como um caminho so: alfa, depois um salto virtual a2 -> b1, depois beta.
// Poda: casa livre que nao e o alvo atual precisa de >= 2 vizinhos disponiveis.
// Uso: cam2 1 xs ys xt yt | cam2 2 xa1 ya1 xa2 ya2 xb1 yb1 xb2 yb2
#include <stdio.h>
#include <stdlib.h>
#define N 36
int adj[N][8], deg[N], vis[N], alvo, B1=-1, B2=-1, modo;
long long cnt;
int id(int x,int y){return (y-1)*6+(x-1);}
int livres(int u){int c=0;for(int i=0;i<deg[u];i++)c+=(vis[adj[u][i]]!=1);return c;}
int ok(int cab){
  for(int u=0;u<N;u++) if(vis[u]!=1){
    int c=livres(u); for(int i=0;i<deg[u];i++) if(adj[u][i]==cab) c++;
    int precisa = (u==alvo || (modo==2 && alvo!=B2 && (u==B1||u==B2)))?1:2;
    if(modo==2 && alvo!=B2 && B1==B2 && u==B1) precisa=0;
    if(c<precisa) return 0;
  }
  return 1;
}
void dfs(int v,int k){
  if(v==alvo){
    if(modo==2 && alvo!=B2){ // fim de alfa: comeca beta
      if(vis[B1]!=2) return;
      int a2=alvo; vis[B1]=1; vis[B2]=0; alvo=B2;
      if(B1==B2){ vis[B1]=1; if(k+1==N) cnt++; }
      else if(ok(B1)) dfs(B1,k+1);
      vis[B1]=2; vis[B2]=2; alvo=a2;
      return;
    }
    if(k==N) cnt++; return;
  }
  if(!ok(v)) return;
  for(int i=0;i<deg[v];i++){int w=adj[v][i]; if(vis[w]) continue;
    vis[w]=1; dfs(w,k+1); vis[w]=0;}
}
int main(int c,char**a){
  int D[8][2]={{1,2},{2,1},{-1,2},{-2,1},{1,-2},{2,-1},{-1,-2},{-2,-1}};
  for(int x=1;x<=6;x++)for(int y=1;y<=6;y++){int v=id(x,y);for(int d=0;d<8;d++){int X=x+D[d][0],Y=y+D[d][1];if(X>=1&&X<=6&&Y>=1&&Y<=6)adj[v][deg[v]++]=id(X,Y);}}
  modo=atoi(a[1]); int s=id(atoi(a[2]),atoi(a[3])); int t=id(atoi(a[4]),atoi(a[5]));
  if(modo==2){B1=id(atoi(a[6]),atoi(a[7])); B2=id(atoi(a[8]),atoi(a[9]));
    if(s==B1||s==B2||t==B1||t==B2){puts("0");return 0;}
    vis[B1]=2; vis[B2]=2;}
  alvo=t; vis[s]=1;
  if(s==t && modo==2){ vis[B1]=1; vis[B2]=0; alvo=B2;
    if(B1==B2){ if(2==N) cnt++; } else if(ok(B1)) dfs(B1,2); }
  else if(s==t){ if(N==1) cnt++; }
  else dfs(s,1);
  printf("%lld\n",cnt);
}
