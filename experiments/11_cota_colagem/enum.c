// Enumera ciclos hamiltonianos (fechados, nao direcionados) do cavalo n x n.
// Saida binaria: para cada ciclo, mascara de arestas em 2 x uint64 (E <= 128).
#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include <stdlib.h>
int n,V,E; int adj[400][8],deg[400],eid[400][400];
int vis[400],path[400]; long cnt=0; FILE*out; int fimA;
static int avail(int u){int c=0;for(int i=0;i<deg[u];i++){int w=adj[u][i];if(!vis[w]||w==0)c++;}return c;}
void dfs(int u,int k){
  if(k==V){ // fecha em 0 pelo vizinho fimA
    for(int i=0;i<deg[u];i++) if(adj[u][i]==0 && u==fimA){
      uint64_t m[2]={0,0}; path[k]=0;
      for(int j=0;j<V;j++){int e=eid[path[j]][path[j+1]]; m[e>>6]|=1ULL<<(e&63);}
      fwrite(m,8,2,out); cnt++; }
    return; }
  for(int i=0;i<deg[u];i++){int w=adj[u][i]; if(vis[w]) continue;
    if(w==fimA && k!=V-1) continue;
    vis[w]=1; path[k]=w;
    // poda: todo nao visitado (exceto fimA) precisa de >=2 vizinhos livres-ou-ponta
    int ok=1; for(int j=0;j<deg[w]&&ok;j++){int x=adj[w][j]; if(!vis[x]&&x!=fimA){int c=0;
        for(int t=0;t<deg[x];t++){int y=adj[x][t]; if(!vis[y]||y==w) c++;} if(c<2) ok=0;}}
    if(ok) dfs(w,k+1);
    vis[w]=0; }
}
int main(int c,char**v){ n=atoi(v[1]); V=n*n; int dx[8]={1,2,2,1,-1,-2,-2,-1},dy[8]={2,1,-1,-2,-2,-1,1,2};
  memset(eid,-1,sizeof eid);
  for(int x=0;x<n;x++)for(int y=0;y<n;y++){int u=x*n+y; for(int d=0;d<8;d++){int a=x+dx[d],b=y+dy[d];
     if(a>=0&&a<n&&b>=0&&b<n){adj[u][deg[u]++]=a*n+b;}}}
  for(int u=0;u<V;u++)for(int i=0;i<deg[u];i++){int w=adj[u][i]; if(u<w){eid[u][w]=eid[w][u]=E++;}}
  out=fopen(v[2],"wb");
  // canto 0 tem grau 2: o ciclo passa pelos dois vizinhos; fixa ida por adj[0][0] e volta por adj[0][1]
  fimA=adj[0][1]; vis[0]=1; path[0]=0; vis[adj[0][0]]=1; path[1]=adj[0][0];
  dfs(adj[0][0],2); fclose(out);
  fprintf(stderr,"n=%d V=%d E=%d ciclos=%ld\n",n,V,E,cnt); return 0; }
