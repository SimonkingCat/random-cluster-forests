"""Four-coordinate obstruction for a candidate five-terminal partition law."""
from itertools import combinations, product
from collections import Counter

if not __debug__:
    raise RuntimeError("Assertions are required")


def join(state, edge):
    mass, p = state
    i, j = edge
    if p[i] == p[j]:
        return state
    return 2 * mass, tuple(p[i] if a == p[j] else a for a in p)


def canonical(p):
    return tuple(p.index(a) for a in p)


# Entries are indexed by b,u,v,c,d, with powers in ascending order.
layers = [Counter() for i in range(3)]
edges = tuple(product(range(3), range(3, 5)))
for left, mass, sign in zip(('000', '001', '010', '011', '012'),
                            (7, 2, 2, 2, 2), (1, -1, -1, 4, -3)):
    for right, correction in (((3, 3), sign), ((3, 4), -sign)):
        p = tuple(map(int, left)) + right
        for degree, base in ((2, mass), (1, correction)):
            for count in range(degree + 1):
                for subset in combinations(edges, count):
                    state = base, p
                    for e in subset:
                        state = join(state, e)
                    value, key = state
                    layers[degree-count][canonical(key)] += (2**count) * value

keys = set().union(*layers)
assert len(keys) == 52
for p in keys:
    c, b, a = [t[p] for t in layers]
    assert min(a, b + 6000*a, c + 3000*b + 9000000*a) >= 0


def read(t):
    out = [0] * 4
    for (_, u, v, c, d), mass in t.items():
        x = u == v
        y = c == d and c not in (u, v)
        for i, flag in enumerate((True, x, y, x and y)):
            out[i] += flag * mass
    return out


def mul(a, b):
    return [sum(x*y for i, x in enumerate(a) for j, y in enumerate(b) if i+j == k)
            for k in range(len(a)+len(b)-1)]


z, x, y, xy = zip(*(read(t) for t in layers))
p = [a-b for a, b in zip(mul(z, xy), mul(x, y))]
assert p == [31680, 2376, -7680, 54, 0]
assert (z, x, y, xy) == ((5544, 720, 30), (3960, 432, 18),
                         (104, 32, 15), (80, 21, 9))
print('partitions', len(keys), 'Z^2 covariance coefficients', p)
print('PASS')
