// verifica_inteiro.c — certificado da cota superior em ARITMÉTICA INTEIRA EXATA (sem ponto flutuante na prova).
// Uso: ./verifica_inteiro m ka kb kg arquivo_w E [lambda_alvo]
//   lambda_alvo (opcional, decimal com até 9 casas): verifica G(w) <= (lambda_alvo + 1e-9)·w em vez do λ calculado.
//   θα = ka/64, θβ = kb/64, θγ = kg/64; arquivo_w = vetor teste (float, 3^(2m+1) entradas, de cotasup_exportw);
//   E = escala: w_int = ceil(w·2^E) (qualquer w ≥ 0 serve; ceil mantém w_int > 0 onde w > 0).
//   E = 0 escolhe o menor E que representa TODO float de w exatamente (w_int = w·2^E, sem arredondar).
// Cada passo de vértice (linha r) tem pesos racionais Bw·Tw; multiplicamos todos os pesos da linha r pelo inteiro K_r
// (múltiplo comum dos denominadores), de modo que G_int = (Π K_r)·G. Aplicamos G UMA vez a w_int em __int128 e
// verificamos, exatamente,  G_int(w)[s]·Q ≤ P·(Π K_r)·w_int[s]  para todo s, com λ = P/Q (Q = 10^6).
// Também verifica w_int(fantasma) > 0 e que não há s com w_int[s] = 0 e G(w)[s] > 0.
// Escrito sem reaproveitar código do cotasup.c; codificação de estado: dígito j (base 3) = grau do vértice j+1
// posições atrás na ordem coluna-maior (como em cotasup_indep.py).
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <math.h>
#include <gmp.h>
typedef __int128 i128;
typedef unsigned long long u64;
static int m, W; static long S; static long p3[64];
static void imprime(i128 v){ char b[64]; int n=0; if(v==0){printf("0");return;} while(v>0){b[n++]='0'+(int)(v%10); v/=10;} while(n--) putchar(b[n]); }
int main(int argc, char **argv){
  if(argc<7){ fprintf(stderr,"uso: m ka kb kg arquivo_w E\n"); return 1; }
  m=atoi(argv[1]); int ka=atoi(argv[2]), kb=atoi(argv[3]), kg=atoi(argv[4]); const char *fw=argv[5]; int E=atoi(argv[6]);
  W=2*m+1; p3[0]=1; for(int i=1;i<=W;i++) p3[i]=p3[i-1]*3; S=p3[W];
  // ---- pesos inteiros por linha: wt[r][dd][δ] = Bw·Tw·K_r ----
  static i128 wt[64][3][3]; static i128 K[64]; i128 Ktot=1;
  for(int r=0;r<m;r++){
    int bn[4], nb=0; if(r==0){bn[0]=bn[1]=ka; bn[2]=bn[3]=kb; nb=4;} if(r==1){bn[0]=bn[1]=kg; nb=2;}
    long long e[3]={1,0,0}; // elementares dos numeradores (cada θ = k/64)
    for(int i=0;i<nb;i++){ e[2]+=e[1]*bn[i]; e[1]+=e[0]*bn[i]; }
    int tk[4], nt=0; if(r==m-1){tk[0]=tk[1]=ka; tk[2]=tk[3]=kg; nt=4;} if(r==m-2){tk[0]=tk[1]=kb; nt=2;}
    // maior produto de δ pesos 1/θ = 64/k  <=>  menores k
    for(int i=0;i<nt;i++) for(int j=i+1;j<nt;j++) if(tk[j]<tk[i]){int z=tk[i];tk[i]=tk[j];tk[j]=z;}
    long long tden[3]={1, nt>=1?tk[0]:0, nt>=2?(long long)tk[0]*tk[1]:0};
    // K_r = 64^(2 se a linha tem arestas de corte de baixo, senão 1) · (produto dos dois menores k, se há de cima)
    i128 Kr = nb>0 ? 64*64 : 1; if(nt>=2) Kr*=tden[2]; else if(nt==1) Kr*=tden[1];
    K[r]=Kr; Ktot*=Kr;
    for(int dd=0;dd<3;dd++) for(int de=0;de<3;de++){
      if(dd>nb || de>nt || (dd>0 && e[dd]==0)){ wt[r][dd][de]=0; continue; }
      // peso = e[dd]/64^dd · 64^de/tden[de];  inteiro = peso·K_r
      i128 num=(i128)e[dd]; for(int i=0;i<de;i++) num*=64;
      i128 den=1; for(int i=0;i<dd;i++) den*=64; den*=tden[de];
      if((Kr*num)%den!=0){ fprintf(stderr,"K_r não é múltiplo do denominador (r=%d)\n",r); return 1; }
      wt[r][dd][de]=Kr*num/den;
    }
  }
  // ---- w ----
  float *wf=malloc(S*sizeof(float)); FILE *f=fopen(fw,"rb"); if(!f||fread(wf,sizeof(float),S,f)!=(size_t)S){fprintf(stderr,"erro lendo w\n");return 1;} fclose(f);
  if(E==0){ int emin=0; for(long s=0;s<S;s++) if(wf[s]>0){ int ex; frexpf(wf[s],&ex); if(ex-24<emin) emin=ex-24; } E=-emin; }
  int exato=1; for(long s=0;s<S;s++) if(wf[s]>0 && ldexp((double)wf[s],E)!=floor(ldexp((double)wf[s],E))) { exato=0; break; }
  i128 *cur=malloc(S*sizeof(i128)), *out=malloc(S*sizeof(i128)), *acc=malloc(S*sizeof(i128));
  if(!cur||!out||!acc){fprintf(stderr,"sem memória\n");return 1;}
  for(long s=0;s<S;s++){ double v=wf[s]; cur[s]= v>0 ? (i128)ceil(ldexp(v,E)) : 0; }
  const i128 LIM=((i128)1)<<124; int estouro=0;
  // ---- uma coluna: m passos de vértice ----
  for(int r=0;r<m;r++){
    int nbd[4], nn=0; // distâncias dos vizinhos anteriores de (c,r)
    if(r-2>=0) nbd[nn++]=m+2; if(r+2<m) nbd[nn++]=m-2; if(r-1>=0) nbd[nn++]=2*m+1; if(r+1<m) nbd[nn++]=2*m-1;
    int rs=((r-W)%m+m)%m; // linha do vértice que sai
    memset(out,0,S*sizeof(i128));
    for(int de=0;de<3;de++){
      int algum=0; for(int dd=0;dd<3;dd++) if(wt[rs][dd][de]) algum=1; if(!algum) continue;
      memset(acc,0,S*sizeof(i128));
      for(long s=0;s<S;s++){ i128 v=cur[s]; if(!v) continue; 
        int d[40]; long q=s; for(int j=0;j<W;j++){ d[j]=q%3; q/=3; }
        for(int mask=0;mask<(1<<nn);mask++){ int c=__builtin_popcount(mask); if(c>2) continue;
          int e2[40]; memcpy(e2,d,sizeof(int)*W); int ok=1;
          for(int b=0;b<nn;b++) if(mask>>b&1){ if(++e2[nbd[b]-1]>2){ok=0;break;} } if(!ok) continue;
          int k=e2[W-1], dd=2-k-de; if(dd<0||dd>2) continue; i128 pw=wt[rs][dd][de]; if(!pw) continue;
          long ns=c; for(int j=0;j<W-1;j++) ns+=e2[j]*p3[j+1];
          if(v > LIM/pw) estouro=1; acc[ns]+=v*pw; if(acc[ns]>LIM) estouro=1; } }
      for(long s=0;s<S;s++) if(acc[s]>out[s]) out[s]=acc[s];
    }
    i128 *t=cur; cur=out; out=t;
  }
  free(acc);
  if(estouro){ printf("ESTOURO: valores > 2^124; diminua E\n"); return 3; }
  // ---- λ exato ----
  long double best=0; long viol=0, sup=0;
  for(long s=0;s<S;s++){ if(cur[s]==0) continue; i128 wi = wf[s]>0 ? (i128)ceil(ldexp((double)wf[s],E)) : 0;
    if(wi==0){viol++;continue;} sup++; long double q=(long double)cur[s]/((long double)Ktot*(long double)wi); if(q>best) best=q; }
  long long Q=1000000; long long P=(long long)ceill(best*Q)+1; // candidato um pouco acima
  if(argc>7){ // alvo dado: P/Q = alvo + 1e-9, exato
    Q=1000000000LL; const char *a=argv[7]; long long ip=0, fp=0; int nd=0; const char *d=a;
    while(*d && *d!='.'){ ip=ip*10+(*d-'0'); d++; } if(*d=='.'){ d++; while(*d && nd<9){ fp=fp*10+(*d-'0'); d++; nd++; } }
    while(nd<9){ fp*=10; nd++; } P=ip*Q+fp+1; }
  long falhas=0; double maxl=0;
  mpz_t L,Rr,t; mpz_inits(L,Rr,t,NULL);
  #define SETI128(z,v) do{ i128 _v=(v); mpz_set_ui(z,(unsigned long)(u64)(_v>>64)); mpz_mul_2exp(z,z,64); mpz_add_ui(z,z,(unsigned long)(u64)_v); }while(0)
  mpz_t PK; mpz_init(PK); SETI128(PK,Ktot); mpz_mul_ui(PK,PK,(unsigned long)P);
  for(long s=0;s<S;s++){ if(cur[s]==0) continue; i128 wi = (i128)ceil(ldexp((double)wf[s],E)); if(wi==0) continue;
    SETI128(L,cur[s]); mpz_mul_ui(L,L,(unsigned long)Q); SETI128(t,wi); mpz_mul(Rr,PK,t);
    if(mpz_cmp(L,Rr)>0) falhas++; double bl=mpz_sizeinbase(Rr,2); if(bl>maxl) maxl=bl; }
  mpz_clears(L,Rr,t,PK,NULL);
  i128 wfant=(i128)ceil(ldexp((double)wf[S-1],E));
  printf("m=%d theta=(%d,%d,%d)/64 E=%d  Ktot=",m,ka,kb,kg,E); imprime(Ktot); printf("  suporte_G=%ld\n",sup);
  printf("w_int(fantasma)>0: %s  violacoes(w=0,G>0)=%ld  falhas(G(w) > lambda w)=%ld\n", wfant>0?"sim":"NAO", viol, falhas);
  printf("max G(w)/w (long double) = %.10Lf\n", best);
  printf("lambda = %lld/%lld = %.6f (verificado em inteiros)  por_casa ~ %.6f  bits da comparacao final ~ %.0f (GMP)  w exato: %s\n",
         P,Q,(double)P/Q,pow((double)P/Q,1.0/m), maxl, exato?"sim":"nao (ceil)");
  return (falhas||viol||wfant==0)?2:0;
}
