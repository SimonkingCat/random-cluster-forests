"""Direct small-graph checks of Section 9 with exact fractions."""
from fractions import Fraction as F
from collections import Counter
from types import SimpleNamespace as S
from itertools import combinations
import random,sys,platform

tally=Counter()
def add(*l):return tuple(map(sum,zip(*l)))
def scale(k,t):return tuple(k*x for x in t)
def diff(x,y):return tuple(a-b for a,b in zip(x,y))
def outer(v):
    a,b=v
    return a*a,a*b,b*b
def det(T):return T[0]*T[2]-T[1]**2
def pair(P,Q):return P[0]*Q[2]+P[2]*Q[0]-2*P[1]*Q[1]
def psd(T):return T[0]>=0 and T[2]>=0 and det(T)>=0
zero=(0,0,0)
def data(E):
    n=1+max([1]+[max(i,j)for i,j,w,z in E])
    D=1;C=A=0;first=(0,0);second=N=M=zero
    tally["subsets"]+=1<<len(E)
    for m in range(1,1<<len(E)):
        part=list(range(n));v=[(0,0)]*n;c=[];x=1
        while m:
            i,j,w,h=E[(m&-m).bit_length()-1];m=m&(m-1)
            x*=w
            a,b=part[i],part[j]
            u=add(diff(v[j],v[i]),h)
            if a==b:
                c.append(u)
                if len(c)>2:break
            else:
                for k in range(n):
                    if part[k]==a:v[k]=add(v[k],u);part[k]=b
        if len(c)>2:continue
        yes=part[0]==part[1]
        if len(c)==2:A+=x*(c[0][0]*c[1][1]-c[0][1]*c[1][0])**2
        elif c:
            U=scale(x,outer(c[0]))
            if yes:M=add(M,U)
            else:N=add(N,U)
        elif yes:
            C+=x;u=diff(v[0],v[1])
            first=add(first,scale(x,u));second=add(second,scale(x,outer(u)))
        else:D+=x
    R=F(C,D);mu=scale(F(1,C),first) if C else (0,0)
    P=diff(scale(F(1,D),second),scale(R,outer(mu)))
    H=diff(scale(F(1,D),diff(M,scale(R,N))),scale(R,P))
    g=(C+D)*A-det(add(M,N))
    assert g>=0 and psd(P) and psd(H)
    return S(E=E,D=D,C=C,g=g,d=F(g,D*(D+C)),L=diff(scale(D,M),scale(C,N)),
             R=R,m=mu,P=P,H=H,U=diff(P,H),B=[(0,1,R,mu)])
def parallel(K,L,branch):
    G=data(K.E+L.E)
    left=data(K.E+L.B);right=data(K.B+L.E)
    r=K.R+L.R
    X=outer(diff(K.m,L.m))
    assert G.D==K.D*L.D and G.R==r and G.H==add(K.H,L.H)
    assert G.P==add(K.P,L.P,scale(K.R*L.R/r if r else 0,X))
    a=pair(K.P,L.P);b=pair(K.U,L.U)
    assert (1+r)*(G.d-left.d-right.d)==(1+r)*a-b
    if branch=="bundle":
        assert not any(L.H) and L.D==1
        T=scale(K.D,add(K.P,scale(K.R,X)))
        assert G.g-left.g==K.D*(K.C+K.D*L.R)*det(L.P)+pair(add(K.L,scale(K.D*L.R,T)),L.P)
    if branch=="marks":
        assert 2*b<=(2+r)*a
        tally["strict_mix"]+=2*b<(2+r)*a
        tally["nonzero_pairing"]+=a!=0
    tally[branch]+=1
    return G
def physical(E,I,J,n):
    # I,J are lists of terminal labels. Terminals come first.
    T=len(I)+len(J)
    parts=Counter()
    for m in range(1<<len(E)):
        part=list(range(n));x=1
        while m:
            i,j,w=E[(m&-m).bit_length()-1];m=m&(m-1)
            x*=w
            a,b=part[i],part[j]
            if a==b:break
            part=[b if u==a else u for u in part]
        else:parts[tuple(part.index(u)for u in part[:T])]+=x
    tally["subsets"]+=1<<len(E)
    def pos(i):return 0 if i<len(I) else 1 if i<T else i-T+2
    def tag(i):return (I[i],0) if i<len(I) else (0,-J[i-len(I)]) if i<T else (0,0)
    K=data([(pos(i),pos(j),x,diff(tag(i),tag(j)))for i,j,x in E])
    h=parts[tuple(range(T))]
    assert K.D==h
    def p(*pairs):
        a=list(range(T))
        for i,j in pairs:a[max(i,j)]=min(i,j)
        return F(parts[tuple(a)],h)
    x=y=0
    for e,f in combinations([(a,b)for a in range(len(I))for b in range(len(I),T)],2):
        if len(set(e+f))!=4:continue
        prod=p(e)*p(f);joint=p(e,f)
        assert 0<=joint<=prod
        tally["path_pairs"]+=1;tally["path_strict"]+=joint<prod
        c=(I[e[0]]-I[f[0]])*(J[e[1]-len(I)]-J[f[1]-len(I)])
        x+=prod*c;y+=(joint-prod)*c
    assert K.R*K.P[1]==x and K.H[1]==y
    assert (2*y+x)**2<=K.R**2*K.P[0]*K.P[2]
    assert all(K.H[i]<=K.P[i]for i in (0,2))
    tally["Ypos"]+=y>0;tally["Yneg"]+=y<0
    if I==J==[1,0]:
        Z=sum(parts.values())
        A=B=C=0
        for (a,b,c,d),v in parts.items():
            A+=v*(a==b);B+=v*(c==d);C+=v*(a==b and c==d)
        j=p((0,2),(1,3))*h;k=p((0,3),(1,2))*h
        assert K.g==C*Z-A*B-(A+B-C)*(j+k)-4*j*k
        tally["original"]+=1
    return K
def main():
    print(sys.executable,sys.version.split()[0],platform.platform())
    seed=481035
    rng=random.Random(seed);print('seed',seed)
    weight=lambda:rng.randrange(1,7)
    tag=lambda:(rng.randrange(-4,5),rng.randrange(-4,5))
    for turn in range(56):
        def small(S):
            v=[0,1]+S
            return data([(rng.choice(v),rng.choice(v),weight(),tag()) for _ in range(rng.randrange(3,7))])
        K=small([2,3]);L=small([4,5])
        parallel(K,L,"general")
        parallel(K,data([(0,1,weight(),tag())for i in range(rng.randrange(1,5))]),"bundle")
    # Explicit two-hub pieces, both signs required. A single hub often has H12=0.
    def branch(T,a):
        U,V=[T,T+1]
        return [(0,U,weight()),(T//2+a,U,weight()),(1,V,weight()),
                (T//2+1-a,V,weight()),(U,V,weight())]
    for turn in range(66):
        I,J=([1,0],[1,0]) if turn%2==0 else ([3,-2,1],[-1,5,3])
        T=len(I)+len(J);n=T+(turn%3+1)
        E=list(combinations(range(n),2));rng.shuffle(E)
        A=[(*e,weight()) for e in E[:rng.randrange(4,7)]]
        if turn%3==0:A=[(i,T,weight())for i in range(T)]+[(0,1,weight())]
        if turn>=50:
            n=T+2;A=branch(T,turn%2)
        K=physical(A,I,J,n)
        m=T+1
        B=[(i,T,weight())for i in range(T)]
        if turn%4:B.append((0,T-1,weight()))
        if turn>=50:
            m=T+2;B=branch(T,(turn//2)%2)
        L=physical(B,I,J,m)
        if K.H[1]*L.H[1]:
            tally['same_sign' if K.H[1]*L.H[1]>0 else 'opposite_sign']+=1
        B2=[(i if i<T else i+n-T,j if j<T else j+n-T,w)for i,j,w in B]
        P=physical(A+B2,I,J,n+m-T)
        L2=data([(i if i<2 else i+n-T,j if j<2 else j+n-T,w,t)for i,j,w,t in L.E])
        G=parallel(K,L2,"marks")
        assert P.g==G.g and P.H==G.H and P.P==G.P
        e=(0,1,weight(),tag());W=data(K.E+[e])
        assert psd(diff(W.P,K.P)) and W.H==K.H
        assert (1+W.R+L.R)*pair(W.P,L.P)>=pair(W.U,L.U)
        tally["extra_edge"]+=1
    print(dict(tally));assert all(tally[k]for k in ('strict_mix','Yneg','Ypos','nonzero_pairing','same_sign','opposite_sign'))
    print("OK")
if __name__=="__main__":main()
