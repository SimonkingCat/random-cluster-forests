"""Direct rational full-law checks of the ordered forest sampler. Python 3.9+."""

from fractions import Fraction as Q
from collections import Counter
from itertools import combinations, product, permutations
from math import prod
from functools import lru_cache
import platform
import random


def bits(R):
    while R:
        b = R & -R
        yield b
        R ^= b


def sub(R):
    T = R
    while True:
        yield T
        if not T:
            return
        T = (T - 1) & R


def check_marked(n, E, q, A):
    """Evaluate the connected-set formula directly, without inversion."""
    k = 1 - q
    for T in range(1, 1 << n):
        internal = [(e, v) for e, v in E if e & T == e]
        gamma = 1 / prod((1 + v for i in bits(T) for e, v in E if e & i), start=Q(1))
        rows = {}
        for J in range(1 << len(internal)):
            blocks = list(bits(T))
            weight = Q(1)
            extra = Q(1)
            for j, (e, v) in enumerate(internal):
                if J >> j & 1:
                    weight *= v
                    extra *= 1 + v
                    blocks = [s for s in blocks if not s & e] + [
                        sum(s for s in blocks if s & e)
                    ]
            rows[J] = (blocks, weight, extra * (-k) ** len(blocks))
        direct = Counter()
        for J, (groups, vj, _) in rows.items():
            if len(groups) != 1:
                continue
            for B in sub(J):
                blocks, _, base = rows[B]
                delta = -(q / k) * gamma * vj * base
                for C in blocks:
                    for U in sub(C):
                        if U:
                            direct[U] += delta
        for U in sub(T):
            if U:
                assert A[U][T] == direct[U], (U, T, direct[U], A[U][T])


def setup(n, edge, q):
    """Sets of vertices use bit masks. The reference law sums over all edge subsets.
    Coefficients F[T] and N[u][T] extract the squarefree monomial with support T.
    Each transition sums all link sets giving the same group and parent.
    """
    E = [((1 << i) | (1 << j), Q(v)) for i, j, v in edge]
    k = 1 - q
    V = (1 << n) - 1
    B = range(V + 1)
    F = Counter()
    N = {s: Counter() for s in B if s}
    real = Counter()
    den = prod(1 + r for e, r in E)
    Z = Counter()
    for flags in product((0, 1), repeat=len(E)):
        C = list(bits(V))
        w = Q(1) / den
        for (e, v), opt in zip(E, flags):
            if opt:
                w *= v
                C = [s for s in C if not s & e] + [sum(s for s in C if s & e)]
        real[tuple(sorted(C))] += w * q ** len(C)
        for s in B:
            Z[s] += w * q ** sum(not c & s for c in C)
        for mask in range(1 << len(C)):
            found = [c for j, c in enumerate(C) if (mask >> j) & 1]
            h = w * (-k) ** len(found)
            T = sum(found)
            F[T] += h
            for c in found:
                for u in sub(c):
                    if u:
                        N[u][T] -= h * q / k
    for t in real:
        real[t] /= Z[0]
    # Recover the coefficients by triangular inversion of the marked expansion.
    A = {u: Counter() for u in N}
    for u in N:
        for T in B:
            if T & u != u:
                continue
            A[u][T] = N[u][T] - sum(
                A[u][s] * F[T ^ s] for s in sub(T) if s != T and u & s == u
            )
            assert A[u][T] >= 0

    check_marked(n, E, q, A)

    @lru_cache(None)
    def step(parts, i):
        s = sum(parts)
        nexts = Counter()
        for T in sub(V ^ s):
            if not T & i:
                continue
            links = [
                (next(j for j, P in enumerate(parts) if e & P), T & e, v)
                for e, v in E
                if e & s and e & T
            ]
            for opt in product((0, 1), repeat=len(links)):
                label = i
                parent = len(parts)
                r = Q(1)
                for active, (j, t, v) in zip(opt, links):
                    if active:
                        parent = min(parent, j)
                        label |= t
                        r *= v
                if parent == len(parts):
                    parent = None
                else:
                    r /= q
                p = r * A[label][T] * Z[s | T] / Z[s]
                if p:
                    nexts[T, parent] += p
        assert sum(nexts.values()) == 1
        return nexts

    return V, Z, real, step


def simulate(V, step, order, q, counts, edges):
    """Evaluate both covariance identities, as well as the full partition law."""
    k = 1 - q
    obs, flows = Counter(), Counter()
    groups = {}
    a, b, c, d = order[:4]

    def recurse(parts, parents, w):
        S = sum(parts)
        if S != V:
            i = next(t for t in order if not t & S)
            for (block, p), h in step(parts, i).items():
                recurse(parts + (block,), parents + (p,), w * h)
            return
        counts["forests"] += 1

        def path(i, j):
            # Symmetric difference of the two chains towards the roots.
            def ascend(vertex):
                u = next(r for r, T in enumerate(parts) if T & vertex)
                chain = set()
                while parents[u] is not None:
                    chain.add(u)
                    u = parents[u]
                return u, chain

            u, I = ascend(i)
            v, J = ascend(j)
            return I ^ J if u == v else None

        P, R = path(a, b), path(c, d)
        hx = 0 if P is None else k ** len(P)
        hy = 0 if R is None else k ** len(R)
        assert hx in (0, k, 1)
        flows["hx"] += w * hx
        flows["hy"] += w * hy
        flows["product"] += w * hx * hy
        if P is not None and R is not None:
            flows["overlap"] += w * k ** len(P | R) * (1 - k ** len(P & R))
        seed = parts[0]
        key = seed if seed & b else seed | parts[1]
        row = groups.setdefault(key, Counter())
        # Average over independent coin outcomes for this fixed forest.
        seq = [j for j, p in enumerate(parents) if p is not None]
        for flags in product((0, 1), repeat=len(seq)):
            val = w
            C = list(parts)
            for j, u in reversed(list(zip(seq, flags))):
                if u:
                    C[parents[j]] |= C[j]
                    C[j] = 0
                    val *= k
                else:
                    val *= q
            out = tuple(sorted(h for h in C if h))
            obs[out] += val
            A, B, I, J = (next(T for T in out if T & v) for v in (a, b, c, d))
            X, Y = A == B, I == J
            crossing = not X and {A, B} == {I, J}
            flows["X"] += val * X
            flows["Y"] += val * Y
            flows["XY"] += val * (X and Y)
            if crossing:
                flows["J"] += val
                no_contact = 1 / prod(
                    (1 + v for u, v in edges if u & seed and u & B), start=Q(1)
                )
                flows["seed"] += val * k * (1 - no_contact)
                flows["coin"] += val * k * (hx == k)
            row["mass"] += val
            row["x"] += val * X
            row["merged"] += val * (Y or crossing)
            row["both"] += val * (X and Y)
            counts["coin outcomes"] += 1

    recurse((), (), Q(1))
    assert flows["X"] == flows["hx"] and flows["Y"] == flows["hy"]
    assert flows["XY"] == flows["product"] + flows["overlap"]
    assert flows["overlap"] == flows["coin"] == flows["seed"]
    for row in groups.values():
        assert row["x"] * row["merged"] == row["both"] * row["mass"]
    counts["conditional factorizations"] += len(groups)
    return obs


def check(n, E, q, counts):
    V, Z, real, step = setup(n, E, q)
    orders = list(permutations(bits(V)))
    if n > 4:
        orders = random.Random(47 + n).sample(orders, 6)
    for order in orders:
        obs = simulate(
            V, step, order, q, counts, [((1 << i) | (1 << j), Q(v)) for i, j, v in E]
        )
        assert obs == real, (E, q, order, obs, real)
        counts["full partition laws"] += 1
    counts["transitions"] += step.cache_info().currsize
    counts["graphs"] += 1
    step.cache_clear()


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Python assertions disabled")
    print("Python", platform.python_version())
    counts = Counter()
    for x in range(64):
        E = [
            (i, j, Q(1 + j * r, 1 + r + 2 * i))
            for r, (i, j) in enumerate(combinations(range(4), 2))
            if x >> r & 1
        ]
        check(4, E, Q([1, 2, 5, 8][x % 4], 9), counts)
    print("Four vertices", dict(counts))
    for n, E, q in [
        (
            5,
            [
                (0, 1, 2),
                (0, 1, 3),
                (0, 2, Q(1, 10)),
                (1, 3, Q(1, 5)),
                (3, 2, Q(9, 10)),
                (4, 3, Q(7, 2)),
                (1, 4, 8),
            ],
            Q(1, 101),
        ),
        (5, [(i, j, Q(j + 1, i + 2)) for i, j in combinations(range(5), 2)], Q(2, 3)),
        (
            6,
            [(i, 3 + j, Q(1 + j, 3 + i)) for i, j in product(range(3), repeat=2)],
            Q(1, 2),
        ),
        (6, [(0, j, Q(j, 6)) for j in range(1, 6)], Q(5, 7)),
        (
            6,
            [(j, (j + 1) % 6, Q(j + 1, 9)) for j in range(6)]
            + [(2, 5, 2), (0, 4, 7), (1, 4, Q(1, 20))],
            Q(99, 100),
        ),
    ]:
        check(n, E, q, counts)
    assert (counts["full partition laws"], counts["conditional factorizations"]) == (
        1566,
        5332,
    )
    print("PASS total", dict(counts))
