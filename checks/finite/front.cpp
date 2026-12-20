// Complementary-colour transfer with vertex forgetting. No floating point signs.
#include <iostream>
#include <fstream>
#include <algorithm>
#include <array>
#include <atomic>
#include <vector>
#include <thread>
#include <chrono>
#include <unordered_map>
#include "possible.hpp"
using namespace std;
using I=int64_t;
constexpr int W=10,B=17,R=(1<<B)-1,D=32;
struct Part{M same=0;int alone[W]{};int link[45]{};};
struct Table{
 vector<Part> p;
 I bin[D][D]{};
 Table(){
   p.reserve(115975);
   unordered_map<M,int> id;
   int a[W]{};
   auto gen=[&](auto&&self,int i,int mx)->void{
     if(i==W){
       M s=0;for(int b=1;b<W;b++)for(int c=0;c<b;c++)if(a[b]==a[c])s|=1ULL<<bitno(b,c);
       id[s]=p.size();p.emplace_back();p.back().same=s;return;
     }
     // Give small codes to partitions using just early slots.
     for(int j=mx+1;j>=0;j--){a[W-1-i]=j;self(self,i+1,max(j,mx));}
   };
   gen(gen,0,-1);
   if(p.size()!=115975||id.at(0)!=0||p.size()>R)throw logic_error("partition table");
   for(auto&v:p){
     int eq[W]{};
     for(int i=0;i<W;i++){
       M mask=0;eq[i]=1<<i;
       for(int j=0;j<W;j++)if(j!=i){
         M bit=1ULL<<bitno(i,j);mask|=bit;if(v.same&bit)eq[i]|=1<<j;
       }
       v.alone[i]=id.at(v.same&~mask);
     }
     for(int i=1;i<W;i++)for(int j=0;j<i;j++){
       int e=bitno(i,j);M s=v.same;
       if(!(s>>e&1))for(int x=eq[i];x;){int l=take(x);for(int y=eq[j];y;)s|=1ULL<<bitno(l,take(y));}
       v.link[e]=id.at(s);
     }
   }
   for(int d=0;d<D;d++){bin[d][0]=1;for(int k=1;k<=d;k++)bin[d][k]=bin[d-1][k]+bin[d-1][k-1];}
 }
};
struct State{M code;I w;};
struct Pool{
 vector<State> a;vector<unsigned> idx;
 Pool(){idx.resize(128);a.reserve(128);}
 void clear(size_t bound){
   size_t size=16;while(size<bound*2)size*=2;
   idx.resize(size);fill(idx.begin(),idx.end(),0);a.clear();
 }
 void put(unsigned x,unsigned y,unsigned d,I w){
   if(x>y)swap(x,y);
   M z=x+(M(y)<<B)+(M(d)<<(2*B));
   size_t mask=idx.size()-1;
   size_t s=((z*0x9e3779b97f4a7c15ULL)>>32)&mask;
   while(idx[s]){auto&r=a[idx[s]-1];if(r.code==z){r.w+=w;return;}s=(s+1)&mask;}
   a.push_back({z,w});idx[s]=a.size();
 }
};
struct Count{
 M graphs=0,ways=0,raw=0,zero=0,bad=0,work=0;
 void merge(const Count&r){graphs+=r.graphs;ways+=r.ways;raw+=r.raw;zero+=r.zero;bad+=r.bad;work+=r.work;}
};
struct Engine{
 const Table&t;Pool f,g;
 Engine(const Table&t):t(t){}
 Count test(const G&h,bool common=false){
   Count res;res.graphs=1;
   f.clear(1);f.put(0,0,0,1);
   int slot[16]{},active=15,remain=(1<<h.n)-1,freeSlots=((1<<W)-1)^15,used=0;
   for(int i=0;i<4;i++)slot[i]=i;
   auto alloc=[&](int v){
     if(!(active>>v&1)){
       if(!freeSlots)throw logic_error("frontier too wide");
       slot[v]=take(freeSlots);active|=1<<v;
     }
   };
   auto step=[&](int e,int forget){
     ++used;res.work+=f.a.size();
     g.clear(f.a.size()*2);
     for(auto s:f.a){
       unsigned a=s.code&R,b=(s.code>>B)&R,d=s.code>>(2*B);
       int a1=t.p[a].link[e],b1=t.p[b].link[e];
       if(forget<0){
         g.put(a1,b,d+(a==unsigned(a1)),s.w);g.put(a,b1,d+(b==unsigned(b1)),s.w);
       }else{
         g.put(t.p[a1].alone[forget],t.p[b].alone[forget],d+(a==unsigned(a1)),s.w);
         g.put(t.p[a].alone[forget],t.p[b1].alone[forget],d+(b==unsigned(b1)),s.w);
       }
     }
     swap(f,g);
   };
   while(remain&~15){
     int best=100000,v=-1;
     for(int cand=remain&~15;cand;){
       int i=take(cand),adj=h.A[i]&remain;
       int score=100*__builtin_popcount((adj|(1<<i))&~active)+10*__builtin_popcount(adj)-__builtin_popcount(adj&15);
       if(score<best){best=score;v=i;}
     }
     alloc(v);int u=slot[v],nb=h.A[v]&remain;
     if(!nb)for(auto&s:f.a){
       unsigned a=s.code&R,b=(s.code>>B)&R;
       s.code=(s.code&~((1ULL<<(2*B))-1))|M(t.p[a].alone[u])|(M(t.p[b].alone[u])<<B);
     }
     while(nb){int w=take(nb);alloc(w);step(bitno(u,slot[w]),nb?-1:u);}
     remain^=1<<v;active^=1<<v;freeSlots|=1<<u;
   }
   for(int i=1;i<4;i++)for(int s=h.A[i]&((1<<i)-1);s;)step(bitno(i,take(s)),-1);
   if(used!=h.m||h.m>=D)throw logic_error("edge count");
   I val[3][D]{};int top=0;
   for(auto s:f.a){
     M a=t.p[s.code&R].same,b=t.p[(s.code>>B)&R].same;int d=s.code>>(2*B);
     if(a>=64||b>=64||d>=D)throw logic_error("final slots");
     res.ways+=s.w;top=max(top,d);
     auto df=[&](int i){return int(a>>i&1)-int(b>>i&1);};
     val[0][d]+=s.w*df(0)*df(common?1:5);
     val[1][d]+=s.w*df(1)*df(common?2:4);
     val[2][d]+=s.w*df(2)*df(common?0:3);
   }
   if(res.ways!=(1ULL<<h.m))throw logic_error("multiplicity");
   for(auto&r:val){
     bool zero=true,neg=false,bad=false;
     for(int j=0;j<=top;j++){zero&=r[j]==0;neg|=r[j]<0;}
     res.zero+=zero;res.raw+=neg;
     if(neg)for(int k=0;k<=top;k++){I z=0;for(int j=0;j<=k;j++)z+=r[j]*t.bin[top-j][k-j];bad|=z<0;}
     res.bad+=bad;
   }
   return res;
 }
};
int main(int argc,char**argv){
 if(argc!=4&&argc!=5)return 2;
 bool common=argc==5;
 if(common&&string(argv[4])!="common")return 2;
 ifstream in(argv[1]);int threads=atoi(argv[2]),stride=atoi(argv[3]);
 if(stride<1||threads<1)return 3;
 vector<G> cases;int n,rows=0;
 while(in>>n){
   if(n<4||n>14)return 4;
   G g;g.n=n;
   for(int i=1;i<n;i++){int nb;if(!(in>>nb)||nb<0||nb>=(1<<i))return 5;while(nb)g.add(i,take(nb));}
   if(common&&g.A[3])return 5;
   if(rows++%stride==0)cases.push_back(g);
 }
 if(!in.eof()||!rows)return 6;
 cout<<"input="<<rows<<" stride="<<stride<<" selected="<<cases.size()<<endl;
 Table t;
 auto start=chrono::steady_clock::now();
 using Counts=array<Count,D>;
 vector<Counts> results(threads);
 atomic<int> next{0},bad{0};
 auto run=[&](int i){
   Engine e(t);
   for(;;){
     int lo=next.fetch_add(32);if(lo>=int(cases.size()))break;
     for(int j=lo;j<min(int(cases.size()),lo+32);j++){
       const auto&g=cases[j];auto r=e.test(g,common);results[i][g.m].merge(r);
       if(r.bad&&bad++<5)cerr<<"Failed row "<<1+j*stride<<endl;
     }
   }
 };
 vector<thread> pool;for(int i=0;i<threads;i++)pool.emplace_back(run,i);
 for(auto&x:pool)x.join();
 for(int d=0;d<D;d++){
   Count r;for(auto&x:results)r.merge(x[d]);if(!r.graphs)continue;
   cout<<"m="<<d<<" sets="<<r.graphs<<" tests="<<r.graphs*3<<" ordered="<<r.ways<<" work="<<r.work<<" raw="<<r.raw<<" zero="<<r.zero<<" bad="<<r.bad<<endl;
 }
 cout<<"seconds="<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
 return bad?1:0;
}
