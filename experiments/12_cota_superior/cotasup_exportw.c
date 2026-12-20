// cotasup_exportw.c — IGUAL ao cotasup.c (sha 065ac9f7…afe), com UMA mudança: grava o vetor teste w (float, S entradas)
// no arquivo dado pela variável de ambiente WOUT, antes da certificação. Serve para checar o MESMO w
// em aritmética exata (verifica_inteiro.c, cotasup_indep.py --w).
// cotasup.c — cota SUPERIOR para a constante de crescimento dos passeios fechados do cavalo.
// Uso: ./cotasup m max_colunas θα θβ θγ [tol]
//   Fase 1 (float): itera o operador de coluna G (soma nas arestas de baixo, max nas de cima, pesos θ)
//   até estabilizar -> vetor teste w > 0.
//   Fase 2 (certificação): calcula G(w) em long double com arredondamento PARA CIMA (FE_UPWARD) e
//   λ_cert = max_s G(w)(s)/w(s) (também arredondado para cima). Collatz–Wielandt para operador monótono
//   homogêneo: G^n(x0) <= C λ_cert^n w  =>  c <= λ_cert^(1/m).
// Estado: graus (0,1,2) dos 2m+1 últimos vértices (ordem coluna-maior). Memória ~ 3 * 3^(2m+1) floats
//   + 4 vetores double na certificação. m=7: ~0.7 GB; m=8: ~5.7 GB; m=9: ~51 GB (inviável sem redução).
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <fenv.h>
#pragma STDC FENV_ACCESS ON
typedef double LD; // double com arredondamento p/ cima: rigoroso e metade da memória do long double
static int m,W; static long S; static float *x,*acc; static int offsTab[64][4],noTab[64];
static LD Bw[64][3],Tw[64][3];
// um passo de vértice (linha r): entrada vin (float ou LD), saída vout = max_du soma
static void passo_f(int r, float *vin, float *vout){
  int no=noTab[r], *offs=offsTab[r]; int rold=((r-W)%m+m)%m;
  for(long s=0;s<S;s++) vout[s]=0;
  for(int du=0;du<=2;du++){ if(Tw[rold][du]==0) continue;
    memset(acc,0,S*sizeof(float));
    for(long s=0;s<S;s++){ float v=vin[s]; if(v==0) continue;
      int dg[40]; long q=s; for(int j=1;j<=W;j++){dg[j]=q%3;q/=3;}
      for(int mask=0;mask<(1<<no);mask++){ int nd=__builtin_popcount(mask); if(nd>2) continue;
        int d2[40],ok=1; memcpy(d2,dg,sizeof(int)*(W+1));
        for(int b=0;b<no;b++) if(mask>>b&1){ if(++d2[offs[b]]>2){ok=0;break;} } if(!ok) continue;
        int dd=2-d2[W]-du; if(dd<0||dd>2||Bw[rold][dd]==0) continue;
        long ns=0; for(int j=W-1;j>=1;j--) ns=ns*3+d2[j]; ns=ns*3+nd;
        acc[ns]+=v*(float)(Bw[rold][dd]*Tw[rold][du]); } }
    for(long s=0;s<S;s++) if(acc[s]>vout[s]) vout[s]=acc[s]; }
}
static void passo_ld(int r, LD *vin, LD *vout, LD *A){ // mesmo passo, long double, arredondamento p/ cima
  int no=noTab[r], *offs=offsTab[r]; int rold=((r-W)%m+m)%m;
  for(long s=0;s<S;s++) vout[s]=0;
  for(int du=0;du<=2;du++){ if(Tw[rold][du]==0) continue;
    for(long s=0;s<S;s++) A[s]=0;
    for(long s=0;s<S;s++){ LD v=vin[s]; if(v==0) continue;
      int dg[40]; long q=s; for(int j=1;j<=W;j++){dg[j]=q%3;q/=3;}
      for(int mask=0;mask<(1<<no);mask++){ int nd=__builtin_popcount(mask); if(nd>2) continue;
        int d2[40],ok=1; memcpy(d2,dg,sizeof(int)*(W+1));
        for(int b=0;b<no;b++) if(mask>>b&1){ if(++d2[offs[b]]>2){ok=0;break;} } if(!ok) continue;
        int dd=2-d2[W]-du; if(dd<0||dd>2||Bw[rold][dd]==0) continue;
        long ns=0; for(int j=W-1;j>=1;j--) ns=ns*3+d2[j]; ns=ns*3+nd;
        A[ns]+=v*(Bw[rold][dd]*Tw[rold][du]); } }
    for(long s=0;s<S;s++) if(A[s]>vout[s]) vout[s]=A[s]; }
}
int main(int argc,char**argv){
  m=atoi(argv[1]); int cols=atoi(argv[2]); LD ta=strtod(argv[3],0), tb=strtod(argv[4],0), tg=strtod(argv[5],0);
  double tol=argc>6?atof(argv[6]):1e-7; // para quando |Δλ|/λ < tol em 3 colunas seguidas
  if(m<4){fprintf(stderr,"m>=4\n");return 1;}
  W=2*m+1; S=1; for(int i=0;i<W;i++) S*=3;
  fesetround(FE_UPWARD); // todos os pesos arredondados para cima (só aumenta a cota)
  for(int r=0;r<m;r++){ LD L[4]; int nl=0; if(r==0){L[0]=L[1]=ta;L[2]=L[3]=tb;nl=4;} if(r==1){L[0]=L[1]=tg;nl=2;}
    LD e[5]={1,0,0,0,0}; for(int i=0;i<nl;i++) for(int d=4;d>=1;d--) e[d]+=e[d-1]*L[i];
    for(int d=0;d<3;d++) Bw[r][d]=e[d];
    LD U[4]; int nu=0; if(r==m-1){U[0]=U[1]=1/ta;U[2]=U[3]=1/tg;nu=4;} if(r==m-2){U[0]=U[1]=1/tb;nu=2;}
    for(int i=0;i<nu;i++) for(int j=i+1;j<nu;j++) if(U[j]>U[i]){LD z=U[i];U[i]=U[j];U[j]=z;}
    Tw[r][0]=1; Tw[r][1]=nu>=1?U[0]:0; Tw[r][2]=nu>=2?U[0]*U[1]:0;
    int no=0; if(r-2>=0) offsTab[r][no++]=m+2; if(r+2<m) offsTab[r][no++]=m-2;
    if(r-1>=0) offsTab[r][no++]=2*m+1; if(r+1<m) offsTab[r][no++]=2*m-1; noTab[r]=no; }
  fesetround(FE_TONEAREST);
  x=calloc(S,sizeof(float)); acc=calloc(S,sizeof(float)); float *y=calloc(S,sizeof(float));
  x[S-1]=1; double lam=0, prev=0; int calm=0;
  for(int c=0;c<cols;c++){ double lg=0;
    for(int r=0;r<m;r++){ passo_f(r,x,y); float mx=0; for(long s=0;s<S;s++) if(y[s]>mx) mx=y[s];
      for(long s=0;s<S;s++) x[s]=y[s]/mx; lg+=log(mx); }
    lam=exp(lg); fprintf(stderr,"col %d lam=%.6f por_casa=%.6f\n",c,lam,pow(lam,1.0/m));
    if(c>3 && fabs(lam-prev)<tol*lam){ if(++calm>=3) break; } else calm=0; prev=lam; }
  free(y); free(acc);
  // ---- certificação ----
  LD *w=calloc(S,sizeof(LD)), *u=calloc(S,sizeof(LD)), *A=calloc(S,sizeof(LD));
  { const char *fn=getenv("WOUT"); if(fn){ FILE *f=fopen(fn,"wb"); fwrite(x,sizeof(float),S,f); fclose(f); fprintf(stderr,"w gravado em %s\n",fn);} }
  long pos=0; for(long s=0;s<S;s++){ w[s]=x[s]; if(x[s]>0) pos++; } free(x);
  fesetround(FE_UPWARD);
  LD *a=w,*b=u; // aplica G (m passos) a uma CÓPIA de w
  LD *cur=calloc(S,sizeof(LD)); memcpy(cur,w,S*sizeof(LD));
  for(int r=0;r<m;r++){ passo_ld(r,cur,b,A); LD*t=cur;cur=b;b=t; }
  LD lc=0; long bad=0;
  for(long s=0;s<S;s++){ if(cur[s]==0) continue; if(w[s]==0){bad++;continue;} LD q=cur[s]/w[s]; if(q>lc) lc=q; }
  fesetround(FE_TONEAREST);
  (void)a;
  printf("w(fantasma)>0: %s\n", w[S-1]>0?"sim":"NAO (certificado invalido para x0)");
  printf("m=%d theta=(%s,%s,%s) estados_suporte=%ld lam_float=%.6f lam_cert=%.9f por_casa_cert=%.6f violacoes=%ld\n",
    m,argv[3],argv[4],argv[5],pos,lam,lc,pow(lc,1.0/m),bad);
  return bad?2:0;
}
