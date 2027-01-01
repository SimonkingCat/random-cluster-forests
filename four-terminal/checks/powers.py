"""Consecutive powers and exact Abel summation with rational arithmetic."""
from constraints import (W, Fr,P,E,I,rank,q,parallel,square,relax,blocks,read,direct,entry,product)
from itertools import accumulate
from collections import Counter
B=[166377,56347,56347,1,148051,96965,1,75001,1,26950,124,75001,124,99237,199472]
class Ex:
    def __init__(self,d):
        self.d={a:x for a,x in d.items() if x}
    @staticmethod
    def asEx(b):
        return b if isinstance(b,Ex) else Ex({1:Fr(b)})
    def __neg__(self):
        return Ex({a:-v for a,v in self.d.items()})
    def __add__(self,b):
        d=self.d.copy()
        for k,w in self.asEx(b).d.items():d[k]=d.get(k,0)+w
        return Ex(d)
    __radd__=__add__
    def __sub__(self,b):return self+(-b)
    def __rsub__(self,b):return -self+b
    def __mul__(self,b):
        if not isinstance(b,Ex):return Ex({a:x*b for a,x in self.d.items()})
        d={}
        for a,x in self.d.items():
            for c,y in b.d.items():d[a*c]=d.get(a*c,0)+x*y
        return Ex(d)
    __rmul__=__mul__
    def __truediv__(self,b):
        [(a,v)]=self.asEx(b).d.items()
        return self*Ex({Fr(1,a):Fr(1,v)})
    def __rtruediv__(self,b):return self.asEx(b)/self
    def __call__(self,m):return sum(x*a**m for a,x in self.d.items())
def network(w):
    r=[Ex({sum(2**(3-k)*a for t,k,a in zip(P,rank,w) if t<=p):Fr(1)}) for p in P]
    v=[0]*15
    for i in sorted(range(15),key=rank.__getitem__):
        v[i]=r[i]-sum(x for p,x in zip(P,v) if p<P[i])
    return [x*2**k for x,k in zip(v,rank)]
def pieces():
    K,H=blocks()
    return [('cut',K[:60,:]),('exterior',K[63:87,:]),('triple',K[87:111,:]),('wired',K[111:,:]),('D',H[27:51,:]),('T',H[51:,:])]
from itertools import combinations
from constraints import part
V=[198,45,45,13,29,45,1,5,1,45,5,5,5,29,26]
def subs(U):
    for i in range(1,len(U)+1):
        for t in combinations(sorted(U),i):yield frozenset(t)
def tilted(w):
    # All nontrivial minimal generators compatible with the conditioning event.
    pins=set(range(4))
    for T in subs(pins):
        g=[frozenset(e for e in p if T.intersection(e))for p in P]
        for M in subs(pins):
            if not T<=M:continue
            z=[x*2**len({part(p)[i]for i in M}) for x,p in zip(w,P)]
            Z=sum(z)
            for A in subs(pins-T):
                allowed={}
                for i,p in enumerate(P):
                    if any(T.intersection(e) and A.intersection(e) for e in p):continue
                    allowed.setdefault(tuple(sorted(e for e in p if set(e)<=A)),[]).append(i)
                for tt in allowed.values():
                    # Generate every upper set on compatible observations, without repetitions.
                    H=sum(z[i]for i in tt)
                    cand=sorted({g[i]for i in tt if g[i]},key=sorted)
                    for b in subs(cand):
                        if any(i<j for i in b for j in b):continue
                        keep=[i for i,y in enumerate(g)if any(x<=y for x in b)]
                        X=sum(z[i]for i in keep)
                        J=sum(z[i]for i in tt if i in keep)
                        yield X*H-Z*J

def check(p,start=1):
    # For m>=start certify positivity by Abel. No extrapolation from finitely many values.
    z=sorted(p.d.items(),reverse=True)
    assert z and min(p.d)>0 and z[0][1]>0
    for m in range(start,33):
        assert p(m)>0,(m,p(m))
        if min(accumulate(x*a**m for a,x in z))>=0:return m
    # Exceptional three-term cases: certify with two positive first-order recurrences.
    assert len(z)==3
    (a,x),(b,y),(c,t)=z
    assert a>b>c>0 and x>0
    assert p(start)>0 and p(start+1)-b*p(start)>=0
    assert x*(a-b)*(a-c)>0
    return 0

def powers(w,plus=False):
    u=network(w)
    for m in (1,2,3):
        assert [x(m) for x in u]==[8**m*x for x in parallel(w,m)]
    tests=[]
    R=[u[i]*u[j]for i,j in I]
    for title,K in pieces():
        tests.append((title,[sum(Fr(c)*t for c,t in zip(row,R) if c) for row in K.tolist()]))
    full=square(u,True)
    for m in (1,2,3):
        assert [(i,h,r,p(m)) for i,h,r,p in full]==square(parallel(w,m))
    tests.append(('root',[p for i,h,r,p in full]))
    if plus:
        t=list(tilted(u))
        assert len(t)==1072
        for m in [1,2]:
            assert [p(m)for p in t]==list(tilted([x(m) for x in u]))
        tests.append(('tilted',t))
    for title,vec in tests:
        r=[check(p)for p in vec]
        print(title,len(vec),'terms',sum(len(p.d)for p in vec),'Abel base (0=recursion)',dict(sorted(Counter(r).items())))
    assert sum(len(vec)for title,vec in tests)==315+1072*plus
    return u

def marker(w):
    M={0,2,3}
    v=[a*2**len({part(p)[i]for i in M}) for a,p in zip(w,P)]
    Z,X=read(v)[:2]
    J=w[4]
    assert all((len({part(p)[i]for i in M})==3)==(j in (4,10,12,14))for j,p in enumerate(P))
    # Caution: 1 may also join 2 or 3 when all markers are separate.
    H=sum(w[i]for i in (4,10,12,14))
    print('Marked M=023, event 0~1, all three marked blocks separate',Z,X,H,J,'slack',X*H-Z*J)
    return X*H-Z*J

def finite(w,z):
    v=direct(w,w,z);u=[0]*4
    for g in product(range(2),repeat=8):
        for j,l in entry(g).items():
            u[j]+=z**sum(g)*sum(w[i]*w[k]*(1<<int(d))for i,k,d in l.T)
    assert v==u
    a,b,c,d=v
    f=Fr(a*d-b*c,sum(v)**2)
    print('eight finite gates',z,'cov',f,float(f))
    assert f<0
def tail(w,first):
    u=powers(w,plus=(w==V))
    Z,X,Y,J,F,G=read(u)
    assert (F(1)>0)==(w==B)
    for m in range(2 if w==B else 1,first):assert F(m)<0
    K,_=blocks()
    R=[u[i]*u[j]for i,j in I]
    assert all(check(sum(Fr(c)*v for c,v in zip(row,R) if c))>=0 for row in K[61:63,:].tolist())
    print("two other disjoint pairings positive at all m")
    print('F positive from m',first,'Abel base',check(F,first))
    print('F',[(m,float(Fr(F(m),Z(m)**2)))for m in range(1,9)])
if __name__=='__main__':
    print('B',B)
    relax(B)
    tail(B,7)
    finite(B,1000)
    for w in (W,B):assert marker(w)<0
    print('V',V)
    assert marker(V)>0
    assert read(V)==(497,330,330,211,-4033,3737)
    print('V Z X Y J F exterior',read(V))
    tail(V,2)
