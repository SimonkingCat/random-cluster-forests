"""Exact interval and multiplicity checks on the output of sieve and generate."""
from collections import Counter
from functools import lru_cache
from hashlib import sha256
from math import comb
from pathlib import Path
import sys

if not __debug__:
    raise RuntimeError("Run without -O")
def read(path):
    for line in open(path):
        n,g,i,j,u,v,l,d,*r=map(int,line.split());s=d+1
        assert len(r)==4*s+1
        a=r[:s];b=r[s:s*2+1];f=r[2*s+1:3*s+1];t=r[3*s+1:]
        o=[x-y for x,y in zip(t+[0],[0]+t)]
        yield (n,g,i,j,u,v),l,a,b,f,o

@lru_cache(None)
def poly(D,L,H,d):
    return [[d**(D-i)*sum(comb(i,r)*L**(i-r)*H**r*comb(D-i,k-r)
                  for r in range(max(0,k+i-D),min(i,k)+1))
              for i in range(D+1)] for k in range(D+1)]

def cert(a,L=0,H=1,d=1):
    return [sum(u*v for u,v in zip(row,a)) for row in poly(len(a)-1,L,H,d)]

def nonneg(a,L=0,H=1,d=1):
    return min(cert(a,L,H,d))>=0

def edges(n,g):
    return [(i,j)for i in range(n)for j in range(i)if g>>(i*(i-1)//2+j)&1]

def qualify(n,E,m):
    M=set(m)
    adj=[set()for _ in range(n)]
    for i,j in E:adj[i].add(j);adj[j].add(i)
    for u,v in E:
        if u not in M:u,v=v,u
        if u in M and v not in M and not (adj[u]&adj[v]) and len(adj[v])>=2:
            yield u,v

def product(A,B):
    x=[0]*(len(A)+len(B)-1)
    for i,a in enumerate(A):
        for j,b in enumerate(B):
            x[i+j]+=a*b
    return x
def subtract(A,B):
    n=max(len(A),len(B))
    return [(A[i]if i<len(A)else 0)-(B[i]if i<len(B)else 0) for i in range(n)]
@lru_cache(None)
def interval(A,B,C,t,d,u):
    D=subtract([t*t*x for x in product(B,C)],[d*u*x for x in product(A,A)])
    def check(l,h,v,p):
        if nonneg(A,l,h,v) or nonneg(D,l,h,v):return p
        assert p<10,(A,B,C,t,d,u,D,l,h,v)
        return max(check(2*l,l+h,2*v,p+1),check(l+h,2*h,2*v,p+1))
    return check(0,1,1,0)

def profile(E,M,V):
    deg={v:0 for v in V}
    for x,y in E:deg[x]+=1;deg[y]+=1
    return (len(E),sum(x in M and y in M for x,y in E),
            tuple(sorted(deg[x]for x in M)),tuple(sorted(deg[y]for y in V-M)))
def audit(data):
    potential=set();cd=set();cu=set();result=[]
    for P,l,z,A,H,d,u in data:
        n,g,*m=P;V=set(range(n));M=set(m);E=edges(n,g)
        potential.add((z,profile(E,M,V)))
    for P,l,z,A,H,d,u in data:
        n,g,*m=P;V=set(range(n));M=set(m);E=edges(n,g);W=[]
        assert len(M)==4
        for x,y,r,s,B,C in H:
            D=[e for e in E if set(e)!={x,y}]
            U=[(x if i==y else i,x if j==y else j)for i,j in D]
            assert len(D)==len(E)-1==len(set(frozenset(k)for k in U))
            cd.add((z,profile(D,M,V)));cu.add((z,profile(U,M,V-{y})))
            deg=0
            for v,w in qualify_all(D,M,V):
                if (z,profile(D+[(v,w)],M,V)) in potential:deg+=1
            assert 1<=deg<=d
            W.append((x,y,B,C,deg))
        result.append((P,l,z,A,W,u))
    assert cd.isdisjoint(cu)
    return potential,cd,cu,result
def qualify_all(D,M,V):
    adj={v:set()for v in V}
    for x,y in D:adj[x].add(y);adj[y].add(x)
    for v in M:
        for w in V-M-adj[v]:
            if adj[w]and not (adj[v]&adj[w]):yield v,w
def inspect(ex,claims):
    rows=list(read(ex));assert len(rows)==4629
    assert len({r[0] for r in rows})==len(rows)
    # For the unstrengthened covariance test, put back 2(JJ'-ss').
    # The remaining omitted term JU'+J'U has nonnegative coefficients.
    recovered=0
    for _,_,low,_,opposite,_ in rows:
        if not nonneg(low):
            assert len(low)==len(opposite)
            assert nonneg([x+y for x,y in zip(low,opposite)])
            recovered+=1
    assert recovered==12
    print('ordinary covariance: lower exceptions recovered',recovered)
    cand=iter(open(claims));allrows=[];tests=Counter()
    for i,(P,l,*R)in enumerate(rows):
        n,g,*m=P
        E=edges(n,g)
        assert len(set(m))==4 and len(E)<18
        for z in range(2):
            if nonneg(R[z]):continue
            H=[];edges0=set(qualify(n,E,m))
            for _ in range(len(edges0)):
                j,h,x,y,r,s,t,*f=map(int,next(cand).split())
                assert (i,z)==(j,h)and r+s==2*l
                edges0.remove((x,y))
                B,C=tuple(f[:t]),tuple(f[t+1:])
                assert len(C)==f[t]
                tests['candidates']+=1
                if nonneg(B)and nonneg(C)and any(B)and any(C):
                    H.append((x,y,r,s,B,C))
            assert H and not edges0
            tests['eligible']+=len(H)
            allrows.append((P,l,z,tuple(R[z]),H,4*(n-4),2**(10-n)-1))
    assert next(cand,None)==None
    assert len(allrows)==len(rows)
    print('support tests',len(rows),'cases',dict(tests))
    return allrows

def certify(ex,claims):
    pot,left,right,data=audit(inspect(ex,claims))
    assert left.isdisjoint(right)
    print('degree profiles (input, deletion, contraction)',len(pot),len(left),len(right),'common donors',len(left&right))
    stats=Counter();amount=Counter();mult=Counter();depth=Counter()
    for P,l,z,A,W,u in data:
        n=P[0];t=len(W)
        assert t>0
        stats[n,z]+=1;amount[z,t]+=1
        for x,y,B,C,d in W:
            depth[interval(A,B,C,2*t,d,u)]+=1;mult[n,d]+=1
    print('exception counts by size and side',sorted(stats.items()))
    print('eligible edge count histogram',sorted(amount.items()))
    print('deletion multiplicity bounds',sorted(mult.items()))
    print('interval tests by bisection depth',sorted(depth.items()),'distinct checks',interval.cache_info().currsize)
    assert sum(depth.values())==33131 and max(depth)<=4 and sum(stats[n,0] for n in range(6,10))==12
    for path in [ex,claims]:print('sha256',sha256(Path(path).read_bytes()).hexdigest())
    print('OK')

if __name__ == '__main__':
    if len(sys.argv)!=3:
        sys.exit('usage: verify.py exceptions.txt pairs.txt')
    certify(*sys.argv[1:])
