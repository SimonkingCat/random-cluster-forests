// Direct labeled-color enumeration. No partition compression or shared headers.
#include <cstdint>
#include <iostream>
#include <fstream>
#include <sstream>
#include <algorithm>
#include <array>
#include <cassert>
#include <vector>
using namespace std;
using I=int64_t;
struct Case{
    int n,i,j,u,v;uint64_t m;
    void read(istream&f){f>>n>>m>>i>>j>>u>>v;assert(f);}
};
struct Event {int x,y,j,s,o;};
struct Graph{
    int p[9],blocks;
    Graph(int n):blocks(n){for(int i=0;i<n;i++)p[i]=i;}
    int root(int i){while(p[i]!=i)i=p[i];return i;}
    void add(int a,int b){
        int x=root(a),y=root(b);if(x==y)return;
        p[x]=y;--blocks;
    }
    Event get(const Case&h){
        int a=root(h.i),b=root(h.j),c=root(h.u),d=root(h.v);
        bool x=a==b,y=c==d;
        int s=((a==c&&b==d)-(a==d&&b==c));
        int J=abs(s);
        return {x,y,J,s,int(!x&&!y&&!J)};
    }
};
I steps=0;
struct Calc {
    I val[4][21]{};
    int bottom=18,top=0;
    Calc(const Case&w,int skip=-1,int both=-1){
        pair<int,int> E[18];int id=0,m=0;Graph empty(w.n);
        for(int x=1;x<w.n;x++)for(int y=0;y<x;y++,id++)if(w.m>>id&1){
            if(id==skip)continue;
            if(id==both){empty.add(x,y);continue;}
            assert(m<18); E[m++]={x,y};
        }
        assert(m<18);
        for(int r=0;r<1<<m;r++){
            Graph a=empty,b=empty;
            for(int t=0;t<m;t++)(r>>t&1?a:b).add(E[t].first,E[t].second);
            int k=a.blocks+b.blocks-2;
            bottom=min(k,bottom);top=max(k,top);
            auto A=a.get(w);auto B=b.get(w);
            int d=A.x*(A.y-B.y),j=A.j,t=A.s*B.s;
            int F=j-d;
            // Ordered term of C-J P(X or Y)-4 J+ J-.
            val[0][k]+=2*(d-j*(B.x||B.y)-4*(A.s==1&&B.s==-1));
            // Ordered term of (2-k U)j-j^2-k C-omega^2.
            val[1][k]+=2*(F-t+j*B.o);
            val[1][k+1]+=2*(d+j*(1-B.o-B.j));
            val[2][k]+=2*(j*B.j-t);
            val[3][k]+=2*(j*B.j+t);
        }
        steps+=1<<m;
    }
    vector<I> get(int z)const{
        return vector<I>(val[z]+bottom,val[z]+top+1+(z==1));
    }
};
bool passes(const vector<I>&a){
    I B[20][20]{};int n=int(a.size())-1;
    for(int i=0;i<=n;i++){B[i][0]=1;for(int j=1;j<=i;j++)B[i][j]=B[i-1][j-1]+B[i-1][j];}
    for(int i=0;i<=n;i++){
        I s=0;for(int j=0;j<=i;j++)s+=B[n-j][i-j]*a[j];
        if(s<0)return false;
    }
    return true;
}
int main(int argc,char**argv){
    assert(argc==2);
    ifstream E(argv[1]);assert(E);
    string r;int rows=0,bad[2]{},payments=0;I calls=0;
    while(getline(E,r)){
        istringstream w(r);Case c{};c.read(w);
        int l,d;w>>l>>d;Calc a(c);
        assert(l==a.bottom&&l+d==a.top);
        for(int i=0;i<4;i++){
            auto V=a.get(i);
            for(I v:V){I s;w>>s;assert(w&&s==v);}
            if(i<2)bad[i]+=!passes(V);
        }
        string more;assert(!(w>>more));rows++;calls+=1<<__builtin_popcountll(c.m);
        int M=(1<<c.i)|(1<<c.j)|(1<<c.u)|(1<<c.v);
        assert(__builtin_popcount(M)==4);
        int adj[9]{},id=0;
        for(int i=1;i<c.n;i++)for(int j=0;j<i;j++,id++)if(c.m>>id&1){adj[i]|=1<<j;adj[j]|=1<<i;}
        for(int z=0;z<=1;z++){
          if(passes(a.get(z)))continue;
          for(int x=0;x<c.n;x++)if(M>>x&1)for(int y=0;y<c.n;y++)if(!(M>>y&1)&&(adj[x]>>y&1)&&!(adj[x]&adj[y])&&__builtin_popcount(adj[y])>=2){
            int u=max(x,y),v=min(x,y),e=u*(u-1)/2+v;
            Calc b(c,e,-1),g(c,-1,e);
            assert(b.bottom+g.bottom==2*l);
            cout<<rows-1<<" "<<z<<" "<<x<<" "<<y<<" "<<b.bottom<<" "<<g.bottom;
            for(auto T:{b.get(z),g.get(z)}){
               cout<<' '<<T.size();for(I t:T)cout<<' '<<t;
            }
            cout<<'\n';payments++;
          }
        }
    }
    cerr<<"exceptional="<<rows<<" upper="<<bad[1]<<" lower="<<bad[0]<<" direct="<<calls<<" candidates="<<payments<<" donor tests="<<steps-calls<<endl;
}
