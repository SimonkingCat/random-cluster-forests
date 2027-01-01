// Ordered two-copy counts, grouped into products of symmetric four-terminal entries.
// v is the physical activity of a gate. t=1/q-1. No floating point or maximization solver.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdlib>
#include <iostream>
#include <map>
#include <numeric>
#include <string>
#include <vector>
#include <cstdint>
using namespace std;
#ifdef NDEBUG
#error requires assertions
#endif
using I=__int128_t;
using L=int64_t;
constexpr int N=120, P=15, K=23;
struct DS{
 int a[12]={0,1,2,3,4,5,6,7,8,9,10,11},r=0;
 void edge(int i,int j){
    int s=a[i],t=a[j];if(s==t)return;
    for(int& v:a)if(v==t)v=s;
    ++r;
 }
};
using Part=array<int,4>;
vector<Part> part;
int rk[P],idx[P][P],binom[K][K];
bool sub[P][P];
vector<pair<int,int>> rows;
vector<int> neg,pos,neutral;
struct Cut{int id;vector<pair<int,int>> c;};
vector<Cut> cut;
void init(){
 for(int a=0;a<2;a++)for(int b=0;b<3;b++)for(int d=0;d<4;d++){
    Part p{0,a,b,d};bool ok=true;
    for(int i=0;i<4;i++)if(p[p[i]]!=p[i])ok=false;
    if(ok)part.push_back(p);
 }
 assert(part.size()==P);
 for(int i=0;i<P;i++){
    for(int a=0;a<4;a++)rk[i]+=(part[i][a]!=a);
    for(int j=0;j<P;j++){
        sub[i][j]=true;
        for(int a=0;a<4;a++)if(part[j][a]!=part[j][part[i][a]])sub[i][j]=false;
    }
 }
 for(int i=0;i<P;i++)for(int j=i;j<P;j++){
    int id=rows.size();idx[i][j]=idx[j][i]=id;rows.push_back({i,j});
    auto x=[](int k){return int(part[k][0]==part[k][1]);};
    auto y=[](int k){return int(part[k][2]==part[k][3]);};
    int f=(x(i)-x(j))*(y(i)-y(j));
    (f<0?neg:f>0?pos:neutral).push_back(id);
 }
 assert(rows.size()==N);
 for(int h=6;h>=0;h--)for(int id=0;id<N;id++){
   auto [i,j]=rows[id];if(rk[i]+rk[j]!=h || sub[i][j] || sub[j][i])continue;
   Cut a{id,{}};
   for(int k=0;k<N;k++){
       auto [u,v]=rows[k];
       int b=(int(sub[u][i])-int(sub[v][i]))*(int(sub[u][j])-int(sub[v][j]));
       if(b)a.c.push_back({k,b});
   }
   cut.push_back(a);
 }
 assert(cut.size()==60);
 for(int i=0;i<K;i++){binom[i][0]=1;for(int j=1;j<=i;j++)binom[i][j]=binom[i-1][j]+binom[i-1][j-1];}
}
struct Mon{int r;L mass;};
struct Single{array<vector<Mon>,4> w;};
Single V[256][P][P];
int remap[P][64];
void pre(int num,int den){
 for(int i=0;i<P;i++)for(int s=0;s<64;s++){
   DS d;for(int j=0;j<4;j++)d.edge(j,part[i][j]);
   int k=0;for(int l=0;l<4;l++)for(int j=l+1;j<4;j++,k++)if((s>>k)&1)d.edge(l,j);
   Part v;for(int j=0;j<4;j++)v[j]=find(d.a,d.a+4,d.a[j])-d.a;
   remap[i][s]=find(part.begin(),part.end(),v)-part.begin();assert(remap[i][s]<P);
 }
 L a[P][P]={};
 for(int i=0;i<P;i++)for(int s=0;s<64;s++){
    L w=1;for(int j=0;j<6;j++)w*=s>>j&1?num:den;
    a[i][remap[i][s]]+=w;
 }
 for(int g=0;g<256;g++)for(int i=0;i<P;i++)for(int j=0;j<P;j++){
    L w[4][12]={};
    for(int x=0;x<P;x++)if(a[i][x])for(int y=0;y<P;y++)if(a[j][y]){
       DS d;
       for(int k=0;k<4;k++){
          d.edge(k,part[x][k]);d.edge(4+k,4+part[y][k]);
          if(g>>k&1)d.edge(k,8+k);
          if(g>>(k+4)&1)d.edge(4+k,8+k);
       }
       int rr=d.r-(num==0?rk[i]+rk[j]:0);assert(0<=rr&&rr<=11);
       int b=2*(d.a[8]==d.a[9])+(d.a[10]==d.a[11]);
       w[b][rr]+=a[i][x]*a[j][y];
    }
    for(int b=0;b<4;b++)for(int l=0;l<12;l++)if(w[b][l])V[g][i][j].w[b].push_back({l,w[b][l]});
 }
}
using Matrix=array<I,N*N>;
using Tensor=array<Matrix,K>;
void form(const string& s,Tensor& a){
 int doubles=0,singles=0;
 for(int i=0;i<8;i++)(s[i]=='2'?doubles:singles)|=int(s[i]!='0')<<i;
 for(int b=singles;;b=(b-1)&singles){
    int g=doubles|b,h=doubles|(singles^b);
    for(int i=0;i<P;i++)for(int j=0;j<P;j++){
       auto &x=V[g][i][j].w;
       if(x[3].empty()&&x[2].empty())continue;
       for(int u=0;u<P;u++)for(int v=0;v<P;v++){
          auto &y=V[h][u][v].w;int z=idx[i][u]*N+idx[j][v];
          for(auto r:x[3])for(auto t:y[0])a[r.r+t.r][z]+=I(r.mass)*t.mass;
          for(auto r:x[2])for(auto t:y[1])a[r.r+t.r][z]-=I(r.mass)*t.mass;
       }
    }
    if(!b)break;
 }
 for(int i=0;i<K-1;i++)for(int j=i+1;j<K;j++)for(int h=0;h<N*N;h++)
      a[i][h]+=a[j][h]*binom[j][i];
}
vector<string> orbits(){
 vector<string> all;
 for(int a=0;a<6561;a++){
    string s;int t=a;
    for(int i=0;i<8;i++){s+=char('0'+t%3);t/=3;}
    bool ok=true;
    for(int i=0;i<4;i++)if(s[i]=='0'&&s[i+4]=='0')ok=false;
    for(int b=0;b<16;b++){
       string w;
       for(int i=0;i<8;i++){
          int j=i^((b&4)?2:0)^((b&8)?4:0);
          w+=s[j^((b>>(i/2%2))&1)];
       }
       if(w<s)ok=false;
    }
    if(ok)all.push_back(s);
 }
 assert(all.size()==351);sort(all.begin(),all.end());
 return all;
}
struct Stats {long long pay=0,tests=0,extra=0,terms=0;};
void transpose(Matrix& w){for(int i=0;i<N;i++)for(int j=0;j<i;j++)swap(w[i*N+j],w[j*N+i]);}
bool reduce(Matrix& w,Stats& stat){
 for(int i=0;i<N;i++){
    I* r=&w[i*N];
    for(auto &a:cut)if(r[a.id]<0){
        ++stat.pay;assert(r[a.id]>-(I(1)<<124));
        I z=-r[a.id];
        for(auto [j,t]:a.c){
           assert(r[j]>-(I(1)<<124)&&r[j]<(I(1)<<124));
           r[j]-=t*z;
        }
    }
 }
 return true;
}
bool done(const Matrix& w){for(I x:w)if(x<0)return false;return true;}
bool handle(const Matrix& v,Stats& s){
 if(done(v))return true;
 for(int x=0;x<2;x++){
   Matrix w=v;Stats a;
   if(x)transpose(w);
   reduce(w,a);transpose(w);reduce(w,a);
   if(done(w)){s.pay+=a.pay;return true;}
 }
 return false;
}
vector<pair<int,int>> rays(){
 vector<pair<int,int>> Q;
 for(int a:neutral)Q.push_back({a,-1});
 for(int a:pos){Q.push_back({a,-1});for(int b:neg)Q.push_back({a,b});}
 return Q;
}
bool freetest(const Matrix& v,Stats& s){
 static auto D=rays();
 for(auto [a,b]:D)for(auto [i,j]:D){
   ++s.tests;
   if(v[a*N+i]+(b<0?0:v[b*N+i])+(j<0?0:v[a*N+j])+(b<0||j<0?0:v[b*N+j])<0)return false;
 }
 return true;
}
// The order is lexicographic on all 120 pairs, restricted to incomparable
// pairs. A pivot can charge either the right or the left comparison.
bool extra(const string& g,int power,const Matrix& v,Stats& s){
    static auto sorted=[](){
       auto b=cut;
       sort(b.begin(),b.end(),[](auto& x,auto& y){return x.id<y.id;});
       return b;
    }();
    int d,den,m;
    string line;
    if(!(cin>>line>>d>>den>>m))return false;
    assert(line==g && d==power && 1<=den && den<=8 && m>0 && m<=14400);
    Matrix w=v;for(auto& x:w)x*=den;
    int last=-1;
    for(int r=0;r<m;r++){
          string amount;int i;
          assert(cin>>i>>amount);
          assert(last<i && i<14400 && amount.size()<=22);last=i;
          I a=0;for(char c:amount){assert('0'<=c&&c<='9');a=10*a+(c-'0');}
          assert(a>0 && a<(I(1)<<71));
          bool left=i>=7200;i%=7200;
          int k=left?i%120:i/60, col=left?i/120:i%60;
          for(auto [j,b]:sorted[col].c) w[left?j*N+k:k*N+j]-=a*b;
    }
    s.extra++;s.terms+=m;
    return done(w);
}
static Tensor Y;

int main(int argc,char**argv){
 assert(argc==3);int num=atoi(argv[1]),den=atoi(argv[2]);assert((num==0&&den==1)||(num==2&&den==3));
 init();pre(num,den);
 auto C=orbits();
 cout<<"K4 "<<num<<"/"<<den<<" state pairs "<<N<<" comparisons "<<cut.size()<<" rays "<<rays().size()<<" orbits "<<C.size()<<"\n";
 long long count=0,ok=0,polys=0,fail=0;
 Stats stats;
 for(auto &g:C){
    bool low=true;
    for(int i=0;i<4;i++)if(g[i]+g[i+4]>2*'0'+2)low=false;
    if(!num&&!low)continue;
    count++;Y={};form(g,Y);
    bool good=true;
    for(int d=0;d<K;d++){
       auto &v=Y[d];
       if(all_of(v.begin(),v.end(),[](I a){return !a;}))continue;
       polys++;
       if(num?handle(v,stats):freetest(v,stats))continue;
       if(num && extra(g,d,v,stats))continue;
       if(good)cout<<"failed "<<g<<" first power "<<d<<"\n";
       good=false;fail++;
    }
    if(good)ok++;
 }
 cout<<"tested "<<count<<" passed "<<ok<<" nonzero matrices "<<polys<<" unpaid matrices "<<fail<<" debits "<<stats.pay<<" direct ray checks "<<stats.tests<<endl;
 cout<<"joint matrices "<<stats.extra<<" rational terms "<<stats.terms<<endl;
 string rest;if(num){assert(!(cin>>rest));assert(cin.eof());}
 if(num)assert(count==351&&polys==6289&&stats.extra==405&&stats.terms==201598);
 else assert(count==66&&polys==269&&stats.tests==15109461);
 assert(count==ok&&fail==0);
 return 0;
}
