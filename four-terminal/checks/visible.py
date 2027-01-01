"""Independent finite checks of the marked expansion and the observed subgraph law.
All subgraphs of K4, nonuniform activities. Fractions only.
"""
from itertools import combinations
from fractions import Fraction as Q
from collections import defaultdict
assert __debug__
I=15
E=list(combinations((1,2,4,8),2))
z=[Q(i+1,i+2) for i in range(6)]
def subsets(a):
    t=a
    while t:
        yield t
        t=(t-1)&a
    yield 0
def comps(s):
    c=[1,2,4,8]
    for i,(a,b) in enumerate(E):
        if (1<<i)&s:
            d=0
            for t in c:
                if t&(a|b):d|=t
            c=[t for t in c if not (t&d)]+[d]
    return tuple(sorted(c))
C=[comps(i)for i in range(64)]
def view(s,t,w):
    # First remove W. Return the complete open edge mask reachable from T.
    h=s
    for i,(a,b) in enumerate(E):
        if (a|b)&w:h&=~(1<<i)
    u=sum(c for c in C[h]if c&t)
    return sum(1<<i for i,(a,b)in enumerate(E)if (h>>i)&1 and a&u)
seen=[[[view(s,t,w)for w in range(16)]for t in range(16)]for s in range(64)]
def verify(g,q):
    k=1-q
    p={}
    for s in subsets(g):
        a=Q(1)
        for i,y in enumerate(z):
            if (g>>i)&1:a*=(y if (s>>i)&1 else 1)/(1+y)
        p[s]=a
    assert sum(p.values())==1
    L=[Q(0)]*16
    tilt={s:[v*q**sum(not (c&m)for c in C[s])for m in range(16)]for s,v in p.items()}
    for s,v in p.items():
        for u in subsets(I):
            if all((c&u)in (0,c)for c in C[s]):
                L[u]+=v*(-k)**sum(bool(c&u)for c in C[s])
    count=0
    for a in range(1,I):
        part={s:tuple(sorted(c&a for c in C[s]if c&a))for s in p}
        pp=defaultdict(lambda:[Q(0)]*16)
        for s,v in p.items():
            for u in subsets(I):
                if u&a!=a or any((c&u)not in (0,c)for c in C[s]):continue
                pp[part[s]][u]+=v*q**len(part[s])*(-k)**sum(bool(c&u)and not (c&a)for c in C[s])
        for rho,nums in pp.items():
            coeff=[Q(0)]*16
            for u in range(1,16):
                coeff[u]=nums[u]-sum(coeff[t]*L[u^t]for t in subsets(u)if t!=u)
                assert coeff[u]>=0 and (not coeff[u] or u&a==a)
            for t in subsets(I^a):
                if not t:continue
                rhs=defaultdict(Q)
                for w,c in enumerate(coeff):
                    if not c or t&w:continue
                    for s in p:rhs[seen[s][t][w]]+=c*tilt[s][t|w]
                for b in subsets(a):
                    lhs=defaultdict(Q)
                    h=sum(bool(r&b)for r in rho)
                    for s in p:
                        if part[s]==rho and all(not (c&t and c&a)for c in C[s]):
                            lhs[seen[s][t][0]]+=tilt[s][t|b]*q**h
                    assert lhs==rhs,(g,q,a,rho,t,b)
                    count+=1
    return count
if __name__=='__main__':
    for q in [Q(1,2),Q(2,3)]:
        print('q',q,'graphs',64,'observed edge-mask distributions',sum(verify(g,q)for g in range(64)))
