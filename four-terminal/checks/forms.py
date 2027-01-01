"""Symbolic checks of exterior, marginal and gate identities."""
from itertools import combinations
import sympy as sy
from partitions import P,I,E,rank,close,raw,idx
q=sy.Symbol("q")
def v(a,b):
    return sy.Matrix([a[i]*b[j]+int(i!=j)*a[j]*b[i] for i,j in I])
def bit(h):return sy.Matrix([int(h(p))for p in P])
ones=sy.ones(15,1)
def triple(z,t,sets):
    edges=set(combinations(sorted(t),2))
    A=sy.Matrix([j*int(not p&edges) for j,p in zip(z,sets)])
    H=sy.Matrix([j*int(edges<=p) for j,p in zip(z,sets)])
    B={e:sy.Matrix([j*int((p&edges)=={e}) for j,p in zip(z,sets)])for e in sorted(edges)}
    D=v(A,H)-sum((v(b,c)for b,c in combinations(B.values(),2)),sy.zeros(120,1))
    for e,b in B.items():
        rest=z-b-A-H
        yield e,v(A,H)-v(b,rest),v(b,A+b)+q*v(b,H+rest)-(1-q)*D

def exterior(e,t,k):
    G=bit(lambda p:e in p)
    def cond(p):
        return not any(set(r)&set(t) and set(r)&set(e) for r in p) and (len(t)==1 or ((t in p)==k))
    H=bit(cond)
    return v(G,H)-v(bit(lambda p:e in p and cond(p)),ones)
def F(a,b):
    x=bit(lambda p:a in p)
    y=bit(lambda p:b in p)
    return v(x.multiply_elementwise(y),ones)-v(x,y)
def grade(i):
    X=raw('11111112')[:,idx[i,i]]
    assert not X[10:].any()
    return sum((sy.Matrix(t)*q**(9-k) for k,t in enumerate(X[:10])),sy.zeros(120,1))
