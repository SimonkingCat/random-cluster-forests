def rank(B):
    A=[r[:] for r in B]
    n=len(A)
    assert all(A[i][j]==A[j][i] for i in range(n) for j in range(i))
    r=0;last=1
    for k in range(n):
        v=A[k][k]
        if v<0:return -1
        if v==0:
            if any(A[k][k+1:]):return -1
            continue
        for i in range(k+1,n):
            for j in range(i,n):
                t=A[i][j]*v-A[i][k]*A[k][j]
                assert t%last==0
                A[i][j]=A[j][i]=t//last
        last=v;r+=1
    return r
def unpack(x,d):
    assert len(x)==d*(d+1)//2
    return [[x[max(i,j)*(max(i,j)+1)//2+min(i,j)] for i in range(d)] for j in range(d)]
def edge(n,g):
 return [(i,j)for i in range(n)for j in range(i)if g>>(i*(i-1)//2+j)&1]
