"""Exact comparison and gluing audit. The abstract table is not a graph."""
from templates import sy,old,choose,root,Fr,D,P,I,E,close,part,product
from partitions import rank,entry
from direct import direct
W=[17488,5763,5763,1,14744,9976,1,7403,1,2737,3,7403,3,9764,18951]
q=Fr(1,2)
def blocks():
    # Rebuild all single-table checks at 1/2, including exterior and wired margins.
    rows=[]
    half=sy.Rational(1,2)
    for i,j in choose(range(15),2):
        if P[i]<=P[j] or P[j]<=P[i]:continue
        a=old.bit(lambda p:p<=P[i])
        b=old.bit(lambda p:p<=P[j])
        v=old.v(a.multiply_elementwise(b),old.ones)-old.v(a,b)
        rows.append(sy.Matrix([x*half**(rank[u]+rank[t])for x,(u,t)in zip(v,I)]))
    for e,f in choose(E,2):
        if not set(e)&set(f):rows.append(old.F(e,f))
    for e in E:
        a,b=sorted(set(range(4))-set(e))
        for t in [(a,),(b,),(a,b)]:
            for k in range(len(t)):rows.append(old.exterior(e,t,k))
    for t in choose(range(4),3):
        for _,L,U in old.triple(old.ones,t,P):rows.extend([L,U])
    assert len(rows)==111
    for e in E:
        z=sy.Matrix([1 if e in p else 2 for p in P])
        sets=[close(p|{e})for p in P]
        for _,L,U in old.triple(z,set(range(4))-{e[1]},sets):rows.extend([L,U])
    K=sy.Matrix.hstack(*rows).T.subs(old.q,half)
    H=sy.Matrix((D[0]+D[1]).tolist())/2
    assert K.shape==(147,120) and K[87:111,:]==H[:24,:] and K[60:63,:]==H[24:27,:]
    return K,H
def relax(w):
    K,H=blocks()
    R=sy.Matrix([w[i]*w[j]for i,j in I])
    for title,A in [('cut',K[:60,:]),('F all',K[60:63,:]),('exterior',K[63:87,:]),
                    ('triple',K[87:111,:]),('wired',K[111:,:]),('D',H[27:51,:]),('T',H[51:,:])]:
        v=A*R
        print(title,'rows',len(v),'min',min(v),'strict',sum(bool(a>0)for a in v))
        assert min(v)>=0
    print('panel F',list(K[60:63,:]*R))
def sub(mask):
    a=mask
    while a:
        yield a
        a=(a-1)&mask
def square(w,formal=False):
    Z=[0]*16;N={}
    for i,p in enumerate(P):
        tag=part(p)
        masks=sorted(sum(1<<k for k,v in enumerate(tag)if v==v0)for v0 in set(tag))
        for b in range(16):
            rho=tuple(sorted(b&x for x in masks if b&x))
            out=N.setdefault((b,rho),[0]*16) if b else Z
            poly={0:q**rank[i]*w[i]}
            for x in masks:
                if b&x:poly={h|x:q*v for h,v in poly.items()}
                else:poly.update({h|x:(q-1)*v for h,v in poly.items()})
            for h,v in poly.items():out[h]+=v
    if not formal:assert sum(Z)==q**4*sum(w)
    rec=[]
    for (b,rho),v in sorted(N.items()):
        d=[0]*16
        for h in range(1,16):
            d[h]=(v[h]-sum(d[h^j]*Z[j]for j in sub(h)))/Z[0]
            if h&b==b:rec.append((b,rho,h,d[h]))
            elif not formal:assert d[h]==0
        # Direct check of the multi-affine polynomial identity.
        if formal:continue
        for h in range(16):assert sum(d[j]*Z[h^j]for j in sub(h))==v[h]
        if b.bit_count()==1:
            assert all(v[h]==(-q/(1-q)*Z[h] if h&b else 0) for h in range(16))
    assert len(rec)==135
    return rec
def parallel(w,m):
    # Independent partition-lattice inversion, no Mobius library.
    h=[q**r*x for r,x in zip(rank,w)]
    T=[sum(a for p,a in zip(P,h) if p<=t)for t in P]
    u=[0]*15
    for i in sorted(range(15),key=rank.__getitem__):
        u[i]=T[i]**m-sum(a for p,a in zip(P,u)if p<P[i])
    return [x*q**(-r) for x,r in zip(u,rank)]
def read(w):
    Z=sum(w)
    X=sum(a for a,p in zip(w,P)if (0,1) in p)
    Y=sum(a for a,p in zip(w,P)if (2,3) in p)
    J=sum(a for a,p in zip(w,P)if (0,1) in p and (2,3) in p)
    return Z,X,Y,J,Z*J-X*Y,X*(w[4]+w[14])-Z*w[4]
def audit():
    w=W
    print('states',*(''.join(map(str,part(p)))for p in P))
    print('table',w,'sum',sum(w))
    assert min(w)>0 and P[4]=={(0,1)} and not P[14]
    relax(w)
    assert parallel(w,1)==w
    u=[0]*15
    for i,j in product(range(15),repeat=2):
        k=P.index(close(P[i]|P[j]))
        delta=rank[i]+rank[j]-rank[k]
        assert 0<=delta<=3
        u[k]+=w[i]*w[j]*(1<<(3-delta))
    assert [8*v for v in parallel(w,2)]==u
    print('parallel x8',u)
    for name,z in [('single',w),('joined',u)]:
        out=square(z)
        mn=min(a[-1] for a in out)
        print(name,'square-free rows',len(out),'strict',sum(a[-1]>0 for a in out),'min',mn,float(mn))
        if name=='single':assert mn>0
        Z,X,Y,J,f,g=read(z)
        print(name,'Z X Y J F exterior',Z,X,Y,J,f,g,'cov',Fr(f,Z*Z),float(Fr(f,Z*Z)),
              'exterior/Z^2',float(Fr(g,Z*Z)))
        if name=='single':assert f>0 and g>=0
        else:assert f<0 and g<0
    for z in [10000]:
        V=direct(w,w,z)
        U=[0]*4
        for g in product(range(2),repeat=8):
            for v,l in entry(g).items():
                U[v]+=z**sum(g)*sum(w[i]*w[j]*(1<<int(d))for i,j,d in l.T)
        assert V==U
        a,b,c,d=V
        r=Fr(a*d-b*c,sum(V)**2)
        print('finite gates',z,'cells',V,'cov',r,float(r))
        assert r<0
if __name__=='__main__':audit()
