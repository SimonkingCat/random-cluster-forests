// Independent audit. For each subset build a spanning forest by search.
// No gain packing, recursive colouring state or numerical matrix test.
#include <iostream>
#include <fstream>
#include <algorithm>
#include <array>
#include <string>
#include <cassert>
#include <vector>
#include <queue>
using namespace std;
constexpr int maxp=10,maxm=16,maxd=28,maxk=8;
struct Cycle {int g[maxk];};
struct Item{int r=0;Cycle v[2]{};};
struct Graph{
 int u[maxm],v[maxm],n,m,k,t,adj[maxp]{},which[maxm];
 int mat[maxd][maxd];string tag;
 vector<Item> arr;
 int span(int S,int *out)const{
    int used=0,yes=0;
    for(int j=0;j<m;j++)if(S&(1<<j)){
       int q=1<<u[j],a=q;
       while(a){int b=__builtin_ctz(a);a&=a-1;
          for(int f=used&adj[b];f;f&=f-1){
             int e=__builtin_ctz(f),nxt=u[e]+v[e]-b;
             if(!(q>>nxt&1)){q|=1<<nxt;a|=1<<nxt;}
          }
       }
       if(!(q>>v[j]&1))used|=1<<j;
       else out[yes++]=j;
    }
    return yes;
 }
 void subset(int S,Item &it){
    // A BFS forest on this subset, restarted at unseen vertices.
    int seen=0,f=0,par[maxp],q[maxp],dist[maxp];
    for(int j=0;j<n;j++)if(!(seen>>j&1)){
       int l=0,r=1;q[0]=j;dist[j]=0;seen|=1<<j;
       while(l<r){
         int a=q[l++];
         for(int b=adj[a]&S;b;b&=b-1){
             int e=__builtin_ctz(b),w=u[e]+v[e]-a;
             if(seen>>w&1)continue;
             f|=1<<e;par[w]=e;q[r++]=w;dist[w]=dist[a]+1;seen|=1<<w;
         }
       }
    }
    it.r=__builtin_popcount(S^f);
    if(it.r>2)return;
    int c=0;
    for(int b=S^f;b;b&=b-1){
       int e=__builtin_ctz(b),x=v[e],y=u[e];
       auto &g=it.v[c++].g;
       if(which[e]>=0)g[which[e]]++;
       while(x!=y){
          bool take=dist[x]>=dist[y];int &a=take?x:y;
          int j=par[a];
          if(which[j]>=0)g[which[j]]+=(take?1:-1)*(u[j]==a?1:-1);
          a=u[j]+v[j]-a;
       }
    }
 }
 void load(int n0,const string&s){
    n=n0;tag=s;m=int(s.size())/2;assert(n<=maxp&&m<=maxm&&m>=1);
    fill(begin(adj),end(adj),0);
    for(int i=0;i<m;i++){
       u[i]=s[i*2]-'0';v[i]=s[i*2+1]-'0';adj[u[i]]|=1<<i;adj[v[i]]|=1<<i;
       which[i]=-1;
    }
    int a[maxm];k=span((1<<m)-1,a);assert(k<=maxk&&k==m-n+1);
    for(int i=0;i<k;i++)which[a[i]]=i;
    t=k*(k-1)/2;
    arr.clear();arr.resize(1<<m);
    for(int j=0;j<(1<<m);j++)subset(j,arr[j]);
 }
 void put(Cycle x,Cycle y,int sign){
    int a[maxd],ids[maxd],c=0;
    for(int i=1,b=0;i<k;i++)for(int j=0;j<i;j++,b++){
       int d=x.g[j]*y.g[i]-x.g[i]*y.g[j];
       if(d){ids[c]=b;a[c++]=d;}
    }
    for(int i=0;i<c;i++)for(int j=0;j<=i;j++)mat[ids[i]][ids[j]]+=sign*a[i]*a[j];
 }
 long long test(istream &input,int d,int np,int nn,int r,int s){
   assert(k==d);
   int twice=s<0?0:1<<s,om=r<0?0:1<<r,free=((1<<m)-1)^twice^om;
   assert(free);for(auto &a:mat)fill(begin(a),end(a),0);
   int p=0,b=0;
   for(int X=free;X;X=(X-1)&free){
      if(X<=(free^X))break;
      const Item &R=arr[X|twice], &B=arr[(free^X)|twice];
      if(R.r+B.r!=2)continue;
      if(R.r==1){b++;put(R.v[0],B.v[0],-1);}
      else {auto &C=R.r?R:B;p++;put(C.v[0],C.v[1],1);}
   }
   assert(p==np&&b==nn);
   for(int i=0;i<t;i++)for(int j=0;j<=i;j++){
     int z;input>>z;assert(input&&mat[i][j]==z);
   }
   return 1LL<<(__builtin_popcount(free)-1);
 }
};
int main(int argc,char**argv){
 for(int t=1;t<argc;t++){
    ifstream f(argv[t]);assert(f);Graph g;
    long long subsets=0,tests=0,pairs=0,elts=0;int n,k,p,b,i,j;string s;
    while(f>>n>>s){
       f>>k>>p>>b>>i>>j;assert(f);
       if(i<0){g.load(n,s);subsets+=g.arr.size();}
       assert(g.n==n&&g.tag==s);
       pairs+=g.test(f,k,p,b,i,j);
       tests++;elts+=g.t*(g.t+1)/2;
    }
    assert(f.eof()&&tests>0);
    cout<<tests<<" matrices "<<elts<<" lower triangle entries "<<subsets<<" subsets "<<pairs<<" unordered assignments OK"<<endl;
 }
}
