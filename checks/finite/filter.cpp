#define main oldmain
#include "../atlas.cpp"
#undef main
// Find all independent 4-sets for which the only vertices of degree 2 are marks.
vector<int> eligible(const Graph &g){
    int low=0;
    for(int i=0;i<10;i++){
        if(g.degree(i)<2)return{};
        if(g.degree(i)==2)low|=1<<i;
    }
    if(__builtin_popcount(low)>4)return{};
    vector<int> r;
    for(int i=0;i<10;i++)if(low>>i&1){
        if(low&g.adj[i])return{};
    }
    int can=1023^low;for(int u=low;u;u&=u-1)can&=~g.adj[__builtin_ctz(u)];
    auto choose=[&](auto&& self,int subset,int verts,int n)->void{
        if(!n){r.push_back(subset);return;}
        while(__builtin_popcount(verts)>=n){
            int v=__builtin_ctz(verts);verts&=verts-1;
            self(self,subset|(1<<v),verts&~g.adj[v],n-1);
        }
    };
    choose(choose,low,can,4-__builtin_popcount(low));return r;
}
int main(){
    u64 mask,total=0,marks=0,all=0;
    u64 hist[46]{},H[46]{};
    ifstream is("graphs-10.txt");
    ofstream os("cases.txt");
    while(is>>mask){
        ++all;Graph g(10,mask);auto v=eligible(g);if(v.empty())continue;
        ++total;marks+=v.size();
        int d=__builtin_popcountll(mask);++hist[d];H[d]+=v.size();
        os<<mask<<' '<<v.size();for(int x:v)os<<' '<<x;os<<'\n';
    }
    for(int i=0;i<46;i++)if(hist[i])cout<<i<<' '<<hist[i]<<' '<<H[i]<<'\n';
    os.close();
    cout<<"total "<<all<<" eligible "<<total<<" marked "<<marks<<" tests "<<3*marks<<endl;
    return !os||all!=12005168;
}
