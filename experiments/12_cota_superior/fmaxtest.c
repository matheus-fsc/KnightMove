// Cota superior rigorosa (protótipo, float): 2-fatores do grafo do cavalo em faixas de altura m,
// arestas que cruzam o corte de baixo SOMADAS (peso binomial), as de cima MAXIMIZADAS (norma ∞ da
// matriz-bloco W). N(n) <= #2F(n x n) <= ||W||_inf^(n/m) <= (C * lam^n)^(n/m)  =>  c <= lam^(1/m).
// Estado = graus (0,1,2) dos 2m+1 últimos vértices na ordem coluna-maior (janela deslizante).
// modo 0 = max no topo (a cota); modo 1 = soma no topo também (sem a desigualdade, para comparar).
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
int main(int argc,char**argv){
  int m=atoi(argv[1]), cols=atoi(argv[2]), modo=argc>3?atoi(argv[3]):0;
  double ta=argc>4?atof(argv[4]):1, tb=argc>5?atof(argv[5]):1, tg=argc>6?atof(argv[6]):1;
  int W=2*m+1; long S=1; for(int i=0;i<W;i++) S*=3; long P=S/3; // P = 3^(2m)
  double *x=calloc(S,sizeof(double)), *y=calloc(S,sizeof(double)), *acc[3];
  for(int d=0;d<3;d++) acc[d]=calloc(S,sizeof(double));
  long p3[64]; p3[0]=1; for(int i=1;i<=W;i++) p3[i]=p3[i-1]*3;
  // slot j (1..W) = vértice t-j ; dígito na posição (j-1) (j=1 menos significativo)
  x[S-1]=1.0; // janela fantasma: todos grau 2
  // pesos de corte: aresta de baixo (t) tipo τ pesa θτ; aresta de cima (s) pesa 1/θτ, escolhida pelo max.
  // corte inferior da faixa: linha 0 tem 2α+2β, linha 1 tem 2γ; corte superior: linha m-1 tem 2α+2γ, linha m-2 tem 2β.
  double Bw[64][3], Tw[64][3]; // Bw[r][d] = e_d(pesos de baixo), Tw[r][d] = max produto de d pesos 1/θ de cima
  for(int r=0;r<m;r++){ double L[4]; int nl=0; if(r==0){L[0]=L[1]=ta;L[2]=L[3]=tb;nl=4;} if(r==1){L[0]=L[1]=tg;nl=2;}
    double e[5]={1,0,0,0,0}; for(int i=0;i<nl;i++) for(int d=4;d>=1;d--) e[d]+=e[d-1]*L[i];
    Bw[r][0]=e[0];Bw[r][1]=e[1];Bw[r][2]=e[2];
    double U[4]; int nu=0; if(r==m-1){U[0]=U[1]=1/ta;U[2]=U[3]=1/tg;nu=4;} if(r==m-2){U[0]=U[1]=1/tb;nu=2;}
    for(int i=0;i<nu;i++) for(int j=i+1;j<nu;j++) if(U[j]>U[i]){double z=U[i];U[i]=U[j];U[j]=z;}
    Tw[r][0]=1; Tw[r][1]=nu>=1?U[0]:0; Tw[r][2]=nu>=2?U[0]*U[1]:0; }
  double logtot=0, prevlog=0, lam=0;
  int flushsteps=0; double totlog=0;
  for(int c=0;c<cols+3;c++){ if(c>=cols && flushsteps>=W) break;
    double colLog=0;
    for(int r=0;r<m;r++){
      int fant=(c>=cols); if(fant){ if(flushsteps>=W) break; flushsteps++; }
      int offs[4],no=0;
      if(r-2>=0) offs[no++]=m+2;      // (c-1,r-2)
      if(r+2<m)  offs[no++]=m-2;      // (c-1,r+2)
      if(r-1>=0) offs[no++]=2*m+1;    // (c-2,r-1)
      if(r+1<m)  offs[no++]=2*m-1;    // (c-2,r+1)
      if(fant) no=0;
      int rold=((r-W)%m+m)%m;         // linha do vértice que sai (t-W)
      for(int d=0;d<3;d++) memset(acc[d],0,S*sizeof(double));
      for(long s=0;s<S;s++){ double v=x[s]; if(v==0) continue;
        int dg[64]; long q=s; for(int j=1;j<=W;j++){dg[j]=q%3;q/=3;}
        for(int mask=0;mask<(1<<no);mask++){
          int nd=__builtin_popcount(mask); if(nd>2) continue;
          int ok=1, d2[64]; memcpy(d2,dg,sizeof(int)*(W+1));
          for(int b=0;b<no;b++) if(mask>>b&1){ if(++d2[offs[b]]>2){ok=0;break;} }
          if(!ok) continue;
          int k=d2[W]; // grau interno final do vértice que sai
          long ns=0; for(int j=W-1;j>=1;j--) ns=ns*3+d2[j]; ns=ns*3+(fant?2:nd);
          for(int du=0;du<=2;du++){ int dd=2-k-du; if(dd<0||dd>2) continue; if(modo==2 && (dd||du)) continue; double wgt=Bw[rold][dd]*Tw[rold][du]; if(wgt==0) continue;
            acc[modo==1?0:du][ns]+=v*wgt; }
        }
      }
      for(long s=0;s<S;s++){ double b=acc[0][s]; if(modo==0){ if(acc[1][s]>b)b=acc[1][s]; if(acc[2][s]>b)b=acc[2][s]; } y[s]=b; }
      double mx=0; for(long s=0;s<S;s++) if(y[s]>mx) mx=y[s];
      for(long s=0;s<S;s++) x[s]=y[s]/mx; colLog+=log(mx); totlog+=log(mx);
    }
    lam=exp(colLog);
    if(c>=2) fprintf(stderr,"m=%d col %d  lam=%.6f  por casa %.5f\n",m,c,lam,pow(lam,1.0/m));
  }
  printf("FLUSH ln(valor final)=%.6f (estado %s)\n", totlog+log(x[S-1]), x[S-1]>0?"ok":"zero");
  printf("m=%d modo=%d lam=%.6f por_casa=%.6f\n",m,modo,lam,pow(lam,1.0/m));
}
