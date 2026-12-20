"""Proof checker using integers and the standard library. No search tolerances."""
from pathlib import Path
from itertools import combinations,product,combinations_with_replacement
import sys,collections,hashlib,math,platform
from report import groups,read
if not __debug__:raise RuntimeError('assertions required')
def unpack(v,k):
 assert len(v)==k*(k+1)//2
 return [[v[max(i,j)*(max(i,j)+1)//2+min(i,j)]for j in range(k)]for i in range(k)]
def ok(A):
 # Fraction-free symmetric pivots, choosing a largest diagonal each time.
 S=[r[:]for r in A]
 if any(S[i][j]!=S[j][i] for i in range(len(S))for j in range(i)):return False
 den=1
 while S:
    k=max(range(len(S)),key=lambda i:S[i][i])
    v=S[k][k]
    if v<=0:return not any(any(r) for r in S)
    row=S.pop(k);row.pop(k)
    for x in S:x.pop(k)
    for i,r in enumerate(S):
        for j,t in enumerate(r):
            val=t*v-row[i]*row[j]
            assert val%den==0
            r[j]=val//den
    den=v
 return True
def pairs(n):
 return [(a,b)for a in range(n)for b in range(a)]
def get(s):
 return [(int(s[i]),int(s[i+1]))for i in range(0,len(s),2)]
def cut(n,edges):
 # Check every cut. A connected multigraph without bridges has cut size at least two.
 for x in range(1,2**(n-1)):
    c=0
    for a,b in edges:
        if ((x>>a)^(x>>b))&1:
            c+=1
            if c==2:break
    if c<2:return False
 return True
def lift(n,N):
 for t in combinations_with_replacement(range(n),N-n):
    yield [1+t.count(i)for i in range(n)]
def all_inputs(G,N):
 # For each skeleton choose nonempty multiplicities with a direct bound per pair.
 for n in range(2,N+1):
    pp=pairs(n)
    glist=[int(l)for l in open(G/("graphs-%d.txt"%n))]
    assert len(set(glist))==len(glist)==[0,1,2,4,11,34,156,1044,12346,274668][n]
    for g in glist:
        e=[p for i,p in enumerate(pp)if g>>i&1]
        if not n-1<=len(e)<=2*n-2:continue
        if n==N:
            if len(e)>n and cut(n,e):yield n,''.join(str(x)+str(y)for x,y in e)
            continue
        # Minimum multiplicity is two for each edge that separates a cut.
        mins=[1]*len(e);good=True
        for z in range(1,1<<(n-1)):
            r=[j for j,(a,b)in enumerate(e) if ((z>>a)^(z>>b))&1]
            if not r:good=False;break
            if len(r)==1:mins[r[0]]=2
        if not good or sum(mins)>2*n-2:continue
        seen=set()
        for b in lift(n,N):
            choices=[range(m,1+min(b[x]*b[y],m+(2*n-2-sum(mins)))) for m,(x,y)in zip(mins,e)]
            for val in product(*choices):
                if n<sum(val)<=2*n-2 and val not in seen:
                    seen.add(val)
                    yield n,''.join((str(x)+str(y))*j for (x,y),j in zip(e,val))
def sign(n,E):
 ds=collections.Counter(u for x in E for u in x)
 return (n,tuple(sorted(ds.values())),tuple(sorted((tuple(sorted((ds[x],ds[y]))),m) for (x,y),m in collections.Counter(E).items())))
def budget(n,S,which,negative,N):
    E=S[:which]+S[which+1:]
    assert cut(n,E)
    possible=[(x,y)for x,y in pairs(n) if sign(n,E+[(x,y)]) in negative]
    assert S[which]in possible
    room=0
    for b in lift(n,N):
        if all(b[x]*b[y]>=E.count((x,y))for x,y in set(E)):
            room=max(room,sum(b[x]*b[y]-E.count((x,y))for x,y in possible))
    assert room>0
    return (N+1-n)*room
def mul(A,B):
 out=[]
 for row in A:
    r=[0]*len(B)
    for a,b in zip(row,B):
        if a:
            for j,u in enumerate(b):r[j]+=a*u
    out.append(r)
 return out
def main(graph,core,nb,claim,N):
 N=int(N)
 print(sys.executable,sys.version.split()[0],platform.platform())
 valid=set(all_inputs(Path(graph),N))
 print('independent support list',len(valid),flush=True)
 err={};ns=collections.Counter()
 for t,k,x,y,i,j,A in read(core):
    assert i==j==-1
    valid.remove(t)
    if not ok(A):err[t]=A;ns[t[0],k]+=1
 assert not valid
 print('indefinite',len(err),ns,flush=True)
 book={sign(n,get(g)) for n,g in err}
 print('profiles',len(book))
 bounds=collections.Counter();pairs_used=0;largest=0
 with open(claim)as f:
    for num,(t,k,M)in enumerate(groups(nb)):
        target=err.pop(t)
        line=f.readline().split()
        n,s=t;assert int(line[0])==n and line[1]==s
        den,m=map(int,line[2:4])
        items=list(map(int,line[4:4+m]))
        assert len(set(items))==m and den>0
        E=get(s)
        assert len(M)==1+len(E)*(len(E)-1)
        R=M[-1,-1];assert R==target and not ok(R)
        Y=unpack(list(map(int,line[4+m:])),len(R))
        Q=[[a*den for a in r]for r in R]
        cost={i:budget(n,E,i,book,N)for i in {x for z in items for x in divmod(z,100)}}
        bounds.update(cost.values())
        for z in items:
            i,j=divmod(z,100);assert 0<=i<j<len(E)
            A=M[i,j];B=M[j,i];assert ok(A)and ok(B)
            D=mul(mul(A,Y),B)
            scaled=sum(x*y for u,v in zip(D,Y)for x,y in zip(u,v))*cost[i]*cost[j]
            assert 0<=scaled<=den**2
            largest=max(largest,(10**6*scaled+den**2-1)//(den**2))
            for a,r in enumerate(Q):
                for b in range(len(r)):r[b]+=D[a][b]+D[b][a]
            pairs_used+=1
        assert ok(Q),t
    assert not f.read().strip()
 assert not err
 print("uses",pairs_used,"multiplicities by position",dict(sorted(bounds.items())))
 print("maximum squared norm rounded up in millionths",largest)
 for path in (core,nb,claim):
    with open(path,'rb')as f:
        d=hashlib.sha256()
        for block in iter(lambda:f.read(1048576),b''):d.update(block)
    print(Path(path).name,d.hexdigest())
 print('OK')
if __name__=='__main__':main(*sys.argv[1:])
