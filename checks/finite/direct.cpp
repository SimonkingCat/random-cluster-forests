// All simple supports on k=3 or k=4 marks with arbitrary direct bonds.
// For k=3 an extra isolated slot is printed and ignored by the common-root test.
#include <iostream>
#include <fstream>
#include <vector>
#include <numeric>
#include <string>
#include "possible.hpp"
using namespace std;
using A=array<int,4>;
struct Direct{int mask,e;A lower{};vector<A> sym;};
int main(int argc,char**argv){
 if(argc!=5)return 2;
 int r=atoi(argv[1]),k=atoi(argv[2]),cap=atoi(argv[3]),skipEmpty=atoi(argv[4]);
 if(r<7||r>9||k<3||k>4||cap>20||cap<15)return 2;
 string name="direct-"+to_string(r+k)+"-"+to_string(k)+"-"+to_string(cap)+"-"+to_string(skipEmpty);
 ifstream in("graphs-"+to_string(r)+".txt"),sm("graphs-"+to_string(k)+".txt");
 ofstream out(name+".dat");
 const int full=(1<<r)-1,marks=15<<r;
 int sz[512]{};vector<int> nb;
 for(int j=0;j<=full;j++){sz[j]=__builtin_popcount(j);nb.push_back(j);}
 sort(nb.begin(),nb.end(),[&](int a,int b){return sz[a]!=sz[b]?sz[a]<sz[b]:a<b;});
 int mask;vector<Direct> ds;
 while(sm>>mask){
   if(skipEmpty&&!mask)continue;
   Direct t{};t.mask=mask;t.e=__builtin_popcount(mask);
   for(int i=0;i<k;i++){
     int z=0;for(int j=0;j<k;j++)if(i!=j)z+=mask>>bitno(i,j)&1;
     t.lower[i]=max(0,2-z);
   }
   A p{0,1,2,3};
   do{
     bool ok=true;
     for(int i=0;i<k;i++)for(int j=0;j<i;j++)if((mask>>bitno(i,j)&1)!=(mask>>bitno(p[i],p[j])&1))ok=false;
     if(ok)t.sym.push_back(p);
   }while(next_permutation(p.begin(),p.begin()+k));
   ds.push_back(t);
 }
 if(!sm.eof()||int(ds.size())!=(k==3?4:11)-(skipEmpty?1:0))return 4;
 M base,hist[22]{},ct=0;
 while(in>>base){
   ++ct;int e=__builtin_popcountll(base);
   if(e+k>cap||e+cap<3*r)continue;
   G g;g.n=r+4;
   for(int i=1;i<r;i++)for(int j=0;j<i;j++)if(base>>bitno(i,j)&1)g.add(i,j);
   array<int,9> deg{},p{};int deficit=0;
   for(int i=0;i<r;i++){deg[i]=g.degree(i);deficit+=max(0,3-deg[i]);}
   if(deficit+e>cap)continue;
   vector<array<int,512>> autom;
   auto perms=[&](auto&&self,int i,int avail)->void{
     if(i==r){
       bool id=true;for(int j=0;j<r;j++)id&=p[j]==j;if(id)return;
       array<int,512> act{};
       for(int a=1;a<=full;a++)act[a]=act[a&(a-1)]|(1<<p[__builtin_ctz(a)]);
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
   for(auto&t:ds){
     int init=t.e+e;int tail[5]{};
     for(int j=k-1;j>=0;j--)tail[j]=tail[j+1]+t.lower[j];
     if(init+max(tail[0],deficit)>cap)continue;
     A N{};
     auto extend=[&](auto&&go,int a,int m,array<int,9>d)->void{
       int need=0,mandatory=0;
       for(int i=0;i<r;i++){
         if(d[i]+k-a<3)return;
         need+=max(0,3-d[i]);if(d[i]+k-a==3)mandatory|=1<<i;
       }
       if(m+need>cap)return;
       for(auto&f:t.sym){
         for(int j=0;j<a;j++){
           if(f[j]>=a||N[f[j]]>N[j])break;
           if(N[f[j]]<N[j])return;
         }
       }
       if(a==k){
         for(const auto&perm:autom){
           A L{};for(int j=0;j<k;j++)L[j]=perm[N[j]];
           for(const auto&f:t.sym)for(int j=0;j<k;j++){
             if(L[f[j]]>N[j])break;
             if(L[f[j]]<N[j])return;
           }
         }
         G h=g;
         for(int j=0;j<k;j++){
           for(int b=N[j];b;)h.add(r+j,take(b));
           for(int i=0;i<j;i++)if(t.mask>>bitno(j,i)&1)h.add(r+j,r+i);
         }
         h.write(out,marks);hist[m]++;return;
       }
       for(int b:nb){
         if(m+sz[b]+tail[a+1]>cap)break;
         if((mandatory&~b)||sz[b]<t.lower[a])continue;
         N[a]=b;auto dd=d;for(int s=b;s;)dd[take(s)]++;
         go(go,a+1,m+sz[b],dd);
       }
     };
     extend(extend,0,init,deg);
   }
 }
 out.close();
 M total=0;for(int i=0;i<=cap;i++)if(hist[i]){cout<<"m="<<i<<" selected="<<hist[i]<<'\n';total+=hist[i];}
 cout<<"marks="<<k<<" skipEmpty="<<skipEmpty<<" base="<<ct<<" emitted="<<total<<endl;
 return !out||!in.eof()||!total||ct!=(r==7?1044:r==8?12346:274668);
}
