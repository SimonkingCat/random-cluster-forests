"""Exact checks of the path law on each quotient, including parallel edges.

No numerical q -> 0 extrapolation. Compare two combinatorial enumerations
with integer weights. A path is identified by its ordered edge IDs.
"""

from collections import Counter
from itertools import combinations
import platform


def forests(n, edges, S):
    """Enumerate acyclic edge sets, forbidding joins within S."""
    init = tuple(n if i in S else i for i in range(n))

    def walk(e, blocks, used, mass):
        if e == len(edges):
            yield used, mass
            return
        yield from walk(e + 1, blocks, used, mass)
        u, v, w = edges[e]
        a, b = blocks[u], blocks[v]
        if a != b:
            updated = tuple(a if i == b else i for i in blocks)
            yield from walk(e + 1, updated, used + (e,), mass * w)

    yield from walk(0, init, (), 1)


def paths(i, S, adj, seen, P=(), weight=1):
    if i in S:
        yield P, seen, weight
        return
    for j, e, w in adj[i]:
        if j not in seen:
            yield from paths(j, S, adj, seen | {i}, P + (e,), weight * w)


def adjacency(n, edges, used):
    adj = [[] for _ in range(n)]
    for e in used:
        u, v, w = edges[e]
        adj[u].append((v, e, w))
        adj[v].append((u, e, w))
    return adj


def check(n, edges, counts):
    all_vertices = frozenset(range(n))
    base = adjacency(n, edges, range(len(edges)))
    U = {}
    for size in reversed(range(n + 1)):
        for seq in combinations(range(n), size):
            S = frozenset(seq)
            observed = {i: Counter() for i in all_vertices - S}
            U[S] = 0
            for F, mass in forests(n, edges, S):
                U[S] += mass
                adj = adjacency(n, edges, F)
                for i, row in observed.items():
                    hits = list(paths(i, S, adj, frozenset()))
                    assert len(hits) <= 1
                    row[hits[0][0] if hits else ()] += mass
            counts["quotients"] += 1
            for i, row in observed.items():
                predicted = {(): U[S | {i}]}
                for P, T, w in paths(i, S, base, frozenset()):
                    predicted[P] = w * U[S | T]
                assert dict(row) == predicted
                assert sum(predicted.values()) == U[S]
                counts["transitions"] += 1
                counts["path or singleton masses"] += len(predicted)
    counts["graphs"] += 1


def main():
    if not __debug__:
        raise RuntimeError("Python assertions disabled")
    print("Python", platform.python_version())
    counts = Counter()
    for mask in range(64):
        edges = [
            (i, j, 1 + (5 * i + 3 * j) % 7)
            for e, (i, j) in enumerate(combinations(range(4), 2))
            if mask >> e & 1
        ]
        check(4, edges, counts)
    check(3, [(0, 1, 1), (0, 2, 1), (1, 2, 1)], counts)
    check(
        5,
        [(0, 1, 2), (0, 1, 7), (0, 2, 4), (3, 1, 2), (2, 3, 3), (3, 4, 5), (1, 4, 2)],
        counts,
    )
    check(5, [(i, j, 1 + i + 2 * j) for i, j in combinations(range(5), 2)], counts)
    print("PASS", dict(counts))


if __name__ == "__main__":
    main()
