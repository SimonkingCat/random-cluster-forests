#pragma once
#include <array>
#include <algorithm>
#include <cstdint>
#include <stdexcept>
using M=uint64_t;
static int bitno(int a,int b){if(a<b)std::swap(a,b);return a*(a-1)/2+b;}
static int take(int &u){int k=__builtin_ctz(u); u&=u-1;return k;}
struct G{
  int n=0,m=0;
  int A[16]{};
  void add(int i,int j){A[i]|=1<<j;A[j]|=1<<i;m++;}
  int degree(int i)const{return __builtin_popcount(A[i]);}
  int reach(int vs)const{
    if(!vs)return 0;
    int seen=vs&-vs,todo=seen;
    while(todo){
      int v=take(todo), b=A[v]&vs&~seen;
      seen|=b;todo|=b;
    }
    return seen;
  }
  bool connected(int vs)const{return vs==reach(vs);}
  void write(std::ostream&f,int marks)const{
    // four marked rows first. Only rows for neighbours of lower index.
    int order[16]{},i=0;
    for(int b:{marks,((1<<n)-1)^marks})while(b)order[i++]=take(b);
    f<<n;
    for(i=1;i<n;i++){
      int s=0;for(int j=0;j<i;j++)if(A[order[i]]>>order[j]&1)s|=1<<j;
      f<<' '<<s;
    }
    f<<'\n';
  }
};
struct UF{
  int id[128]{};
  UF(){for(int i=0;i<128;i++)id[i]=i;}
  int get(int a){while(id[a]!=a){id[a]=id[id[a]];a=id[a];}return a;}
  void join(int a,int b){int x=get(a),y=get(b);if(x!=y)id[y]=x;}
  bool possible(int marks){
    int a=take(marks),b=take(marks),c=take(marks),d=take(marks);
    int r[4]={get(100+a),get(100+b),get(100+c),get(100+d)};
    for(int i=0;i<4;++i){int z=0;for(int e:r)z+=e==r[i];if(z>2)return false;}
    return true;
  }
  void prepare(const G&g,int stars){
    for(int i=0;i<g.n;i++){
      int h=100+i;
      for(int s=g.A[i];s;){
        int j=take(s),e=bitno(i,j);
        if(stars>>i&1)join(h,e);
        if(j>=i)continue;
        for(int v=g.A[j]&g.A[i]&((1<<j)-1);v;){
          int k=take(v);
          join(e,bitno(i,k));join(e,bitno(j,k));
        }
      }
    }
  }
};
