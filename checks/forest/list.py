"""Simple skeletons and admissible parallel multiplicities after common-edge contraction."""
from pathlib import Path
from itertools import combinations_with_replacement,combinations, permutations,product,groupby
from collections import Counter
from scan import edge
import sys
def connected(n,E,skip=None):
    u=[0]*n;u[0]=1
    for t in range(n):
        for i,(a,b)in enumerate(E):
            if i!=skip:
                u[a]=u[b]=u[a]or u[b]
    return all(u)
def links(n,E):
    return connected(n,E) and all(connected(n,E,i) for i in range(len(E)))
def feasible(n,E,N=8):
    dup=tuple((i,j,v)for (i,j),v in Counter(E).items()if v>1)
    if not dup:return [tuple([1]*n)]
    if n==N:return []
    r=[]
    for spec in combinations_with_replacement(range(n),N-n):
        b=[1]*n
        for p in spec:b[p]+=1
        if all(b[x]*b[y]>=m for x,y,m in dup):r.append(tuple(b))
    return r
def make(G,n,N=8):
    seen=set()
    for g in map(int,open(G/('graphs-%d.txt'%n))):
        assert g not in seen;seen.add(g)
        E=edge(n,g);k=len(E)
        if k<n-1 or k>2*n-2 or not connected(n,E):continue
        mand=tuple(i for i in range(k)if not connected(n,E,i))
        if len(mand)+k>2*n-2:continue
        if not mand and k>=n+1:yield tuple(E)
        if N==n:continue
        mn=max(n+1-k-len(mand),int(not mand))
        mx=2*n-2-k-len(mand)
        if N-n==1:mx=min(mx,n-1-len(mand))
        for kk in range(mn,mx+1):
            for e in combinations_with_replacement(range(k),kk):
                EE=tuple(sorted(E+[E[j]for j in mand+e]))
                if feasible(n,EE,N):yield EE
    assert len(seen)==[0,1,2,4,11,34,156,1044,12346,274668][n]
def record(n,EE):
    return str(n)+' '+''.join(str(i)+str(j)for i,j in EE)
def parse(tag):
    return [(int(i),int(j))for i,j in zip(tag[::2],tag[1::2])]
def rows(G,N):
    for n in range(2,N+1):
        cnt=Counter();num=0
        for EE in make(G,n,N):
            print(record(n,EE))
            cnt[len(EE)]+=1
            num+=2**(len(EE)-1)
        print(n,dict(sorted(cnt.items())),sum(cnt.values()),num,file=sys.stderr,flush=True)
if __name__=='__main__':rows(Path(sys.argv[1]),int(sys.argv[2]))
