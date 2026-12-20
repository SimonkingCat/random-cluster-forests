// All degree-eligible simple ten-vertex supports, no restriction on direct marks.
// For n=11 the last four vertices are designated independent marks of degree 2.
#include <algorithm>
#include <array>
#include <atomic>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <thread>
#include <vector>
#include <unordered_map>
using namespace std;
using U=uint64_t;using I=int64_t;
constexpr int N=11,P=55,D=22;
static int bit(int i,int j){if(i<j)swap(i,j);return i*(i-1)/2+j;}
static int pop(U &m){int b=__builtin_ctzll(m);m&=m-1;return b;}
struct Task{U mask;unsigned required;int n;};
struct Probe{int x,y;};
struct Part{U same;array<int,P> join;int blocks;};
struct Tables{
    int n,m,bot;
    vector<Part> parts;
    array<int,P> x{},y{};
    I bin[D][D]{};
    Tables(int n):n(n),m(n*(n-1)/2){
        for(int i=1;i<n;i++)for(int j=0;j<i;j++){int b=bit(i,j);x[b]=i;y[b]=j;}
        array<int,N> a{};
        unordered_map<U,int> id;
        auto generate=[&](auto&& self,int i,int mx)->void{
            if(i<n){for(int k=0;k<=mx+1;k++){a[i]=k;self(self,i+1,max(k,mx));}return;}
            U s=0;
            for(int e=0;e<m;e++)if(a[x[e]]==a[y[e]])s|=1ULL<<e;
            if(!s)bot=parts.size();
            id[s]=parts.size();
            Part p{};p.same=s;p.blocks=mx+1;parts.push_back(p);
        };
        parts.reserve(n==10?115975:678570);generate(generate,1,0);
        if(parts.size()>=(1<<20))throw logic_error("partition size");
        for(auto&p:parts){
            array<int,N> s{};for(int i=0;i<n;i++)s[i]=1<<i;
            for(U a=p.same;a;){int e=pop(a);s[x[e]]|=1<<y[e];s[y[e]]|=1<<x[e];}
            for(int e=0;e<m;e++){
                U h=p.same;
                if(!(h>>e&1))for(U a=s[x[e]];a;){int i=pop(a);for(U b=s[y[e]];b;)h|=1ULL<<bit(i,pop(b));}
                p.join[e]=id.at(h);
            }
        }
        for(int d=0;d<D;d++){bin[d][0]=1;for(int k=1;k<=d;k++)bin[d][k]=bin[d-1][k]+bin[d-1][k-1];}
    }
    vector<int> order(U mask)const{
        vector<int> r;array<U,N> inc{};
        for(U a=mask;a;){int j=pop(a);inc[x[j]]|=1ULL<<j;inc[y[j]]|=1ULL<<j;}
        while(mask){
            U chosen=0;
            for(int i=0;i<n;i++)if(U h=inc[i]&mask)
                if(!chosen||__builtin_popcountll(h)<__builtin_popcountll(chosen))chosen=h;
            mask^=chosen;while(chosen)r.push_back(pop(chosen));
        }
        reverse(r.begin(),r.end());return r;
    }
};
struct State{int a,b;I w;};
struct Dict{
    vector<State> entries;vector<int> index;
    Dict(){index.resize(4096);entries.reserve(8192);}
    void clear(size_t need){
        if(index.size()<2*need)while(index.size()<2*need)index.resize(index.size()*2);
        fill(index.begin(),index.end(),0);
        entries.clear();
    }
    void insert(int i,int j,I v){
        if(i>j)swap(i,j);
        size_t s=((U(i)*0x9e3779b97f4a7c15ULL+U(j)*0xbf58476d1ce4e5b9ULL)>>32)&(index.size()-1);
        while(index[s]){auto&x=entries[index[s]-1];if(x.a==i&&x.b==j){x.w+=v;return;}s=(s+1)&(index.size()-1);}
        entries.push_back({i,j,v});index[s]=entries.size();
    }
};
struct Result{U tests=0,ways=0,states=0,raw=0,bad=0,zero=0;};
struct Engine{
    const Tables&t;
    Dict f,g;
    Engine(const Tables&t):t(t){}
    Result test(Task task){
        Result out;
        auto order=t.order(task.mask);
        vector<Probe> probe;
        U active=0;
        for(int x=0;x<t.m;x++)for(int y=x+1;y<t.m;y++){
            unsigned marks=(1U<<t.x[x])|(1U<<t.y[x])|(1U<<t.x[y])|(1U<<t.y[y]);
            if(task.required&~marks)continue;
            probe.push_back({x,y});active|=1ULL<<x|1ULL<<y;
        }
        if(probe.empty())throw logic_error("zero probes");
        f.clear(1);f.insert(t.bot,t.bot,1);
        for(int e:order){
            g.clear(f.entries.size()*2);
            for(auto s:f.entries){
                g.insert(t.parts[s.a].join[e],s.b,s.w);
                g.insert(s.a,t.parts[s.b].join[e],s.w);
            }
            swap(f,g);
        }
        out.tests=probe.size();out.states=f.entries.size();
        I arr[D][P*P]{};
        int lo=D,hi=-1;
        for(auto s:f.entries){
            auto &a=t.parts[s.a],&b=t.parts[s.b];int d=a.blocks+b.blocks-2;
            hi=max(hi,d);lo=min(lo,d);out.ways+=s.w;
            U A=a.same&~b.same&active,B=b.same&~a.same&active;
            if(probe.size()<10){
                for(auto p:probe){
                    int h=int(A>>p.x&1)-int(B>>p.x&1);
                    int v=int(A>>p.y&1)-int(B>>p.y&1);
                    arr[d][P*p.x+p.y]+=s.w*h*v;
                }
            }else{
                for(U u=A;u;){int i=pop(u);I*z=arr[d]+P*i;
                    for(U v=u;v;)z[pop(v)]+=s.w;
                    for(U v=B;v;)z[pop(v)]-=s.w;
                }
                for(U u=B;u;){int i=pop(u);I*z=arr[d]+P*i;for(U v=u;v;)z[pop(v)]+=s.w;}
            }
        }
        if(out.ways!=(1ULL<<order.size()))throw logic_error("incomplete");
        for(auto p:probe){
            I v[D]{};bool zero=true,neg=false;
            for(int d=lo;d<=hi;d++){
                v[d]=arr[d][P*p.x+p.y]+arr[d][P*p.y+p.x];
                zero&=!v[d];neg|=v[d]<0;
            }
            out.zero+=zero;out.raw+=neg;if(!neg)continue;
            bool bad=false;
            for(int k=lo;k<=hi;k++){
                I z=0;for(int d=lo;d<=k;d++)z+=v[d]*t.bin[hi-d][k-d];
                if(z<0)bad=true;
            }
            out.bad+=bad;
        }
        return out;
    }
};
int main(int argc,char**argv){
    if(argc!=6)return 2;
    int n=atoi(argv[1]),mind=atoi(argv[2]),maxd=atoi(argv[3]),threads=atoi(argv[4]),stride=atoi(argv[5]);
    if((n!=10&&n!=11)||threads<1||stride<1||maxd>20)return 2;
    vector<Task> cases;
    U mask,count=0,total=0;
    ifstream in(n==10?"graphs-10.txt":"eleven.txt");
    while(in>>mask){
        total++;
        int m=__builtin_popcountll(mask);if(m<mind||m>maxd)continue;
        unsigned required=0;
        if(n==10){
            int degree[10]{};
            for(int i=1;i<n;i++)for(int j=0;j<i;j++)if(mask>>bit(i,j)&1){degree[i]++;degree[j]++;}
            if(*min_element(degree,degree+n)<2)continue;
            for(int i=0;i<n;i++)if(degree[i]==2)required|=1U<<i;
            if(__builtin_popcount(required)>4)continue;
        }else required=15<<7;
        if(count++%stride==0)cases.push_back({mask,required,n});
    }
    cout<<"n="<<n<<" m="<<mind<<".."<<maxd<<" input="<<total<<" eligible="<<count<<" stride="<<stride<<" selected="<<cases.size()<<endl;
    if(!count||(n==10&&total!=12005168))return 4;
    Tables t(n);vector<Result> results(cases.size());
    auto start=chrono::steady_clock::now();
    atomic<int>next{0};
    auto run=[&](){
        Engine engine(t);
        for(;;){size_t p=next++;if(p>=cases.size())break;results[p]=engine.test(cases[p]);}
    };
    vector<thread>workers;for(int j=0;j<threads;j++)workers.emplace_back(run);
    for(auto&x:workers)x.join();
    array<Result,21> r{};array<int,21> g{};int bad=0;
    for(size_t i=0;i<cases.size();i++){
        auto &v=results[i];int d=__builtin_popcountll(cases[i].mask);
        if(v.bad&&bad++<4)cout<<"FAIL "<<cases[i].mask<<' '<<v.bad<<endl;
        g[d]++;r[d].tests+=v.tests;r[d].ways+=v.ways;r[d].states+=v.states;r[d].raw+=v.raw;r[d].bad+=v.bad;r[d].zero+=v.zero;
    }
    for(int i=0;i<=maxd;i++)if(g[i])cout<<"m="<<i<<" graphs="<<g[i]<<" tests="<<r[i].tests<<" ordered="<<r[i].ways<<" states="<<r[i].states<<" raw="<<r[i].raw<<" zero="<<r[i].zero<<" bad="<<r[i].bad<<endl;
    cout<<"seconds="<<chrono::duration<double>(chrono::steady_clock::now()-start).count()<<endl;
    return bad?1:0;
}
