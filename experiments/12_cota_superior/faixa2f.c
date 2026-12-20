// faixa2f.c — CURIOSIDADE (não entra em nenhuma prova). Cópia do cotasup_omp.c com os pesos de corte zerados:
// B_r(d)=[d=0], T_r(δ)=[δ=0]. O operador vira a matriz de transferência dos 2-fatores do cavalo numa faixa
// m×L SEM arestas para fora; a iteração de potência dá a taxa de crescimento λ_m por coluna.
// Como 2-fatores de faixas empilhadas formam um 2-fator do tabuleiro, λ_m^(1/m) <= F (constante dos 2-fatores);
// a cota superior do cotasup dá F <= λ_cert^(1/m). Uso: ./faixa2f m max_colunas [tol]
// cotasup_omp.c — mesma cota superior do cotasup.c (mesmo operador G, mesmos pesos, mesma certificação
// Collatz–Wielandt com arredondamento para cima), reescrita para m = 9 caber em ~24 GB e usar vários núcleos.
// Uso: ./cotasup_omp m max_colunas θα θβ θγ [tol]      (variável WOUT=arquivo grava o vetor teste w, float)
//
// Diferenças em relação ao cotasup.c (sha 065ac9f7…afe):
//  1. Passo de vértice em forma de "puxar" (gather): para cada estado de saída ns enumeramos os estados de
//     entrada s que levam a ele. As 3 somas (uma por δ de cima) são feitas numa passada só e o max é tomado
//     na hora. Não há vetor acumulador; o laço em ns é paralelo (OpenMP) e sem escrita concorrente.
//     A soma é a mesma do cotasup.c; muda só a ordem das parcelas (o w em float pode diferir no último bit).
//  2. Pesos Bw·Tw pré-multiplicados uma vez com FE_UPWARD (no cotasup.c o produto é feito a cada termo;
//     na fase de certificação ambos arredondam para cima, logo ambos são cotas superiores válidas).
//  3. Certificação em double com FE_UPWARD ativado EM CADA THREAD (o modo de arredondamento é por thread);
//     vetores: w (float) + 2 double  => 20 bytes/estado (m=9: 23,2 GB). Iteração: 2 float (m=9: 9,3 GB).
// Estado: dígito j (j=1..W, base 3, j=1 menos significativo) = grau do vértice j posições atrás; W = 2m+1.
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <fenv.h>
#include <time.h>
#include <omp.h>
#pragma STDC FENV_ACCESS ON
static int m, W; static long S; static long p3[64];
static int offsTab[64][4], noTab[64];
static double wt[64][3][3]; // wt[r][dd][du] = Bw[r][dd]·Tw[r][du], arredondado para cima
static float wtf[64][3][3];

// máscaras de vizinhos com popcount ≤ 2, por linha
typedef struct { int nd; int incW; int nlow; int low[2]; } Masc;
static Masc mk[64][16]; static int nmk[64];

static double agora(void){ struct timespec t; clock_gettime(CLOCK_MONOTONIC,&t); return t.tv_sec+1e-9*t.tv_nsec; }

#define PASSO(TIPO, WT, NOME) \
static void NOME(int r, const TIPO *restrict vin, TIPO *restrict vout, int upward){ \
  int rold=((r-W)%m+m)%m; const Masc *M=mk[r]; int nm=nmk[r]; \
  _Pragma("omp parallel") { \
    if(upward) fesetround(FE_UPWARD); \
    _Pragma("omp for schedule(static,65536)") \
    for(long ns=0; ns<S; ns++){ \
      int nd=(int)(ns%3); long base=ns/3; TIPO sum0=0,sum1=0,sum2=0; \
      for(int k=0;k<nm;k++){ const Masc *q=&M[k]; if(q->nd!=nd) continue; \
        long sb=base; int ok=1; \
        for(int t=0;t<q->nlow;t++){ int off=q->low[t]; if((ns/p3[off])%3==0){ok=0;break;} sb-=p3[off-1]; } \
        if(!ok) continue; \
        for(int dgW=0; dgW+q->incW<=2; dgW++){ TIPO v=vin[sb+dgW*p3[W-1]]; if(v==0) continue; \
          int d2W=dgW+q->incW; \
          int dd; dd=2-d2W-0; if(dd>=0&&dd<=2) sum0+=v*WT[rold][dd][0]; \
                  dd=2-d2W-1; if(dd>=0&&dd<=2) sum1+=v*WT[rold][dd][1]; \
                  dd=2-d2W-2; if(dd>=0&&dd<=2) sum2+=v*WT[rold][dd][2]; } } \
      TIPO mx=sum0; if(sum1>mx) mx=sum1; if(sum2>mx) mx=sum2; vout[ns]=mx; } \
    if(upward) fesetround(FE_TONEAREST); } \
}
PASSO(float, wtf, passo_f)
PASSO(double, wt, passo_d)

int main(int argc,char**argv){
  if(argc<3){ fprintf(stderr,"uso: m max_colunas [tol]\n"); return 1; }
  m=atoi(argv[1]); int cols=atoi(argv[2]); double ta=0.5, tb=0.5, tg=0.5;
  double tol=argc>3?atof(argv[3]):1e-9;
  if(m<4){fprintf(stderr,"m>=4\n");return 1;}
  W=2*m+1; p3[0]=1; for(int i=1;i<=W;i++) p3[i]=p3[i-1]*3; S=p3[W];
  fesetround(FE_UPWARD);
  for(int r=0;r<m;r++){
    double L[4]; int nl=0; if(r==0){L[0]=L[1]=ta;L[2]=L[3]=tb;nl=4;} if(r==1){L[0]=L[1]=tg;nl=2;}
    double e[5]={1,0,0,0,0}; for(int i=0;i<nl;i++) for(int d=4;d>=1;d--) e[d]+=e[d-1]*L[i];
    double U[4]; int nu=0; if(r==m-1){U[0]=U[1]=1/ta;U[2]=U[3]=1/tg;nu=4;} if(r==m-2){U[0]=U[1]=1/tb;nu=2;}
    for(int i=0;i<nu;i++) for(int j=i+1;j<nu;j++) if(U[j]>U[i]){double z=U[i];U[i]=U[j];U[j]=z;}
    double Tw[3]={1, nu>=1?U[0]:0, nu>=2?U[0]*U[1]:0};
    for(int dd=0;dd<3;dd++) for(int du=0;du<3;du++){ wt[r][dd][du]=e[dd]*Tw[du]; }
    int no=0; if(r-2>=0) offsTab[r][no++]=m+2; if(r+2<m) offsTab[r][no++]=m-2;
    if(r-1>=0) offsTab[r][no++]=2*m+1; if(r+1<m) offsTab[r][no++]=2*m-1; noTab[r]=no;
    nmk[r]=0;
    for(int mask=0;mask<(1<<no);mask++){ int c=__builtin_popcount(mask); if(c>2) continue;
      Masc q={c,0,0,{0,0}}; for(int b=0;b<no;b++) if(mask>>b&1){ if(offsTab[r][b]==W) q.incW=1; else q.low[q.nlow++]=offsTab[r][b]; }
      mk[r][nmk[r]++]=q; }
  }
  fesetround(FE_TONEAREST);
  for(int r=0;r<m;r++) for(int a=0;a<3;a++) for(int b=0;b<3;b++) wt[r][a][b]=(a==0&&b==0)?1.0:0.0;
  for(int r=0;r<m;r++) for(int a=0;a<3;a++) for(int b=0;b<3;b++) wtf[r][a][b]=(float)wt[r][a][b];
  fprintf(stderr,"m=%d S=%ld threads=%d memoria_iteracao=%.2f GB memoria_cert=%.2f GB\n",
          m,S,omp_get_max_threads(),8.0*S/1e9,20.0*S/1e9);
  double t0=agora();
  float *x=malloc(S*sizeof(float)), *y=malloc(S*sizeof(float)); if(!x||!y){fprintf(stderr,"sem memoria\n");return 1;}
  #pragma omp parallel for schedule(static,65536)
  for(long s=0;s<S;s++) x[s]=0;
  x[S-1]=1; double lam=0, prev=0; int calm=0;
  for(int c=0;c<cols;c++){ double lg=0;
    for(int r=0;r<m;r++){ passo_f(r,x,y,0); float mx=0;
      #pragma omp parallel for reduction(max:mx) schedule(static,65536)
      for(long s=0;s<S;s++) if(y[s]>mx) mx=y[s];
      #pragma omp parallel for schedule(static,65536)
      for(long s=0;s<S;s++) x[s]=y[s]/mx;
      lg+=log(mx); }
    lam=exp(lg); fprintf(stderr,"col %d lam=%.6f por_casa=%.6f t=%.0fs\n",c,lam,pow(lam,1.0/m),agora()-t0);
    if(c>3 && fabs(lam-prev)<tol*lam){ if(++calm>=3) break; } else calm=0; prev=lam; }
  printf("m=%d faixa sem cortes: lambda=%.9f por_casa=%.6f tempo=%.0fs\n",m,lam,pow(lam,1.0/m),agora()-t0); return 0;
}
