// Coefficients for two arbitrary gain coordinates in the forest limit.
#include <algorithm>
#include <array>
#include <cassert>
#include <fstream>
#include <iostream>
#include <vector>
#include <string>
#include <cstdlib>
#include <cstdint>
using namespace std;
using I=int64_t;
constexpr int NN=10,DD=9,RR=DD*(DD-1)/2;
struct Edge{int x,y; I h;};
struct State{
 int b[NN];I d[NN]{},v[2]{};int z=0;
 State(){for(int i=0;i<NN;i++)b[i]=i;}
 bool add(Edge e,int n){
   int p=b[e.x],q=b[e.y];I a=e.h-(d[e.x]-d[e.y]);
   if(p==q){if(z>=2)return false;assert(a);v[z++]=a;return true;}
   for(int i=0;i<n;i++)if(b[i]==p){b[i]=q;d[i]+=a;}
   return true;
 }
};
struct Mat{
 int m[RR][RR]{};
 void put(I v,I w,int sign,int k){
   int a[DD]{},b[DD]{};
   for(int i=0;i<k;i++){
     a[i]=int((v+4)&7)-4;b[i]=int((w+4)&7)-4;
     assert(abs(a[i])<=1&&abs(b[i])<=1);
     v=(v-a[i])/8;w=(w-b[i])/8;
   }
   assert(!v&&!w);
   int where[RR],u[RR],c=0;
   for(int i=1;i<k;i++)for(int j=0;j<i;j++){
     int x=a[j]*b[i]-a[i]*b[j];
     if(x){where[c]=i*(i-1)/2+j;u[c++]=x;}
   }
   for(int i=0;i<c;i++)for(int j=0;j<=i;j++)m[where[i]][where[j]]+=sign*u[i]*u[j];
 }
 void out(int k) const {
   for(int i=0;i<k*(k-1)/2;i++)for(int j=0;j<=i;j++)cout<<" "<<m[i][j];
   cout<<'\n';
 }
};
struct Job{
 int n,m,k;I mask;Edge e[22];
 Mat L;
 int pos=0,neg=0;
 void rec(int j,const State& a,const State& b){
   if(j==m){
     if(a.z+b.z!=2)return;
     if(a.z==1){neg++; L.put(a.v[0],b.v[0],-1,k);}
     else{auto &s=a.z?a:b;pos++; L.put(s.v[0],s.v[1],1,k);}
     return;
   }
   State s=a;
   if(s.add(e[j],n)&&s.z+b.z<=2)rec(j+1,s,b);
   s=b;
   if(s.add(e[j],n)&&a.z+s.z<=2)rec(j+1,a,s);
 }
 string code;
 void set(int v, string s){
   n=v;code=s;m=int(s.size())/2;k=0;
   assert(n<=9 && 2*m==int(s.size()) && m<=2*n-2 && m>=n+1);
   State init;
   for(int t=0;t<m;t++){
      int i=s[2*t]-'0',j=s[2*t+1]-'0';assert(i<n&&j>=0&&i>j);
      Edge z={i,j,0};
      if(init.b[i]==init.b[j]){z.h=I(1)<<(3*k);k++;}
      else {bool ok=init.add(z,n);assert(ok);}
      e[t]=z;
   }
   assert(k==m-n+1&&k<=DD);
 }
 void run(int rm=-1,int dbl=-1){
   pos=neg=0;L=Mat();
   State a,b;
   if(rm<0){bool ok=a.add(e[0],n);assert(ok);rec(1,a,b);}
   else {
      assert(dbl>=0&&dbl!=rm);
      bool ok=a.add(e[dbl],n)&&b.add(e[dbl],n);assert(ok);
      vector<Edge> old(e,e+m);
      int s=0;for(int i=0;i<m;i++)if(i!=rm&&i!=dbl)e[s++]=old[i];
      m-=2;
      if(m){ok=a.add(e[0],n);assert(ok);rec(1,a,b);}
      m+=2;copy(old.begin(),old.end(),e);
   }
   cout<<n<<" "<<code<<" "<<k<<" "<<pos<<" "<<neg<<" "<<rm<<" "<<dbl;
   L.out(k);
 }
};
int main(int argc,char**argv){
 assert(argc==3);
 bool pairs=string(argv[1])=="pairs";
 ifstream f(argv[2]);int n;string a;I cnt=0,p=0;
 while(f>>n>>a){
    Job J;J.set(n,a);
    J.run();cnt++;p+=I(1)<<(J.m-1);
    if(pairs)for(int i=0;i<J.m;i++)for(int j=0;j<J.m;j++)if(i!=j){J.run(i,j);cnt++;p+=I(1)<<(J.m-3);}
 }
 cerr<<cnt<<" matrices "<<p<<" pairs\n";
 cout.flush();return !cout;
}
