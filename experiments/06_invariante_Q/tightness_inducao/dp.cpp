// rank EXATO do span dos passeios fechados w x N: transferencia com subespaco por estado
#include <bits/stdc++.h>
using namespace std; typedef bitset<256> B;
struct S{vector<B> p;vector<int> l;void add(B x){for(size_t i=0;i<p.size();i++)if(x[l[i]])x^=p[i];if(x.none())return;int h=x._Find_first();p.push_back(x);l.push_back(h);}};
int main(int c,char**v){int w=atoi(v[1]),N=atoi(v[2]);int n=w*N,W=2*w+2;const int K=255;vector<vector<int>> f(n);vector<array<int,2>> E;vector<vector<int>> id(n);
 for(int x=0;x<n;x++){int q=x/w,r=x%w;for(auto d:{array<int,2>{1,-2},{1,2},{2,-1},{2,1}}){int Q=q+d[0],R=r+d[1];if(Q<N&&R>=0&&R<w){f[x].push_back(Q*w+R);id[x].push_back(E.size());E.push_back({x,Q*w+R});}}}
 // estado: mate relativo; 0=pronto(grau2), i+1 = parceiro i (i==proprio: grau0)
 typedef string Z;unordered_map<Z,S> A,C;Z z(W,0);for(int i=0;i<W;i++)z[i]=i+1;B o;o[K]=1;A[z].add(o);S fim;size_t mx=0;
 for(int x=0;x<n;x++){C.clear();int F=f[x].size();for(auto&kv:A){const Z&s=kv.first;int d=s[0]==0?2:(s[0]==1?0:1);
   for(int M=0;M<(1<<F);M++)if(__builtin_popcount(M)==2-d){Z t=s;bool ok=1,fe=0;B D;
     for(int k=0;k<F&&ok;k++)if(M>>k&1){int u=f[x][k]-x;if(fe||t[0]==0||t[u]==0){ok=0;break;}int a=t[0]-1,b=t[u]-1;
       if(a==u){if(b!=0){ok=0;break;}t[0]=t[u]=0;fe=1;}
       else{ if(a!=0)t[0]=0; if(b!=u)t[u]=0; t[a]=b+1;t[b]=a+1;}
       D[id[x][k]]=1;}
     if(!ok||t[0]!=0)continue;
     auto put=[&](S&T){for(B y:kv.second.p){if(y[K])y^=D;T.add(y);}};
     if(fe){for(int i=0;i<W;i++)if(x+i<n&&t[i])ok=0;if(x+W<n)ok=0;if(ok)put(fim);continue;}
     bool todo=1;for(int i=1;i<W;i++)if(t[i])todo=0;if(todo&&x+1<n&&0)continue;
     Z r(W,0);for(int i=1;i<W;i++)r[i-1]=t[i]?t[i]-1:0;r[W-1]=W;put(C[r]);}}
  swap(A,C);mx=max(mx,A.size());}
 int m=E.size(),be=m-n+1,rk=fim.p.size();printf("%dx%d beta %d rank %d deficit %d estados %zu\n",w,N,be,rk,be-rk,mx);
 string fn="base_"+to_string(w)+"x"+to_string(N)+".txt";ofstream g(fn);g<<w<<" "<<N<<"\n";for(auto&e:E)g<<e[0]<<","<<e[1]<<" ";g<<"\n";for(auto&y:fim.p){for(int i=0;i<m;i++)g<<y[i];g<<" "<<y[K]<<"\n";}}
