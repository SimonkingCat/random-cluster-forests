"""Integer certificates for q in (0,1). No optimizer in verification."""
import sys
from pathlib import Path
from math import comb,lcm
from itertools import combinations as choose, permutations, product
from fractions import Fraction as Fr
from collections import Counter
import numpy as np
root=Path(__file__).resolve().parent
from partitions import P,E,I,close,part,raw,idx,ray,reps,f
import forms as old
import sympy as sy
assert __debug__
one=np.ones(15,dtype=np.int64)
def event(a,states=P):
    return np.array([int(tuple(sorted(a)) in p) for p in states],dtype=np.int64)
def outer(a,b):
    return np.array([a[i]*b[j]+int(i!=j)*a[j]*b[i] for i,j in I],dtype=np.int64)
def comparisons(q):
    # Evaluate at endpoints only. Each row is affine in q by construction.
    assert q in (0,1)
    v=[]
    for t in choose(range(4),3):
        pairs=set(choose(t,2))
        A=np.array([int(not p&pairs)for p in P])
        H=np.array([int(pairs<=p)for p in P])
        B=[event(e)-H for e in sorted(pairs)]
        assert np.all(A+H+sum(B)==1)
        delta=outer(A,H)-sum(outer(a,b)for a,b in choose(B,2))
        for b in B:
            c=sum(B)-b
            v.extend([outer(A,H)-outer(b,c),outer(b,A+b+q*(H+c))-(1-q)*delta])
    disjoint=[(a,b)for a,b in choose(E,2) if not set(a)&set(b)]
    for a,b in disjoint:
        x,y=event(a),event(b)
        v.append(outer(x*y,one)-outer(x,y))
    assert len(v)==27 and list(v[24])==f
    for e in E:
        h=one-(1-q)*event(e)
        wired=[close(p|{e}) for p in P]
        for b,c in permutations(sorted(set(range(4))-set(e))):
            X,Y=[event((e[0],j),wired)for j in (b,c)]
            for d in e:
                v.append(outer(h*X*Y,one)-outer(h*X,event((d,c))))
    for a,b in disjoint:
        x,y=event(a),event(b)
        for e in E:
            if e in (a,b):continue
            h=one-(1-q)*event(e)
            wired=[close(p|{e}) for p in P]
            X,Y=event(a,wired),event(b,wired)
            v.append(outer(h*X*Y,one)+outer(x*y,h)-outer(h*X,y)-outer(h*Y,x))
    assert len(v)==63
    return np.stack(v).astype(object)
D=[comparisons(i)for i in (0,1)]
def pair():
    for i,d in [(11,0),(12,1)]:
        e=(d,3)
        assert P[i]=={e}
        U=sy.Matrix([(old.q if e in p else 1)*int({(0,1),(2,3)}<=close(p|{e})) for p in P])
        V=sy.Matrix([(old.q if e in p else 1)*int((0,1)in close(p|{e})) for p in P])
        mix=old.v(U,old.ones)-old.v(V,old.bit(lambda p:(2,3)in p))
        rhs=3*old.F((0,1),(2,3))+old.F((1-d,3),(2,3))+mix
        assert all(sy.expand(x)==0 for x in old.grade(i)-4*rhs)
        print('11111112 pair',i,'identities',len(rhs),'q symbolic')
        if i==11:
            bias={(0,4):16,(0,12):16,(1,14):4,(2,5):16,(2,14):4,(7,11):4,(7,14):8,(9,13):7}
            K=sy.zeros(15,15)
            for (a,b),h in bias.items():
                r=sy.eye(15)[:,a]+sy.eye(15)[:,b]
                K+=h*r*r.T
            W=sy.Matrix([K[a,b]for a,b in I])
            val=lambda v:(W.T*v.subs(old.q,sy.Rational(1,2)))[0]
            print('old rank',K.rank(),'loss',val(old.grade(i)),'F',val(old.F((0,1),(2,3))),
                  'root',val(old.F((1,3),(2,3))),'D',val(mix))
            assert val(old.grade(i))==-64 and val(mix)<0
def certify(s):
    r=sum(map(int,s))
    w=raw(s)
    assert not w[r+1:].any()
    d=r-min(np.nonzero(w)[0])
    M=[w[r-i].astype(object)for i in range(d+1)]
    N=np.array([sum(comb(d-i,j-i)*M[i]for i in range(j+1))for j in range(d+1)],dtype=object)
    two=(s[:4]==s[4:])
    if two:
        assert np.array_equal(N,N.transpose(0,2,1))
        H=N.copy()
    else:H=np.stack([N[:,list(a)].sum(axis=1)for a in ray],axis=1)
    coeff=[]
    for line in (root/'cert'/f'{s}.txt').read_text().splitlines():
        i,j,k,c=line.split();i,j,k=map(int,(i,j,k));c=Fr(c)
        assert 0<=i<H.shape[1] and 0<=j<d and c>0
        assert k in set(range(25))|set(range(27,55))
        coeff.append((i,j,k,c))
    scale=lcm(*(c.denominator for _,_,_,c in coeff))
    H*=scale
    for i,j,k,c in coeff:
        for off in (0,1):
            debit=int(c*scale)*D[off][k]
            H[j+off,i,:]-=debit
            if two:H[j+off,:,i]-=debit
    assert H.min()>=0,(s,H.min(),np.argwhere(H<0)[:5])
    print(s,'deg',d,'shape',H.shape,'terms',len(coeff),'scale',scale,'min',H.min(),
          'positive',np.count_nonzero(H),'used',sorted(set(t[2] for t in coeff)))
def parent(s):
    z=[(a,b) if int(a)+int(b)>2 else ('1','1') for a,b in zip(s,s[4:])]
    a,b=[''.join(t)for t in zip(*z)]
    return min(''.join(u[i]for i in p)+''.join(v[i]for i in p)
               for p in permutations(range(4))if p[0]//2==p[1]//2 for u,v in ((a,b),(b,a)))
def count():
    # Independently recompute the earlier 147.
    x=[r[0]for r in ray];y=[120 if len(r)==1 else r[1] for r in ray]
    def okay(M):
        L=np.pad(M,((0,1),(0,1)))
        Q=L[x,:]+L[y,:]
        return np.min(Q[:,x]+Q[:,y])>=0
    U=set(reps())
    oldset={s for s in U if all(okay(a) for a in raw(s) if np.any(a))}
    assert len(oldset)==147
    spaces={'11111111','11111112','11111122','11121112'}
    newset={s for s in U if parent(s)in spaces}
    assert all(s in oldset for s in U if parent(s)=='11111111')
    print('parents',sorted(Counter(map(parent,U)).items()))
    print('templates',len(newset),'old',len(oldset),'added',len(newset-oldset),'union',len(oldset|newset),
          'not covered',len(U-newset-oldset))
    print('remaining by parent',sorted(Counter(map(parent,U-newset-oldset)).items()))
    print('added',*sorted(newset-oldset))
    print('remaining',*sorted(U-newset-oldset))
if __name__=='__main__':
    pair()
    for s in ('11111112','11111122','11121112'):certify(s)
    count()
