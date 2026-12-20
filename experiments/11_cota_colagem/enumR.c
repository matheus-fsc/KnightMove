// Enumera os ciclos hamiltonianos (fechados, não direcionados) do cavalo R x C e conta os que contêm
// todas as arestas forçadas dadas. Independente do tmE: busca em profundidade simples, sem matriz de transferência.
// uso: enumR R C [r1 c1 r2 c2]...
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
int R,C,V,deg[128],adj[128][8],vis[128],path[129],fimA,nf,fa[8],fb[8]; long tot=0,com=0;
static int tem(int u,int w){for(int i=0;i<deg[u];i++) if(adj[u][i]==w) return 1; return 0;}
static void fecha(void){
  tot++; int ok=1;
  for(int k=0;k<nf&&ok;k++){int achou=0;
    for(int j=0;j<V;j++){int a=path[j],b=path[(j+1)%V]; if((a==fa[k]&&b==fb[k])||(a==fb[k]&&b==fa[k])){achou=1;break;}}
    ok=achou;}
  com+=ok;
}
static void dfs(int u,int k){
  if(k==V){ if(u==fimA) fecha(); return; }
  for(int i=0;i<deg[u];i++){int w=adj[u][i]; if(vis[w]) continue; if(w==fimA&&k!=V-1) continue;
    vis[w]=1; path[k]=w; int ok=1;
    for(int j=0;j<deg[w]&&ok;j++){int x=adj[w][j]; if(!vis[x]&&x!=fimA){int c=0;
        for(int t=0;t<deg[x];t++){int y=adj[x][t]; if(!vis[y]||y==w) c++;} if(c<2) ok=0;}}
    if(ok) dfs(w,k+1); vis[w]=0; }
}
int main(int argc,char**argv){R=atoi(argv[1]);C=atoi(argv[2]);V=R*C;
  int dr[8]={1,2,2,1,-1,-2,-2,-1},dc[8]={2,1,-1,-2,-2,-1,1,2};
  for(int r=0;r<R;r++)for(int c=0;c<C;c++){int u=r*C+c;for(int d=0;d<8;d++){int a=r+dr[d],b=c+dc[d];
     if(a>=0&&a<R&&b>=0&&b<C) adj[u][deg[u]++]=a*C+b;}}
  for(int a=3;a+3<argc;a+=4){fa[nf]=atoi(argv[a])*C+atoi(argv[a+1]); fb[nf]=atoi(argv[a+2])*C+atoi(argv[a+3]);
     if(!tem(fa[nf],fb[nf])){fprintf(stderr,"porta %d não é aresta do cavalo\n",nf);return 1;} nf++;}
  // canto 0 tem grau 2: sai por adj[0][0], volta por adj[0][1] -> cada ciclo não direcionado uma vez
  fimA=adj[0][1]; vis[0]=1; path[0]=0; vis[adj[0][0]]=1; path[1]=adj[0][0]; dfs(adj[0][0],2);
  printf("%dx%d: ciclos=%ld  com as %d arestas forçadas=%ld\n",R,C,tot,nf,com); return 0;}
