// caso-base independente: rank F2 dos passeios n x n por cadeia de losangos+hexagonos + ruido
#include <bits/stdc++.h>
using namespace std; typedef bitset<700> B;
int main(int c,char**v){int n=atoi(v[1]),V=n*n;vector<array<int,2>>e;map<pair<int,int>,int>id;vector<vector<int>>g(V);
int D[4][2]={{1,2},{2,1},{1,-2},{2,-1}};
for(int r=0;r<n;r++)for(int k=0;k<n;k++)for(auto&d:D){int a=r+d[0],b=k+d[1];if(a<n&&b>=0&&b<n){int x=r*n+k,y=a*n+b;id[{x,y}]=id[{y,x}]=e.size();e.push_back({x,y});g[x].push_back(y);g[y].push_back(x);}}
int E=e.size(),beta=E-V+1;ifstream f(v[2]);vector<int>o(V);for(auto&x:o)f>>x;
B T;for(int i=0;i<V;i++){auto it=id.find({o[i],o[(i+1)%V]});if(it==id.end()){puts("semente invalida");return 1;}T[it->second]=1;}
vector<vector<int>>cy;vector<int>p;vector<char>u(V);function<void(int,int)>go=[&](int s,int L){int x=p.back();if((int)p.size()==L){if(id.count({x,s})&&p[1]<p.back()){vector<int>q;for(int i=0;i<L;i++)q.push_back(id[{p[i],p[(i+1)%L]}]);cy.push_back(q);}return;}for(int y:g[x])if(y>s&&!u[y]){u[y]=1;p.push_back(y);go(s,L);p.pop_back();u[y]=0;}};
for(int L:{4,6})for(int s=0;s<V;s++){p={s};go(s,L);}
auto ham=[&](const B&t){vector<array<int,2>>a(V,{-1,-1});for(int i=t._Find_first();i<700;i=t._Find_next(i))for(int z=0;z<2;z++){int x=e[i][z],y=e[i][1-z];if(a[x][0]<0)a[x][0]=y;else if(a[x][1]<0)a[x][1]=y;else return false;}int q=-1,x=0,k=0;do{if(a[x][1]<0)return false;int y=a[x][0]!=q?a[x][0]:a[x][1];q=x;x=y;k++;}while(x);return k==V;};
if(!ham(T)){puts("semente nao ham");return 1;}
vector<B>pv(E);vector<char>h(E);int rk=0;auto add=[&](B t){for(int i=E-1;i>=0;i--)if(t[i]){if(h[i])t^=pv[i];else{h[i]=1;pv[i]=t;rk++;return;}}};add(T);
mt19937 R(7);long ac=0;auto t0=time(0);while(rk<beta-3&&time(0)-t0<150){auto&q=cy[R()%cy.size()];bool ok=1;for(size_t i=0;i<q.size();i++)ok&=T[q[i]]!=T[q[(i+1)%q.size()]];if(!ok)continue;B t=T;for(int i:q)t.flip(i);if(ham(t)){T=t;ac++;add(T);}}
printf("n=%d beta=%d rank=%d alvo=%d flips=%ld %s\n",n,beta,rk,beta-3,ac,rk==beta-3?"TIGHT":"incompleto");}
