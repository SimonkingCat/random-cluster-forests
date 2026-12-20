// For pairs of real connectivity tests: signed crossings and the determinant corridor.
#include "tables.hpp"
#include <sstream>
#include <cassert>
struct Acc{
 I aligned[Q]{},lower[Q]{},mixed[Q]{},order[Q]{},j[Q]{};
};
struct Info{
 U graphs=0,labels=0,ways=0,states=0;
 I raw[8]{},failed[8]{},zero[8]{},endpoint[8]{},fr[8]{},firstq[8]{};
 string witness[8];
 void plus(const Info&x){
   graphs+=x.graphs;labels+=x.labels;ways+=x.ways;states+=x.states;
   for(int i=0;i<8;i++){
     raw[i]+=x.raw[i];failed[i]+=x.failed[i];zero[i]+=x.zero[i];
     endpoint[i]+=x.endpoint[i];fr[i]+=x.fr[i];firstq[i]+=x.firstq[i];
     if(witness[i].empty())witness[i]=x.witness[i];
   }
 }
};
struct Box{
 const Tables&t;Dict f,g;
 vector<Acc> coef;
 vector<array<U,P>> orient;
 U full;
 Box(const Tables&T):t(T),coef(D),orient(t.part.size()),full((1ULL<<t.m)-1){
  for(unsigned z=0;z<t.part.size();z++)for(int i=0;i<t.m;i++){
    const auto&a=t.part[z];int x=t.x[i];
    for(U J=a.bridge[i];J;){
       int j=pop(J),y=t.x[j];
       if(x==y || ((a.same>>bit(x,y))&1))orient[z][i]|=1ULL<<j;
    }
  }
 }
 void contribute(int ca,int cb,Acc&h,I w){
   const auto&a=t.part[ca];const auto&b=t.part[cb];
   U ra=a.same&~b.same,rb=b.same&~a.same,oo=full&~(a.same|b.same);
   for(U p=ra;p;){
     int x=pop(p); I*delta=h.lower+x*P;
     for(U v=p&~b.bridge[x];v;)delta[pop(v)]+=w;
     for(U v=(rb | (oo&b.bridge[x]));v;){
        int y=pop(v);
        if(x<y)delta[y]-=w;
        else if(!(rb>>y&1))h.lower[y*P+x]-=w;
     }
   }
   for(U p=full&~a.same;p;){
    int x=pop(p); I*jj=h.j+x*P;
    for(U v=p&a.bridge[x];v;)jj[pop(v)]+=w;
   }
   for(U p=oo;p;){
     int x=pop(p);
     U ax=a.bridge[x]&p,bx=b.bridge[x]&p;
     for(U v=ax&~bx;v;)h.order[x*P+pop(v)]+=w;
     for(U v=ax&bx;v;){
       int y=pop(v);
       if((orient[ca][x]^orient[cb][x])>>y&1)h.mixed[x*P+y]+=w;
       else h.aligned[x*P+y]+=w;
     }
   }
 }
 Info run(U graph,ostream&exc){
   Info out;out.graphs++;
   auto edge=t.order(graph);f.clear(1);f.insert(t.bot,t.bot,1);
   for(int e:edge){
     g.clear(f.entries.size()*2);
     for(auto&s:f.entries){
      int a=s.code>>16,b=s.code&65535;
      g.insert(t.part[a].join[e],b,s.w);g.insert(a,t.part[b].join[e],s.w);
     }
     swap(f,g);
   }
   out.states=f.entries.size();
   int lo=D,hi=-1;
   for(auto&s:f.entries){
     int a=s.code>>16,b=s.code&65535,k=t.part[a].blocks+t.part[b].blocks-2;
     out.ways+=s.w;lo=min(lo,k);hi=max(hi,k);
     contribute(a,b,coef[k],s.w);contribute(b,a,coef[k],s.w);
   }
   assert(out.ways==(1ULL<<edge.size())&&hi<D-1&&lo<=hi);
   int deg=hi-lo;
   for(int x=0;x<t.m;x++)for(int y=x+1;y<t.m;y++){
      int l=x*P+y;I form[8][D+2]{}; bool special=false;
      bool forest=(2*t.n-2-int(edge.size())==lo);
      out.labels++;
      for(int i=0;i<=deg;i++){
         auto&h=coef[lo+i];
         I jl=h.j[l],mixed=h.mixed[l],oj=h.order[l],L=h.lower[l]-2*mixed,B=2*oj-L;
         I equal=h.aligned[l];
         form[0][i]=L;
         form[1][i]+=B;form[1][i+1]+=2*jl-2*equal-B;
         form[2][i]=2*mixed;
         form[3][i]=2*equal;
      }
      for(int m=0;m<2;m++){
        int d=deg+m;I*F=form[m];
        bool zero=true,neg=false;
        for(int i=0;i<=d;i++){zero&=!F[i];neg|=F[i]<0;}
        out.zero[m]+=zero;out.raw[m]+=neg;out.endpoint[m]+=F[0]<0;
        out.fr[m]+=forest && F[0]<0;
        out.firstq[m]+=accumulate(F,F+d+1,I(0))<0;
        if(!neg)continue;
        for(int i=0;i<=d;i++){
           I z=0;
           for(int b=0;b<=i;b++)z+=F[b]*t.bin[d-b][i-b];
           if(z<0){
              out.failed[m]++;special=true;
              if(out.witness[m].empty()){
                ostringstream s;s<<"mask="<<graph<<" marks="<<t.x[x]<<t.y[x]<<" "<<t.x[y]<<t.y[y]<<" lo="<<lo<<" power="<<i<<" val="<<z<<" raw=";
                for(int h=0;h<=d;h++)s<<F[h]<<",";
                out.witness[m]=s.str();
              }
              break;
           }
        }
      }
      if(special){
        exc<<t.n<<" "<<graph<<" "<<t.x[x]<<" "<<t.y[x]<<" "<<t.x[y]<<" "<<t.y[y]<<" "<<lo<<" "<<deg;
        for(int a=0;a<4;a++)for(int i=0;i<=deg+(a==1);i++)exc<<" "<<form[a][i];
        exc<<"\n";
      }
   }
   fill(coef.begin()+lo,coef.begin()+hi+1,Acc{});
   return out;
 }
};
int main(int argc,char**argv){
 assert(argc==5);
 int count=stoi(argv[4]);assert(count>=1&&count<=8);
 for(int n=stoi(argv[2]);n<=stoi(argv[3]);n++){
    assert(n>=3&&n<=9);
    ifstream inp(string(argv[1])+"/graphs-"+to_string(n)+".txt");
    vector<U> graphs; U mask;while(inp>>mask)graphs.push_back(mask);
    assert(graphs.size());
    Tables t(n);vector<Info> parts(count);vector<ostringstream> ex(count);vector<thread> workers;
    for(int k=0;k<count;k++)workers.emplace_back([&,k](){
      Box box(t);
      for(int i=k;i<int(graphs.size());i+=count)parts[k].plus(box.run(graphs[i],ex[k]));
    });
    Info all;
    for(int k=0;k<count;k++){workers[k].join();all.plus(parts[k]);}
    cout<<"n="<<n<<" graphs="<<all.graphs<<" tests="<<all.labels<<" ordered="<<all.ways<<" states="<<all.states<<endl;
    for(int k=0;k<count;k++)cerr<<ex[k].str();
    for(int m=0;m<2;m++){
      cout<<"  "<<m<<" zero="<<all.zero[m]<<" neg="<<all.raw[m]<<" failed="<<all.failed[m]<<" q0="<<all.endpoint[m]<<" forest="<<all.fr[m]<<" q1="<<all.firstq[m]<<" "<<all.witness[m]<<endl;
    }
 }
}
