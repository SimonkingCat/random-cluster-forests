// Unmarked graph representatives + a multiset of four neighbourhoods.
// Mode all: no structural restriction beyond degree, independent marks.
// Mode triangle: all subgraphs of a stationary candidate, independent marks.
// Modes minimum and rest partition the 19-edge pass by a convenience split.
// Both require at least two possible mixed vertices. Neither part may be skipped.
#include <iostream>
#include <fstream>
#include <vector>
#include <string>
#include <numeric>
#include "possible.hpp"
using namespace std;
int main(int argc,char**argv){
 if(argc!=5)return 2;
 int r=atoi(argv[1]),lo=atoi(argv[2]),cap=atoi(argv[3]);
 string mode=argv[4];
 if(r<7||r>9||lo>cap||cap>21||(mode!="all"&&mode!="triangle"&&mode!="minimum"&&mode!="rest"))return 3;
 string name=to_string(r+4)+"-"+to_string(lo)+"-"+to_string(cap)+"-"+mode;
 ifstream in("graphs-"+to_string(r)+".txt");ofstream out(name+".dat");
 const int full=(1<<r)-1,marks=15<<r;
 int sz[512]{};vector<int> nb;
 for(int j=1;j<=full;j++)if((sz[j]=__builtin_popcount(j))>=2)nb.push_back(j);
 sort(nb.begin(),nb.end(),[&](int a,int b){return sz[a]!=sz[b]?sz[a]<sz[b]:a<b;});
 M base,raw=0,hist[22]{},checked=0,ct=0;
 while(in>>base){
   ++ct;int e=__builtin_popcountll(base);
   if(e+8>cap||e+cap<3*r)continue;
   G g;g.n=r+4;
   for(int i=1;i<r;i++)for(int j=0;j<i;j++)if(base>>bitno(i,j)&1)g.add(i,j);
   // The first batch uses connected interiors and at least three high degrees.
   if(mode=="minimum"&&!g.connected(full))continue;
   array<int,9> deg{},p{};
   for(int i=0;i<r;i++)deg[i]=g.degree(i);
   vector<array<int,512>> autom;
   auto perms=[&](auto&&self,int i,int avail)->void{
     if(i==r){
       bool id=true;for(int j=0;j<r;j++)id&=p[j]==j;if(id)return;
       array<int,512> act{};for(int a=1;a<=full;a++)act[a]=act[a&(a-1)]|(1<<p[__builtin_ctz(a)]);
       autom.push_back(act);return;
     }
     while(avail){
       int x=take(avail);if(deg[x]!=deg[i])continue;
       bool ok=true;
       for(int j=0;j<i;j++)if((g.A[i]>>j&1)!=(g.A[x]>>p[j]&1)){ok=false;break;}
       if(!ok)continue;
       p[i]=x;int rest=full;for(int j=0;j<=i;j++)rest^=1<<p[j];self(self,i+1,rest);
     }
   };
   perms(perms,0,full);
   array<int,4> N{};
   auto extend=[&](auto&&go,int t,int start,int m,array<int,9>d)->void{
     int need=0,high=0;
     for(int i=0;i<r;i++){if(d[i]+4-t<3)return;need+=max(0,3-d[i]);high+=d[i]>=4;}
     if(m+need>cap)return;
     if((mode=="minimum"||mode=="rest")&&m+need+max(0,(mode=="rest"?2:3)-high)>cap)return;
     if(t==4){
       if(m<lo)return;
       if(mode=="rest"&&high>=3&&g.connected(full))return;
       ++raw;
       auto a=N;sort(a.begin(),a.end());
       for(const auto&f:autom){
         auto b=N;for(int&x:b)x=f[x];sort(b.begin(),b.end());if(b<a)return;
       }
       ++checked;
       G h=g;
       for(int j=0;j<4;j++)for(int v=N[j];v;)h.add(r+j,take(v));
       if(mode!="all"){
         int stars=marks;
         if(mode=="minimum"||mode=="rest")for(int i=0;i<r;i++)if(d[i]==3)stars|=1<<i;
         UF u;u.prepare(h,stars);
         if(!u.possible(marks))return;
       }
       h.write(out,marks);hist[m]++;return;
     }
     for(int pos=start;pos<int(nb.size());pos++){
       int b=nb[pos];if(m+(4-t)*sz[b]>cap)break;
       N[t]=b;auto dd=d;for(int s=b;s;)dd[take(s)]++;
       go(go,t+1,pos,m+sz[b],dd);
     }
   };
   extend(extend,0,0,e,deg);
 }
 out.close();
 M total=0;for(int i=lo;i<=cap;i++){cout<<"m="<<i<<" selected="<<hist[i]<<'\n';total+=hist[i];}
 cout<<"mode="<<mode<<" base="<<ct<<" degree="<<raw<<" representatives="<<checked<<" emitted="<<total<<endl;
 return !out||!in.eof()||ct!=(r==7?1044:r==8?12346:274668);
}
