"""Independent twelve-vertex gate enumeration at q=1/2."""
from partitions import P,part,product
def direct(a,b,z):
    val=[0]*4
    for g in product(range(2),repeat=8):
        weight=z**sum(g)
        for i,p in enumerate(P):
            for j,t in enumerate(P):
                # Uncontracted labels of eight ports and four isolated query sites.
                c=list(part(p))+[4+x for x in part(t)]+list(range(8,12))
                v=weight*a[i]*b[j]
                for m,h in enumerate(g):
                    u,w=c[m],c[8+m%4]
                    if h and u!=w:
                        c=[u if r==w else r for r in c]
                        v*=2
                val[2*(c[8]==c[9])+(c[10]==c[11])]+=v
    return val
