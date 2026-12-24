/* hc.c — ciclos hamiltonianos do grafo do cavalo num bloco a×b, com arestas forcadas
 * e proibidas.  Exp. 20 (cota inferior de OBDD por conjunto enganador).
 *
 * Entrada (stdin):  a b
 *                   nf   (nf pares r1 c1 r2 c2 de arestas forcadas)
 *                   np   (np pares de arestas proibidas)
 * Modos:
 *   hc find SEED NODELIM            -> imprime um ciclo (sequencia de vertices r*b+c) ou "NONE"
 *   hc enum CUT TLIMIT_S            -> enumera todos os ciclos; aresta e "esquerda" se a maior
 *        coluna das pontas e <= CUT.  Chave = vetor de graus-esquerda dos vertices das colunas
 *        CUT-1 e CUT (base 3).  Imprime: total, completo(0/1), chaves distintas, e para cada
 *        chave distinta uma testemunha (ciclo).
 *   hc amostra CUT TLIMIT_S NOISE ARQ  -> reinicios aleatorios (Warnsdorff com ruido NOISE),
 *        mesma chave e mesmas testemunhas do modo enum, mas sem garantia de completude
 *        (so cota inferior para o numero de chaves).
 * Vertices de grau 2 no bloco tem as duas arestas forcadas automaticamente.
 * O vertice inicial e o canto (0,0) (grau 2): cada ciclo nao orientado aparece uma vez.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
#include <stdint.h>

#define MAXV 256
static int A, B, N;
static int nb[MAXV][8], dg[MAXV];
static int fc[MAXV], fp[MAXV][2];
static unsigned char banned[MAXV][MAXV];
static int vis[MAXV], path[MAXV];
static int s0, endv;           /* inicio e vertice final obrigatorio */
static long long nodes, nodelim, total;
static int mode_enum, CUT;
static unsigned char *seen; static long long nkeys; static FILE *wit;
static clock_t t0; static double tlim; static int aborted;
static uint64_t rng = 88172645463325252ULL;
static uint64_t xr(void){ rng ^= rng<<13; rng ^= rng>>7; rng ^= rng<<17; return rng; }

static int adj(int u, int v){ for(int k=0;k<dg[u];k++) if(nb[u][k]==v) return 1; return 0; }
static int isforced(int u,int v){ for(int k=0;k<fc[u];k++) if(fp[u][k]==v) return 1; return 0; }
static void addforced(int u,int v){
  if(isforced(u,v)) return;
  if(fc[u]>=2||fc[v]>=2){ fprintf(stderr,"forcadas demais em %d ou %d\n",u,v); exit(2);}
  fp[u][fc[u]++]=v; fp[v][fc[v]++]=u;
}

static void record(void){
  /* chave */
  int deg[MAXV]; memset(deg,0,sizeof(int)*N);
  for(int i=0;i<N;i++){ int u=path[i], v=path[(i+1)%N];
    int cu=u%B, cv=v%B, mc = cu>cv?cu:cv;
    if(mc<=CUT){ deg[u]++; deg[v]++; } }
  uint64_t key=0;
  for(int c=CUT-1;c<=CUT;c++) for(int r=0;r<A;r++){ key = key*3 + (c>=0&&c<B? deg[r*B+c]:0); }
  if(!seen[key]){ seen[key]=1; nkeys++;
    fprintf(wit,"%llu",(unsigned long long)key);
    for(int i=0;i<N;i++) fprintf(wit," %d",path[i]); fprintf(wit,"\n"); }
}

static int found; static int noise=15;
static void dfs(int pos, int prev, int cur){
  if(aborted||found) return;
  nodes++;
  if(mode_enum){ if((nodes&0xFFFFF)==0 && (double)(clock()-t0)/CLOCKS_PER_SEC>tlim){aborted=1;return;} }
  else if(nodes>nodelim){ aborted=1; return; }
  if(pos==N-1){
    if(cur!=endv) return;
    for(int k=0;k<fc[cur];k++) if(fp[cur][k]!=prev && fp[cur][k]!=s0) return;
    if(banned[cur][s0]) return;
    if(mode_enum){ total++; record(); } else found=1;
    return;
  }
  /* saida obrigatoria */
  int must=-1;
  for(int k=0;k<fc[cur];k++) if(fp[cur][k]!=prev){ if(must>=0) return; must=fp[cur][k]; }
  int cand[8], nc=0, score[8];
  for(int k=0;k<dg[cur];k++){
    int x=nb[cur][k];
    if(vis[x]||banned[cur][x]) continue;
    if(x==endv && pos!=N-2) continue;
    if(must>=0 && x!=must) continue;
    if(fc[x]==2 && !isforced(x,cur)) continue;
    cand[nc++]=x;
  }
  if(!mode_enum){
    for(int i=0;i<nc;i++){ int x=cand[i], f=0; for(int k=0;k<dg[x];k++){int w=nb[x][k]; if(!vis[w]&&w!=cur&&!banned[x][w]) f++;} score[i]=f*16+(int)(xr()%(unsigned)(noise+1)); }
    for(int i=0;i<nc;i++) for(int j=i+1;j<nc;j++) if(score[j]<score[i]){int t=score[i];score[i]=score[j];score[j]=t;t=cand[i];cand[i]=cand[j];cand[j]=t;}
  }
  for(int i=0;i<nc;i++){
    int x=cand[i];
    vis[x]=1; path[pos+1]=x;
    /* poda: vizinhos nao visitados de cur precisam de 2 vizinhos livres */
    int ok=1;
    for(int k=0;k<dg[cur]&&ok;k++){
      int w=nb[cur][k]; if(vis[w]) continue;
      int f=0;
      for(int j=0;j<dg[w];j++){ int u=nb[w][j]; if(banned[w][u]) continue;
        if(!vis[u]||u==x||u==s0) f++; }
      if(f<2) ok=0;
      for(int j=0;j<fc[w]&&ok;j++){ int u=fp[w][j]; if(vis[u]&&u!=x&&u!=s0) ok=0; }
    }
    if(ok) dfs(pos+1,cur,x);
    vis[x]=0;
    if(aborted||found) return;
  }
}

int main(int argc,char**argv){
  if(argc<2){fprintf(stderr,"uso\n");return 1;}
  if(scanf("%d %d",&A,&B)!=2) return 1; N=A*B;
  int dr[8]={1,2,2,1,-1,-2,-2,-1}, dc[8]={2,1,-1,-2,-2,-1,1,2};
  for(int r=0;r<A;r++) for(int c=0;c<B;c++){ int v=r*B+c; dg[v]=0;
    for(int k=0;k<8;k++){int rr=r+dr[k],cc=c+dc[k]; if(rr>=0&&rr<A&&cc>=0&&cc<B) nb[v][dg[v]++]=rr*B+cc;} }
  int nf; if(scanf("%d",&nf)!=1) return 1;
  for(int i=0;i<nf;i++){int r1,c1,r2,c2; if(scanf("%d %d %d %d",&r1,&c1,&r2,&c2)!=4) return 1;
    int u=r1*B+c1,v=r2*B+c2; if(!adj(u,v)){fprintf(stderr,"forcada nao e aresta\n");return 2;} addforced(u,v);}
  int np; if(scanf("%d",&np)!=1) np=0;
  for(int i=0;i<np;i++){int r1,c1,r2,c2; if(scanf("%d %d %d %d",&r1,&c1,&r2,&c2)!=4) return 1;
    int u=r1*B+c1,v=r2*B+c2; banned[u][v]=banned[v][u]=1;}
  for(int v=0;v<N;v++){ int d=0,w[8]; for(int k=0;k<dg[v];k++) if(!banned[v][nb[v][k]]) w[d++]=nb[v][k];
    if(d<2){ printf("NONE\n"); return 0; } if(d==2){ addforced(v,w[0]); addforced(v,w[1]); } }
  s0=0; if(fc[s0]!=2){fprintf(stderr,"canto sem 2 forcadas\n");return 2;}
  int n1=fp[s0][0], n2=fp[s0][1]; if(n1>n2){int t=n1;n1=n2;n2=t;}
  endv=n2; vis[s0]=1; path[0]=s0; vis[n1]=1; path[1]=n1;
  if(!strcmp(argv[1],"find")){
    rng ^= (uint64_t)atoll(argv[2])*0x9E3779B97F4A7C15ULL; for(int i=0;i<10;i++) xr();
    nodelim=atoll(argv[3]); mode_enum=0;
    dfs(1,s0,n1);
    if(found){ for(int i=0;i<N;i++) printf("%d ",path[i]); printf("\n"); }
    else printf(aborted?"ABORT\n":"NONE\n");
  } else if(!strcmp(argv[1],"amostra")){
    CUT=atoi(argv[2]); tlim=atof(argv[3]); noise=atoi(argv[4]); t0=clock();
    size_t sz=1; for(int i=0;i<2*A;i++) sz*=3; seen=calloc(sz,1);
    wit=fopen(argv[5],"w"); long long tent=0, achados=0;
    while((double)(clock()-t0)/CLOCKS_PER_SEC<tlim){
      tent++; rng ^= (uint64_t)tent*0x9E3779B97F4A7C15ULL; xr();
      for(int v=0;v<N;v++) vis[v]=0; vis[s0]=1; vis[n1]=1;
      found=0; aborted=0; nodes=0; nodelim=20000; mode_enum=0;
      dfs(1,s0,n1);
      if(found){ achados++; record(); }
    }
    fclose(wit);
    printf("tentativas %lld achados %lld chaves %lld\n",tent,achados,nkeys);
  } else {
    mode_enum=1; CUT=atoi(argv[2]); tlim=atof(argv[3]); t0=clock();
    size_t sz=1; for(int i=0;i<2*A;i++) sz*=3; seen=calloc(sz,1);
    wit=fopen(argc>4?argv[4]:"/dev/null","w");
    dfs(1,s0,n1);
    fclose(wit);
    printf("total %lld completo %d chaves %lld nos %lld tempo %.1f\n",total,!aborted,nkeys,nodes,(double)(clock()-t0)/CLOCKS_PER_SEC);
  }
  return 0;
}
