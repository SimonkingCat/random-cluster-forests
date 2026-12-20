// All simple graphs through 9 vertices. Both probes may already be graph edges.
// Compress complementary colors by the two partitions before evaluating queries.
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
using U=uint64_t;using I=int64_t;constexpr int N=9,P=36,Q=P*P,D=2*N;
static int bit(int i,int j){if(i<j)swap(i,j);return i*(i-1)/2+j;}
static int pop(U &m){int b=__builtin_ctzll(m);m&=m-1;return b;}
struct Part{U same=0;int blocks=0;array<U,P> bridge{};array<uint16_t,P> join{};};
struct Tables{
    int n,m;int bot=-1;
    vector<Part> part;
    array<int,P>x{},y{};
    I bin[D][D]{};
    explicit Tables(int n):n(n),m(n*(n-1)/2){
        for(int i=1;i<n;i++)for(int j=0;j<i;j++){int b=bit(i,j);x[b]=i;y[b]=j;}
        array<int,N> a{};unordered_map<U,int> id;
        auto generate=[&](auto&& self,int i,int maxv)->void{
            if(i<n){for(int k=0;k<=maxv+1;k++){a[i]=k;self(self,i+1,max(k,maxv));}return;}
            Part p;p.blocks=maxv+1;array<U,N*N> cross{};
            for(int e=0;e<m;e++){
                int u=a[x[e]],v=a[y[e]];if(u>v)swap(u,v);
                if(u==v)p.same|=1ULL<<e;else cross[u*N+v]|=1ULL<<e;
            }
            for(int e=0;e<m;e++){
                int u=a[x[e]],v=a[y[e]];if(u>v)swap(u,v);
                p.bridge[e]=cross[u*N+v];
            }
            if(!p.same)bot=part.size();
            id[p.same]=part.size();part.push_back(p);
        };
        generate(generate,1,0);
        if(part.size()>=65536)throw logic_error("code size");
        for(auto&p:part)for(int j=0;j<m;j++)p.join[j]=id.at(p.same|p.bridge[j]);
        for(int d=0;d<D;d++){bin[d][0]=1;for(int k=1;k<=d;k++)bin[d][k]=bin[d-1][k]+bin[d-1][k-1];}
    }
    vector<int> order(U mask)const{
        vector<int> ans;array<U,N> inc{};
        for(U a=mask;a;){int j=pop(a);inc[x[j]]|=1ULL<<j;inc[y[j]]|=1ULL<<j;}
        while(mask){
            U best=0;
            for(int i=0;i<n;i++)if(U h=inc[i]&mask)
                if(!best||__builtin_popcountll(h)<__builtin_popcountll(best))best=h;
            mask^=best;while(best)ans.push_back(pop(best));
        }
        reverse(ans.begin(),ans.end());return ans;
    }
};
struct State{uint32_t code;I w;};
struct Dict{
    vector<State> entries;vector<int> index;
    Dict(){index.resize(8192);entries.reserve(8192);}
    size_t slot(uint32_t v) const {return ((v*0x9e3779b97f4a7c15ULL)>>22)&(index.size()-1);}
    void clear(size_t need){
        if(index.size()<3*need) {while(index.size()<3*need) index.resize(index.size()*2);fill(index.begin(),index.end(),0);}
        else fill(index.begin(),index.end(),0);
        entries.clear();
    }
    void insert(int i,int j,I v){
        if(i>j)swap(i,j);
        uint32_t code=(uint32_t(i)<<16)|j;
        size_t s=slot(code);
        while(index[s]){auto&x=entries[index[s]-1];if(x.code==code){x.w+=v;return;}s=(s+1)&(index.size()-1);}
        entries.push_back({code,v});index[s]=entries.size();
    }
};
