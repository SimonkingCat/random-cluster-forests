// Exhaustive unlabeled simple graphs. Canonical code via equitable refinement,
// individualize a cell until discrete, skipping only transposable twins.
#include <algorithm>
#include <array>
#include <atomic>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <thread>
#include <vector>
#include <fstream>
#include <unordered_set>
using namespace std;
using u64=uint64_t;
using Cells=array<int,12>;
struct Graph {
    int n=0;
    Cells adj{};
    int degree(int i) const {return __builtin_popcount(adj[i]);}
    void add(int i,int j) {adj[i]|=1<<j;adj[j]|=1<<i;}
    u64 canonical(Cells color={},int nc=1) const {
        Cells p{};iota(p.begin(),p.begin()+n,0);
        while(nc<n) {
            array<u64,12> sig{};
            for(int i=0;i<n;i++){
                sig[i]=u64(color[i])<<48;
                for(int m=adj[i];m;m&=m-1) sig[i]+=u64(1)<<(4*color[__builtin_ctz(m)]);
            }
            sort(p.begin(),p.begin()+n,[&](int a,int b){return sig[a]<sig[b];});
            int nn=0;Cells blocks{};
            for(int i=0;i<n;i++){
                if(!i || sig[p[i]]!=sig[p[i-1]])++nn;
                color[p[i]]=nn-1;blocks[nn-1]|=1<<p[i];
            }
            if(nn!=nc){nc=nn;continue;}
            int cell=0;
            for(int i=0;i<nc;i++) if(__builtin_popcount(blocks[i])>=2 &&
                (!cell || __builtin_popcount(blocks[i])<__builtin_popcount(cell)))cell=blocks[i];
            u64 answer=~u64(0);int tried=0;
            for(int m=cell;m;m&=m-1) {
                int i=__builtin_ctz(m);bool twin=false;
                for(int t=tried;t;t&=t-1){
                    int j=__builtin_ctz(t);
                    if(!((adj[i]^adj[j])&~((1<<i)|(1<<j)))){twin=true;break;}
                }
                if(twin)continue;
                tried|=1<<i;auto next=color;next[i]=nc;
                answer=min(answer,canonical(next,nc+1));
            }
            return answer;
        }
        for(int i=0;i<n;i++)p[color[i]]=i;
        u64 code=0;
        for(int i=1;i<n;i++)for(int j=0;j<i;j++)if(adj[p[i]]&(1<<p[j]))
            code|=u64(1)<<(i*(i-1)/2+j);
        return code;
    }
    Graph(int order=1,u64 code=0):n(order){
        for(int i=1;i<n;i++)for(int j=0;j<i;j++)if((code>>(i*(i-1)/2+j))&1)add(i,j);
    }
};
int main(int argc,char **argv) {
    if(argc!=3)return 2;
    int limit=atoi(argv[1]),workers=atoi(argv[2]);
    if(limit>10||limit<2||workers<1)return 2;
    vector<u64> previous{0};
    for(int n=2;n<=limit;n++) {
        atomic<int> next{0};
        vector<vector<u64>> answers(workers);
        auto run=[&](int worker){
            auto &out=answers[worker];
            while(true) {
                int idx=next++; if(idx>=int(previous.size()))break;
                Graph old(n-1,previous[idx]);int minimum=n;
                for(int j=0;j<n-1;j++)minimum=min(minimum,old.degree(j));
                int low=0;for(int j=0;j<n-1;j++)if(old.degree(j)==minimum)low|=1<<j;
                for(int mask=0;mask<(1<<(n-1));mask++){
                    int d=__builtin_popcount(mask);
                    if(d>minimum+1 || (d==minimum+1 && (mask&low)!=low))continue;
                    auto g=old;g.n++;
                    for(int m=mask;m;m&=m-1)g.add(n-1,__builtin_ctz(m));
                    out.push_back(g.canonical());
                }
            }
        };
        vector<thread>threads;
        for(int i=0;i<workers;i++)threads.emplace_back(run,i);
        for(auto&t:threads)t.join();
        previous.clear();
        for(auto &v:answers)previous.insert(previous.end(),v.begin(),v.end());
        sort(previous.begin(),previous.end());previous.erase(unique(previous.begin(),previous.end()),previous.end());
        string filename="graphs-"+to_string(n)+".txt";
        ofstream f(filename);if(!f)throw runtime_error("output");
        for(auto x:previous)f<<x<<'\n';
        f.close();if(!f)throw runtime_error("short write");
        cout<<"order "<<n<<" graphs "<<previous.size()<<endl;
    }
}
