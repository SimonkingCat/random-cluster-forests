"""Check all template specializations as formal matrices, including multiplicities."""
from templates import I,P,idx,reps,parent,raw,np
from functools import lru_cache
@lru_cache(None)
def pin(mask):
    states=[P.index(frozenset(e for e in p if not set(e)&set(mask)))for p in P]
    image=np.array([idx[states[i],states[j]]for i,j in I])
    factor=np.array([1+int(i!=j and states[i]==states[j]) for i,j in I])
    return image,factor
def template(s):
    pairs=[('1','1') if int(a)+int(b)<=2 else (a,b)for a,b in zip(s,s[4:])]
    return ''.join(sum(zip(*pairs),()))
def main():
    count=cnt=0
    for s in reps():
        if parent(s) not in {'11111111','11111112','11111122','11121112'}:continue
        count+=1
        t=template(s)
        if s==t:continue
        cnt+=1
        i,a=pin(tuple(j for j,u in enumerate(s[:4])if u=='0'))
        k,b=pin(tuple(j for j,u in enumerate(s[4:])if u=='0'))
        M=raw(s);N=raw(t)
        r=sum(map(int,s));u=sum(map(int,t))
        assert r<=u and not M[r+1:].any() and not N[u+1:].any()
        for d in range(u+1):
            val=N[u-d][np.ix_(i,k)]*a[:,None]*b[None,:]
            dif=val-((1<<s.count('0'))*M[r-d]if d<=r else 0)
            assert not dif.any(),(s,t,d,dif.min(),dif.max())
    assert count==195
    print('covered',count,'proper specializations',cnt,'all entries and powers matched')
if __name__=='__main__':main()
