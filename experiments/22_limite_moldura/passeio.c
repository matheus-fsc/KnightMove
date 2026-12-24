// Acha um passeio fechado do cavalo num tabuleiro h x w (busca com Warnsdorff
// aleatorizado + reinicios). uso: passeio h w semente  -> imprime h*w casas na ordem.
#include <stdio.h>
#include <stdlib.h>
static int H, Wd, N, *vis, *path, nb[4096][8], nd[4096];
static long nos, lim;
static unsigned long long rs;
static unsigned rnd(void){ rs ^= rs << 13; rs ^= rs >> 7; rs ^= rs << 17; return (unsigned)rs; }
static int livres(int v){ int c=0; for(int i=0;i<nd[v];i++) if(!vis[nb[v][i]]) c++; return c; }
static int dfs(int v, int k){
  if (++nos > lim) return 0;
  if (k == N){ for(int i=0;i<nd[v];i++) if(nb[v][i]==path[0]) return 1; return 0; }
  int cand[8], key[8], m=0;
  for(int i=0;i<nd[v];i++){ int u=nb[v][i]; if(vis[u]) continue;
    cand[m]=u; key[m]=livres(u)*16 + (rnd()&15); m++; }
  // poda: vizinho do inicio precisa sobrar
  for(int a=0;a<m;a++) for(int b=a+1;b<m;b++) if(key[b]<key[a]){int t=key[a];key[a]=key[b];key[b]=t;t=cand[a];cand[a]=cand[b];cand[b]=t;}
  for(int a=0;a<m;a++){ int u=cand[a]; vis[u]=1; path[k]=u;
    if(dfs(u,k+1)) return 1; vis[u]=0; if(nos>lim) return 0; }
  return 0;
}
int main(int argc,char**argv){
  H=atoi(argv[1]); Wd=atoi(argv[2]); rs=strtoull(argv[3],0,10)*2654435761ULL+12345; N=H*Wd;
  int dr[8]={1,2,2,1,-1,-2,-2,-1}, dc[8]={2,1,-1,-2,-2,-1,1,2};
  for(int r=0;r<H;r++) for(int c=0;c<Wd;c++){ int v=r*Wd+c; nd[v]=0;
    for(int i=0;i<8;i++){int rr=r+dr[i],cc=c+dc[i]; if(rr>=0&&rr<H&&cc>=0&&cc<Wd) nb[v][nd[v]++]=rr*Wd+cc;}}
  vis=calloc(N,sizeof(int)); path=malloc(N*sizeof(int));
  for(int t=0;t<100000;t++){
    for(int i=0;i<N;i++) vis[i]=0;
    int s=rnd()%N; vis[s]=1; path[0]=s; nos=0; lim=20L*N;
    if(dfs(s,1)){ for(int i=0;i<N;i++) printf("%d ",path[i]); printf("\n"); return 0; }
  }
  return 1;
}
