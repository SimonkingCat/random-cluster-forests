"""Independent check by restriction to the four measured vertices, then pullback.
All row weights are per ORIENTATION. The C++ code inserts the two K4's first.
"""
import gzip
from pathlib import Path
from itertools import combinations as choose, combinations_with_replacement as pairs, product, permutations
from collections import defaultdict
from math import comb
from fractions import Fraction as F
import numpy as np
assert __debug__
root=Path(__file__).resolve().parent
E=tuple(choose(range(4),2))
def close(p):
    # subsets of the six unordered pairs
    for i in range(4):
        c={i}
        for e in E:
            if i in e and e in p:c.update(e)
        p=p.union(choose(sorted(c),2))
    return p
def part(p):
    return tuple(min([i]+[u for u,v in p if v==i]) for i in range(4))
S=[frozenset(e for e,v in zip(E,x) if v) for x in product((0,1),repeat=6)]
P=sorted(set(map(close,S)),key=part)
assert len(P)==15
rank=[4-len(set(part(p))) for p in P]
cells=[2*((0,1) in p)+((2,3) in p) for p in P]
I=list(pairs(range(15),2))
idx={t:i for i,x in enumerate(I) for t in (x,x[::-1])}
rs=np.array([rank[i]+rank[j] for i,j in I],dtype=np.int64)
cuts=[]
for i,j in I:
    if P[i]<=P[j] or P[j]<=P[i]:continue
    z=[]
    for b,(k,l) in enumerate(I):
        c=((P[k]<=P[i])-(P[l]<=P[i]))*((P[k]<=P[j])-(P[l]<=P[j]))
        if c:z.append((b,c))
    assert (idx[i,j],-1) in z
    cuts.append(z)
assert len(cuts)==60
f=[(cells[i]//2-cells[j]//2)*(cells[i]%2-cells[j]%2) for i,j in I]
A,B,C=([i for i,v in enumerate(f) if v==k]for k in (1,0,-1))
ray=[(i,)for i in A+B]+list(product(A,C))
assert (len(A),len(B),len(C),len(ray))==(14,97,9,237)
# For one coloring, keep only the active pins in each panel then join.
tab={}
def entry(g):
    if g in tab:return tab[g]
    def restricted(mask):
        enabled={e for e in E if mask[e[0]] and mask[e[1]]}
        return [P.index(p & enabled) for p in P]
    d=defaultdict(list)
    for i,u in enumerate(restricted(g[:4])):
        for j,v in enumerate(restricted(g[4:])):
            k=P.index(close(P[u]|P[v]))
            deg=sum(g)-rank[u]-rank[v]+rank[k]
            d[cells[k]].append((i,j,deg))
    tab[g]={h:np.array(d[h],dtype=np.int64).reshape(-1,3).T for h in range(4)}
    return tab[g]
ix=np.array([[idx[x,y] for y in range(15)] for x in range(15)])
def raw(s):
    # Sum X_R (Y_R-Y_B), including canceling (11,10) and (10,11) pairs.
    w=np.zeros((17,120,120),dtype=np.int64)
    for g in product(*(((0,), (0,1), (1,))[int(c)] for c in s)):
        h=tuple(int(x)-b for x,b in zip(s,g))
        U,V=entry(g),entry(h)
        for a,b,c in ((3,0,1),(3,2,1),(2,1,-1),(2,3,-1)):
            i,j,k=U[a]
            l,m,n=V[b]
            np.add.at(w,(k[:,None]+n,ix[i[:,None],l],ix[j[:,None],m]),c)
    return w
def reps():
    group=[p+t for p in permutations(range(4)) if p[0]//2==p[1]//2
           for t in [tuple(4+i for i in p)]]
    group+= [g[4:]+g[:4] for g in group]
    unique=set()
    for z in product([(i,j)for i in '012'for j in '012'if i+j!='00'],repeat=4):
        s=sum(zip(*z),())
        unique.add(min(''.join(s[i]for i in g) for g in group))
    return sorted(unique)
def low():
    U=reps()
    G=[s for s in U if all(int(a)+int(b)<=2 for a,b in zip(s,s[4:]))]
    assert len(U)==351 and len(G)==66 and '11111111' in G
    def least(M):
        L=np.pad(M,((0,1),(0,1)))
        x=[r[0] for r in ray]
        y=[120 if len(r)==1 else r[1] for r in ray]
        Q=L[x,:]+L[y,:]
        return np.min(Q[:,x]+Q[:,y])
    n=z=0
    good=[]
    for s in U:
        w=raw(s)
        if all(least(a)>=0 for a in w if np.any(a)):good.append(s)
        if s not in G:continue
        assert s in good
        z+=sum(np.any(a) for a in w)
        for k in range(17):
            M=sum(comb(j,k)*w[j] for j in range(k,17))
            if not np.any(M):continue
            # exploit sparse rays by adding the zero-padded second indices
            assert least(M)>=0
            n+=1
    assert n==269 and z==54 and len(good)==147
    print('raw nonzero matrices (low)',z,'ray pairs',z*len(ray)**2,'raw pass orbits (all)',len(good))
    print('raw representatives',*good)
    print('orbits',len(U),'low',len(G),'nonzero matrices',n,'ray pairs',n*len(ray)**2)
def transfer():
    L=[[sum(2**len(e)*3**(6-len(e)) for e in S if close(p|e)==u) for u in P] for p in P]
    assert all(sum(r)==5**6 for r in L)
    T=[[(L[a][i]*L[b][j]+(a!=b)*L[b][i]*L[a][j]) for i,j in I]for a,b in I]
    cols=[[(i,v)for i,v in enumerate(row)if v] for row in zip(*T)]
    return cols
def joint():
    Z=transfer()
    def pull(X):
        A=[[0]*120 for _ in I]
        for j,row in enumerate(X):
            col=Z[j]
            for k,b in enumerate(row):
                if b:
                    r=A[k]
                    for i,c in col:r[i]+=b*c
        return A
    groups=defaultdict(list)
    with gzip.open(root/'cert/joint.txt.gz','rt') as fh:
        for line in fh:
            s,d,m,k,*t=line.split()
            assert 2*int(k)==len(t) and 1<=int(m)<=8
            groups[s].append((int(d),int(m),list(zip(map(int,t[::2]),map(int,t[1::2])))))
    count=terms=0
    for s,chunk in groups.items():
        W=raw(s)
        a,b,c=np.nonzero(W)
        r=a+rs[b]+rs[c]
        assert r.max()<=22
        for d,m,debits in chunk:
            V=np.zeros((120,120),dtype=np.int64)
            np.add.at(V,(b,c),W[a,b,c]*np.array([m*comb(i,d) for i in range(23)])[r])
            # from here on all products and sums are unbounded Python integers
            A=pull(pull(V.tolist()))
            for i,z in debits:
                assert z>0
                if i<7200:
                    j,k=divmod(i,60)
                    for l,v in cuts[k]:A[j][l]-=z*v
                else:
                    k,j=divmod(i-7200,120)
                    for l,v in cuts[k]:A[l][j]-=z*v
            assert min(map(min,A))>=0,(s,d)
            terms+=len(debits)
            count+=1
    assert (len(groups),count,terms)==(36,405,201598)
    print('K4 pullback orbits',len(groups),'matrices',count,'rational terms',terms)
if __name__=="__main__":
    low()
    joint()
