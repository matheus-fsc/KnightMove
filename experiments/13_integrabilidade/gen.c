// Gera as transições da matriz de transferência de 2-fatores do cavalo num cilindro de circunferência h
// (linhas mod h, colunas = tempo). Estado = graus (0,1,2) das colunas c-1 e c. Saída binária:
// (s, s', kA, kB, kC, kD, mult). Direções: A: (c+1,r+1)-(c-1,r)  B: (c+1,r-1)-(c-1,r)
//                                        C: (c+1,r+2)-(c,r)    D: (c+1,r-2)-(c,r)
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
int h; long S; int d0[16],d1[16],d2[16]; int kk[4];
FILE*out; long cnt=0;
typedef struct{int s,sp; unsigned char k[4];}Rec;
static Rec *buf; static long nb=0,cap=0;
void emit(long s){ long sp=0; for(int r=h-1;r>=0;r--) sp=sp*3+d2[r]; for(int r=h-1;r>=0;r--) sp=sp*3+d1[r];
  // codificação: dígitos da coluna "velha" primeiro (menos significativos)  -> s' = (d1 como velha, d2 como nova)
  if(nb==cap){cap=cap?cap*2:1<<20; buf=realloc(buf,cap*sizeof(Rec));}
  buf[nb].s=s; buf[nb].sp=sp; for(int i=0;i<4;i++) buf[nb].k[i]=kk[i]; nb++; }
void dfs(long s,int v){ // v = 0..2h-1 : primeiro os h vértices da coluna c-1, depois os h da coluna c
  if(v==2*h){ emit(s); return; }
  if(v<h){ int r=v, need=2-d0[r];
    int ta=(r+1)%h, tb=(r-1+h)%h;
    for(int m=0;m<4;m++){ int na=m&1, nbb=(m>>1)&1; if(na+nbb!=need) continue;
      if(na && d2[ta]>=2) continue; if(nbb && d2[tb]+(ta==tb&&na)>=2) continue;
      if(na){d2[ta]++;kk[0]++;} if(nbb){d2[tb]++;kk[1]++;}
      dfs(s,v+1);
      if(na){d2[ta]--;kk[0]--;} if(nbb){d2[tb]--;kk[1]--;} }
  } else { int r=v-h; int tc=(r+2)%h, td=(r-2+h)%h;
    for(int m=0;m<4;m++){ int nc=m&1, nd=(m>>1)&1; if(d1[r]+nc+nd>2) continue;
      if(nc && d2[tc]>=2) continue; if(nd && d2[td]+(tc==td&&nc)>=2) continue;
      if(nc){d2[tc]++;d1[r]++;kk[2]++;} if(nd){d2[td]++;d1[r]++;kk[3]++;}
      dfs(s,v+1);
      if(nc){d2[tc]--;d1[r]--;kk[2]--;} if(nd){d2[td]--;d1[r]--;kk[3]--;} }
  } }
int main(int argc,char**argv){ h=atoi(argv[1]); S=1; for(int i=0;i<2*h;i++) S*=3;
  for(long s=0;s<S;s++){ long q=s; for(int r=0;r<h;r++){d0[r]=q%3;q/=3;} for(int r=0;r<h;r++){d1[r]=q%3;q/=3;}
    memset(d2,0,sizeof d2); memset(kk,0,sizeof kk); dfs(s,0); }
  out=fopen(argv[2],"wb"); fwrite(&nb,sizeof nb,1,out); fwrite(buf,sizeof(Rec),nb,out); fclose(out);
  fprintf(stderr,"h=%d estados=%ld transicoes=%ld\n",h,S,nb); }
