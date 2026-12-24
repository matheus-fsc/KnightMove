// rank certificado: passeios fechados explicitos por backbite; walk a b segundos
#include <bits/stdc++.h>
using namespace std; typedef bitset<704> B;
int main(int c,char**v){int a=atoi(v[1]),b=atoi(v[2]);double lim=atof(v[3]);int n=a*b;mt19937 g(7);
 vector<vector<int>> nb(n);map<pair<int,int>,int> id;int dr[]={1,2,-1,-2,1,2,-1,-2},dc[]={2,1,2,1,-2,-1,-2,-1};
 for(int x=0;x<n;x++)for(int k=0;k<8;k++){int r=x/b+dr[k],s=x%b+dc[k];if(r>=0&&r<a&&s>=0&&s<b){int y=r*b+s;nb[x].push_back(y);if(x<y)id.emplace(make_pair(x,y),id.size());}}
 int m=id.size(),alvo=m-n+1-3;vector<vector<int>> I(n,vector<int>(n,-1));for(auto&e:id)I[e.first.first][e.first.second]=I[e.first.second][e.first.first]=e.second;
 auto t0=chrono::steady_clock::now();auto T=[&]{return chrono::duration<double>(chrono::steady_clock::now()-t0).count();};
 // caminho inicial: backbite com crescimento
 vector<int> p={(int)(g()%n)},pos(n,-1);pos[p[0]]=0;vector<B> piv(m);vector<char> has(m,0);int rk=0;long fech=0,it=0;
 while(rk<alvo){ if((++it&1023)==0&&T()>lim)break;
  if(g()&1){reverse(p.begin(),p.end());for(int i=0;i<(int)p.size();i++)pos[p[i]]=i;}
  int u=p.back();
  if((int)p.size()<n){vector<int> f;for(int y:nb[u])if(pos[y]<0)f.push_back(y);if(f.size()){int y=f[g()%f.size()];pos[y]=p.size();p.push_back(y);continue;}}
  int y=nb[u][g()%nb[u].size()];int j=pos[y];if(j<0||j==(int)p.size()-2)continue;
  reverse(p.begin()+j+1,p.end());for(int i=j+1;i<(int)p.size();i++)pos[p[i]]=i;
  if((int)p.size()==n&&I[p[0]][p[n-1]]>=0){fech++;B x;vector<char> s(n,0);bool ok=1;for(int i=0;i<n;i++){int e=I[p[i]][p[(i+1)%n]];if(e<0||s[p[i]])ok=0;s[p[i]]=1;x.flip(e);}if(!ok)abort();
   for(int i=m-1;i>=0;i--)if(x[i]){if(has[i])x^=piv[i];else{piv[i]=x;has[i]=1;rk++;break;}}}}
 printf("%dx%d beta %d rank %d deficit<=%d %s fechados %ld %.1fs\n",a,b,m-n+1,rk,m-n+1-rk,rk==alvo?"TIGHT":"-",fech,T());}
