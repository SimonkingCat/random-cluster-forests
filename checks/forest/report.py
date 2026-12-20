"""Exact coefficient selection for all contracted cores, including multiple edges."""
from scan import rank,unpack
from list import parse
from collections import Counter
from pathlib import Path
import hashlib,sys
def getrow(row):
 n,g,*tail=row.split()
 n=int(n);k,l,m,i,j,*w=map(int,tail)
 assert k==len(g)//2+1-n and l+m<=2**(n+k-2-2*(i>=0))
 return (n,g),k,l,m,i,j,unpack(w,k*(k-1)//2)
def read(p):
 for r in open(p):yield getrow(r)
def groups(p):
 tab={}
 for t,k,_,_,i,j,W in read(p):
    if i<0:
        if tab:yield old,K,tab
        old=t;K=k;tab={}
    assert old==t and K==k and (i,j) not in tab
    tab[i,j]=W
 if tab:yield old,K,tab
def check(p,lis,out):
 keys=[tuple(s.split())for s in open(lis)]
 seen={(int(i),j)for i,j in keys}
 assert len(seen)==len(keys)
 bad=Counter();num=Counter();stats=Counter()
 with open(out,'w')as f:
    for t,k,l,m,i,j,W in read(p):
        seen.remove(t)
        assert i==j==-1
        n,g=t;B=parse(g)
        r=rank(W)
        stats['pos']+=l;stats['neg']+=m;stats['zero']+=r==0
        if r<0:
            print(*t,file=f)
            bad[n,k]+=1
            num[n,len(B)-len(set(B))]+=1
 assert not seen
 print(sys.executable,'inputs',len(keys),'hash',hashlib.sha256(Path(p).read_bytes()).hexdigest())
 print(stats,'total exceptions',sum(num.values()),'by rank',bad,'by parallel excess',num)
if __name__=='__main__':check(*sys.argv[1:])
