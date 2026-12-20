#include <iostream>
#include <fstream>
#include "possible.hpp"
using namespace std;
int main(int argc,char**argv){
  if(argc!=2)return 2;
  int low=atoi(argv[1]);
  ifstream in("cases.txt");ofstream out("ten.dat");
  M code;int sets,marks;M total=0,emit=0,all=0,hist[46]{};
  while(in>>code>>sets){
    int m=__builtin_popcountll(code);
    ++all;total+=sets;
    G g{};g.n=10;
    if(m>=low)for(int i=1;i<10;i++)for(int j=0;j<i;j++)if(code>>bitno(i,j)&1)g.add(i,j);
    for(int r=0;r<sets;r++){
      if(!(in>>marks))return 4;
      if(m<low)continue;
      UF u;u.prepare(g,marks);
      if(!u.possible(marks))continue;
      g.write(out,marks);++emit;++hist[m];
    }
  }
  out.close();
  for(int i=low;i<=45;i++)if(hist[i])cout<<"m="<<i<<" checked_sets="<<hist[i]<<'\n';
  cout<<"graphs="<<all<<" marked="<<total<<" selected="<<emit<<endl;
  return !out||all!=6703298||total!=16458551||!emit;
}
