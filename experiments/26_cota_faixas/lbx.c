// Matriz de transferencia (aresta por aresta) para tours fechados do cavalo em faixas R x n.
// Estado: 3R vertices ativos (colunas c-2, c-1, c), 4 bits cada: 0 = grau 0, 1 = grau 2,
// 2+k = grau 1 na ponta do caminho k. Bit 127 = "ja fechou um ciclo".
// Pesos: contagem exata mod 2^64 (validacao) + double normalizado (crescimento).
// uso original (lb.c): ./lb R quente pares K M
// lbx.c = lb.c + (i) maximo de xT^2/x impresso ao lado do minimo, (ii) argumento 6 opcional:
// prefixo para gravar o vetor final x (estado u128 + double) e o conjunto S da outra paridade.
#include <stdio.h>
#include <stdlib.h>
#include <stdint.h>
#include <string.h>
#include <math.h>
typedef unsigned __int128 u128;
static const u128 VAZIO = ~(u128)0;
typedef struct { u128 k; double w; uint64_t x; } Ent;
typedef struct { Ent *t; size_t cap, n; } Mapa;
static size_t hsh(u128 k) { uint64_t a = (uint64_t)k, b = (uint64_t)(k >> 64);
    uint64_t h = a * 0x9E3779B97F4A7C15ULL ^ (b + 0x632BE59BD9B4E019ULL) * 0xC2B2AE3D27D4EB4FULL;
    h ^= h >> 29; h *= 0xBF58476D1CE4E5B9ULL; h ^= h >> 32; return (size_t)h; }
static void mapa_ini(Mapa *m, size_t cap) { m->cap = cap; m->n = 0; m->t = malloc(cap * sizeof(Ent));
    if (!m->t) { fprintf(stderr, "sem memoria\n"); exit(1); }
    for (size_t i = 0; i < cap; i++) m->t[i].k = VAZIO; }
static void mapa_add(Mapa *m, u128 k, double w, uint64_t x);
static void cresce(Mapa *m) { Mapa n2; mapa_ini(&n2, m->cap * 2);
    for (size_t i = 0; i < m->cap; i++) if (m->t[i].k != VAZIO) mapa_add(&n2, m->t[i].k, m->t[i].w, m->t[i].x);
    free(m->t); *m = n2; }
static void mapa_add(Mapa *m, u128 k, double w, uint64_t x) {
    if (m->n * 10 >= m->cap * 7) cresce(m);
    size_t i = hsh(k) & (m->cap - 1);
    while (m->t[i].k != VAZIO && m->t[i].k != k) i = (i + 1) & (m->cap - 1);
    if (m->t[i].k == VAZIO) { m->t[i].k = k; m->t[i].w = 0; m->t[i].x = 0; m->n++; }
    m->t[i].w += w; m->t[i].x += x; }
int R, NV, ne, ea[64], eb[64], fin[64];
static void dec(u128 k, int *c, int *f) { for (int i = 0; i < NV; i++) c[i] = (int)((k >> (4 * i)) & 15); *f = (int)(k >> 127); }
static u128 enc(int *c, int nv, int f) {   // canoniza rotulos por ordem de aparicao
    int mp[16]; for (int i = 0; i < 16; i++) mp[i] = -1; int nx = 0; u128 k = 0;
    for (int i = 0; i < nv; i++) { int v = c[i];
        if (v >= 2) { int l = v - 2; if (mp[l] < 0) mp[l] = nx++; v = 2 + mp[l]; }
        k |= (u128)v << (4 * i); }
    if (f) k |= (u128)1 << 127; return k; }

static Mapa S; static int temS=0;
static double *buf; 
static int cmp(const void*a,const void*b){double x=*(double*)a,y=*(double*)b;return x<y?1:x>y?-1:0;}
static void corta(Mapa *m, size_t K){ // mantem ~K maiores pesos (histograma log2 fino)
  if(m->n<=K) return; static size_t h[8192]; memset(h,0,sizeof h); double mx=0;
  for(size_t i=0;i<m->cap;i++) if(m->t[i].k!=VAZIO&&m->t[i].w>mx) mx=m->t[i].w;
  #define BK(w) ({int b_=(int)(-32*log2((w)/mx)); b_>8191?8191:b_;})
  for(size_t i=0;i<m->cap;i++) if(m->t[i].k!=VAZIO) h[BK(m->t[i].w)]++;
  size_t ac=0; int b=0; while(b<8192&&ac+h[b]<=K) ac+=h[b++];
  size_t c2=1024; while(c2*6<ac*10+10) c2*=2; Mapa n; mapa_ini(&n,c2);
  for(size_t i=0;i<m->cap;i++) if(m->t[i].k!=VAZIO&&BK(m->t[i].w)<b) mapa_add(&n,m->t[i].k,m->t[i].w,0);
  free(m->t); *m=n; }
static double pega(Mapa*m,u128 k){size_t i=hsh(k)&(m->cap-1);while(m->t[i].k!=VAZIO){if(m->t[i].k==k)return m->t[i].w;i=(i+1)&(m->cap-1);}return 0;}
static Mapa coluna(Mapa *in, size_t Mc, size_t *mxs){ int c[32],f; Mapa cur=*in; int dono=0;
  for(int e=0;e<ne;e++){ Mapa nx; mapa_ini(&nx,cur.cap);
    for(size_t i=0;i<cur.cap;i++){ Ent*E=&cur.t[i]; if(E->k==VAZIO) continue; dec(E->k,c,&f); int a=ea[e],b=eb[e];
      if(fin[e]<0||c[fin[e]]==1) mapa_add(&nx,E->k,E->w,0); else if(fin[e]!=a) continue;
      int da=c[a]==0?0:c[a]==1?2:1, db=c[b]==0?0:c[b]==1?2:1; if(da==2||db==2) continue;
      if(da==0&&db==0) c[a]=c[b]=16; else if(da==0){c[a]=c[b];c[b]=1;} else if(db==0){c[b]=c[a];c[a]=1;}
      else if(c[a]==c[b]) continue; /* fechar ciclo: fora da dinamica */
      else {int o=c[b],w=c[a]; for(int j=0;j<NV;j++) if(c[j]==o)c[j]=w; c[a]=c[b]=1;}
      if(fin[e]>=0&&c[fin[e]]!=1) continue; mapa_add(&nx,enc(c,NV,0),E->w,0); }
    if(dono) free(cur.t); cur=nx; dono=1; if(cur.n>*mxs)*mxs=cur.n; if(Mc) corta(&cur,Mc); }
  Mapa nx; mapa_ini(&nx,cur.cap);
  for(size_t i=0;i<cur.cap;i++){Ent*E=&cur.t[i]; if(E->k==VAZIO)continue; dec(E->k,c,&f); int ok=1; for(int j=0;j<R;j++) if(c[j]!=1) ok=0; if(!ok)continue; mapa_add(&nx,enc(c+R,2*R,0),E->w,0);}
  free(cur.t); return nx; }
int main(int argc,char**argv){ R=atoi(argv[1]); int quente=atoi(argv[2]), it=atoi(argv[3]); size_t K=atol(argv[4]),Mc=atol(argv[5]); NV=3*R;
  for(int rr=0;rr<R;rr++)for(int r=0;r<R;r++) if(abs(r-rr)==1){ea[ne]=rr;eb[ne]=2*R+r;ne++;}
  for(int r=0;r<R;r++)for(int rr=0;rr<R;rr++) if(abs(r-rr)==2){ea[ne]=R+rr;eb[ne]=2*R+r;ne++;}
  for(int e=0;e<ne;e++)fin[e]=-1; for(int v=0;v<R;v++){int u=-1;for(int e=0;e<ne;e++)if(ea[e]==v)u=e;if(u>=0)fin[u]=v;}
  int c[32]; for(int i=0;i<2*R;i++)c[i]=1; Mapa x; mapa_ini(&x,1024); mapa_add(&x,enc(c,2*R,0),1,0); size_t mxs=0;
  double pg=0; Mapa S[2]; int tem=0;
  /* passo duplo: S0 (colunas pares), S1 (impares) */
  for(int n=1;n<=quente+2*it;n++){ Mapa y=coluna(&x,Mc,&mxs);
    if(n<=quente){ corta(&y,K); }
    if(n==quente-1||n==quente){ int q=n&1; mapa_ini(&S[q],y.cap); for(size_t i=0;i<y.cap;i++) if(y.t[i].k!=VAZIO) mapa_add(&S[q],y.t[i].k,1,0); }
    if(n>quente){ Mapa z; mapa_ini(&z,S[n&1].cap); for(size_t i=0;i<y.cap;i++) if(y.t[i].k!=VAZIO&&pega(&S[n&1],y.t[i].k)>0) mapa_add(&z,y.t[i].k,y.t[i].w,0); free(y.t); y=z; }
    double tot=0; for(size_t i=0;i<y.cap;i++) if(y.t[i].k!=VAZIO) tot+=y.t[i].w; for(size_t i=0;i<y.cap;i++) if(y.t[i].k!=VAZIO) y.t[i].w/=tot;
    static Mapa ant; static double lt=0; static int ha=0; static double ls[2];
    if(n>quente && ((n-quente)&1)==0){ double mn=1e300, mxr=0; size_t z=0; /* compara y com o vetor de 2 colunas atras */
      if(ha){ for(size_t i=0;i<ant.cap;i++) if(ant.t[i].k!=VAZIO){ double r=pega(&y,ant.t[i].k)*ls[0]*tot/ant.t[i].w; if(r==0)z++; if(r<mn)mn=r; if(r>mxr)mxr=r; }
        printf("R=%d K=%zu M=%zu n=%d estados=%zu (meio max %zu) crescimento^(1/2R)=%.5f  CERT min=%.5f zeros=%zu  mu_min=%.9g mu_max=%.9g (max-min)/min=%.3g\n",R,K,Mc,n,y.n,mxs,pow(ls[0]*tot,.5/R),pow(mn,.5/R),z,mn,mxr,(mxr-mn)/mn); fflush(stdout); free(ant.t);}
      ha=1; ant.cap=y.cap; ant.n=y.n; ant.t=malloc(y.cap*sizeof(Ent)); memcpy(ant.t,y.t,y.cap*sizeof(Ent)); }
    else ls[0]=tot;
    if(n==quente){ha=1; ant.cap=y.cap; ant.n=y.n; ant.t=malloc(y.cap*sizeof(Ent)); memcpy(ant.t,y.t,y.cap*sizeof(Ent));}
    free(x.t); x=y; }
  if(argc>6){ char nm[512]; int q=(quente+2*it)&1; FILE*f; uint64_t cnt;
    snprintf(nm,sizeof nm,"%s_x.bin",argv[6]); f=fopen(nm,"wb"); cnt=x.n; fwrite(&cnt,8,1,f);
    for(size_t i=0;i<x.cap;i++) if(x.t[i].k!=VAZIO){ uint64_t lo=(uint64_t)x.t[i].k, hi=(uint64_t)(x.t[i].k>>64); fwrite(&lo,8,1,f); fwrite(&hi,8,1,f); fwrite(&x.t[i].w,8,1,f);} fclose(f);
    snprintf(nm,sizeof nm,"%s_s1.bin",argv[6]); f=fopen(nm,"wb"); cnt=S[1-q].n; fwrite(&cnt,8,1,f);
    for(size_t i=0;i<S[1-q].cap;i++) if(S[1-q].t[i].k!=VAZIO){ uint64_t lo=(uint64_t)S[1-q].t[i].k, hi=(uint64_t)(S[1-q].t[i].k>>64); fwrite(&lo,8,1,f); fwrite(&hi,8,1,f);} fclose(f);
    snprintf(nm,sizeof nm,"%s_meta.txt",argv[6]); f=fopen(nm,"w"); fprintf(f,"R %d\nquente %d\nn_final %d\nK %zu\nM %zu\nestados_x %zu\nestados_s1 %zu\n",R,quente,quente+2*it,K,Mc,x.n,S[1-q].n); fclose(f); }
}
