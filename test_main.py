import heapq
import random
import unittest

from main import solve, solve_full


def reference(n, edges, queries):
    adj = [[] for _ in range(n)]
    for u, v, w in edges:
        adj[u].append((v, w))
    out = []
    for s, t in queries:
        dist = [None] * n
        dist[s] = 0
        heap = [(0, s)]
        while heap:
            d, u = heapq.heappop(heap)
            if d != dist[u]:
                continue
            for v, w in adj[u]:
                nd = d + w
                if dist[v] is None or nd < dist[v]:
                    dist[v] = nd
                    heapq.heappush(heap, (nd, v))
        out.append(-1 if dist[t] is None else dist[t])
    return out


def encode(n, edges, queries):
    lines = [f"{n} {len(edges)} {len(queries)}"]
    lines.extend(f"{u} {v} {w}" for u, v, w in edges)
    lines.extend(f"{s} {t}" for s, t in queries)
    return ("\n".join(lines) + "\n").encode()


class SolverTests(unittest.TestCase):
    def check(self, n, edges, queries):
        expected = reference(n, edges, queries)
        data = encode(n, edges, queries)
        for implementation in (solve, solve_full):
            actual = list(map(int, implementation(data).split()))
            self.assertEqual(actual, expected)

    def test_edges(self):
        self.check(1, [], [(0, 0)])
        self.check(2, [(0, 1, 7)], [(1, 0), (0, 1), (1, 1)])
        self.check(2, [(0, 1, 9), (0, 1, 2), (0, 1, 5)], [(0, 1)] * 4)
        self.check(4, [(0, 1, 0), (1, 0, 0), (1, 2, 3), (0, 2, 10)], [(0, 2), (3, 0)])
        self.check(4, [(0, 1, 5), (1, 2, 5), (0, 2, 11), (2, 3, 2**31)], [(0, 3)])
        self.check(4, [(0, 1, 2**50), (1, 2, 2**50), (2, 3, 2**50), (0, 3, 2**62)], [(0, 3)])

    def test_dense_zero_grouping(self):
        rng = random.Random(907)
        for mode in ("forward", "dial", "binary"):
            n = 80
            edges = []
            for _ in range(400):
                if mode == "forward":
                    u = rng.randrange(n - 1)
                    v = rng.randrange(u + 1, n)
                else:
                    u = rng.randrange(n)
                    v = rng.randrange(n)
                weight = rng.randrange(100, 1000) if mode != "dial" else rng.randrange(10)
                edges.append((u, v, weight))
            queries = [(i % 2, rng.randrange(n)) for i in range(1200)]
            self.check(n, edges, queries)

    def test_random(self):
        rng = random.Random(20261210)
        for case in range(400):
            n = rng.randint(1, 35)
            m = rng.randint(0, 100)
            q = rng.randint(1, 80)
            weight_cap = 30 if case % 2 else 10**12
            edges = [(rng.randrange(n), rng.randrange(n), rng.randrange(weight_cap)) for _ in range(m)]
            queries = [(rng.randrange(n), rng.randrange(n)) for _ in range(q)]
            self.check(n, edges, queries)


if __name__ == "__main__":
    unittest.main()
