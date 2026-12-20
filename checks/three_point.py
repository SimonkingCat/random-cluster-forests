"""Independent exhaustive checks for the forest inequality, its equality case,
and the Rayleigh difference inequality. Use integral forest weights only."""

from itertools import combinations
from collections import Counter
import platform
import networkx as nx


def partitions(n, E):
    m = len(E)

    def step(j, part):
        if j == m:
            yield part, 1
            return
        a, b, w = E[j]
        yield from step(j + 1, part)
        i, k = part[a], part[b]
        if i != k:
            out = tuple(i if l == k else l for l in part)
            for pp, h in step(j + 1, out):
                yield pp, h * w

    c = Counter()
    for p, w in step(0, tuple(range(n))):
        c[p] += w
    return list(c.items())


def median(G, T):
    L = []
    for i in G:
        H = G.copy()
        H.remove_node(i)
        if all(len(set(c) & set(T)) <= 1 for c in nx.connected_components(H)):
            L.append(i)
    return L


def check(G, mode, C, operators):
    n = len(G)
    V = list(range(n))
    E = [(i, j, 1 if mode == 0 else 1 + (3 * i + 7 * j + n) % 11) for i, j in G.edges]
    F = partitions(n, E)
    N = sum(w for _, w in F)
    p = [[sum(w for r, w in F if r[i] == r[j]) for i in V] for j in V]
    for a, b, c in combinations(V, 3):
        t = sum(w for r, w in F if r[a] == r[b] == r[c])
        s = p[a][b] * p[b][c] * p[a][c] - N * t * t
        assert s >= 0
        M = median(G, (a, b, c))
        assert len(M) == int(s == 0), (E, (a, b, c), M, s)
        C["triples"] += 1
        C["equality"] += s == 0
        # derivative saturation at a field with an infinite limiting root is
        # already covered by the direct cut check
        if s == 0 and t < p[b][c]:
            v = p[b][c]

            def L(i, j):
                if i == a or j == a:
                    return N * p[i][j] * (t - v) ** 2
                return (
                    N
                    * (
                        p[i][j] * t * t
                        - 2 * v * t * sum(w for r, w in F if r[a] == r[i] == r[j])
                    )
                    + v * v * p[a][i] * p[a][j]
                )

            assert L(b, c) == 0
            for i, j, _ in E:
                assert L(b, i) * L(c, j) == L(b, j) * L(c, i)
                C["edge propagation"] += 1
    C["graphs"] += 1
    if not operators:
        return
    # real diagonal fields 0, -3, +4 at each marked site and one signed field
    for fields in (
        [[0] * n]
        + [[u * int(i == a) for i in V] for a in V for u in [-3, 4]]
        + [[i % 5 - 2 for i in V]]
    ):
        cache = {}

        def d(*I):
            if len(set(I)) < len(I):
                return 0
            if tuple(sorted(I)) in cache:
                return cache[tuple(sorted(I))]
            z = 0
            for pp, w in F:
                U = set(pp[i] for i in I)
                if len(U) != len(I):
                    continue
                for i in set(pp) - U:
                    w *= 1 + sum(fields[j] for j in V if pp[j] == i)
                z += w
            cache[tuple(sorted(I))] = z
            return z

        for b in V:
            for c in V:
                if b == c:
                    continue
                dy = d(b) * d(c) - d() * d(b, c)
                for i, j, w in E:
                    if b not in (i, j):
                        continue
                    l = i + j - b
                    slope = d(b, l) * d(b, c) - d(b) * d(b, l, c)
                    assert slope >= 0
                    dy -= w * slope
                    C["slope"] += 1
                assert dy >= 0
                C["operator inequality"] += 1


def main():
    print("Python", platform.python_version(), "networkx", nx.__version__)
    C = Counter()
    for G in nx.graph_atlas_g():
        if len(G) < 3 or not nx.is_connected(G):
            continue
        if len(G) > 6 and not (len(G) == 7 and len(G.edges) <= 9):
            continue
        for mode in (0, 1):
            check(G, mode, C, len(G) <= 5)
    assert (C["graphs"], C["triples"], C["equality"]) == (718, 20212, 7002)
    print(C)
    print("PASS")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("do not use -O")
    main()
