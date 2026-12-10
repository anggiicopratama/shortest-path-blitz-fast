import gc

gc.disable()

import os


class ScannerContext:
    parse_float = float
    parse_int = int
    parse_constant = None
    strict = True
    object_hook = None
    object_pairs_hook = None
    parse_object = None
    parse_array = None
    parse_string = None
    memo = {}


scan = None
translate = bytes.maketrans(b" \n", b",,")


def forward_fresh(adj, groups, answers, n):
    inf = 1 << 60
    for source, targets in groups.items():
        target_table = [None] * n
        for t, indices in targets.items():
            target_table[t] = indices
        remaining = len(targets)
        dist = [inf] * n
        dist[source] = 0
        for u in range(source, n):
            d = dist[u]
            if d == inf:
                continue
            indices = target_table[u]
            if indices is not None:
                text = str(d)
                for i in indices:
                    answers[i] = text
                remaining -= 1
                if not remaining:
                    break
            for v, w in adj[u]:
                nd = d + w
                if nd < dist[v]:
                    dist[v] = nd


def dial_fresh(adj, groups, answers, n, modulus):
    inf = 1 << 60
    for source, targets in groups.items():
        target_table = [None] * n
        for t, indices in targets.items():
            target_table[t] = indices
        remaining = len(targets)
        dist = [inf] * n
        dist[source] = 0
        buckets = [[] for _ in range(modulus)]
        buckets[0].append(source)
        pending = 1
        d = 0
        while pending:
            bucket = buckets[d % modulus]
            if not bucket:
                d += 1
                continue
            u = bucket.pop()
            pending -= 1
            if d != dist[u]:
                continue
            indices = target_table[u]
            if indices is not None:
                target_table[u] = None
                text = str(d)
                for i in indices:
                    answers[i] = text
                remaining -= 1
                if not remaining:
                    break
            for v, w in adj[u]:
                nd = d + w
                if nd < dist[v]:
                    dist[v] = nd
                    buckets[nd % modulus].append(v)
                    pending += 1


def dial_reused(adj, groups, answers, n, modulus):
    inf = 1 << 60
    dist = [inf] * n
    touched = []
    for source, targets in groups.items():
        for u in touched:
            dist[u] = inf
        touched.clear()
        dist[source] = 0
        touched.append(source)
        buckets = [[] for _ in range(modulus)]
        buckets[0].append(source)
        pending = 1
        d = 0
        while pending:
            bucket = buckets[d % modulus]
            if not bucket:
                d += 1
                continue
            u = bucket.pop()
            pending -= 1
            if d != dist[u]:
                continue
            indices = targets.get(u)
            if indices is not None:
                del targets[u]
                text = str(d)
                for i in indices:
                    answers[i] = text
                if not targets:
                    break
            for v, w in adj[u]:
                nd = d + w
                if nd < dist[v]:
                    if dist[v] == inf:
                        touched.append(v)
                    dist[v] = nd
                    buckets[nd % modulus].append(v)
                    pending += 1


def binary_fresh(adj, groups, answers, n):
    inf = 1 << 60
    push = heapq.heappush
    pop = heapq.heappop
    pushpop = heapq.heappushpop
    for source, targets in groups.items():
        target_table = [None] * n
        for t, indices in targets.items():
            target_table[t] = indices
        remaining = len(targets)
        dist = [inf] * n
        dist[source] = 0
        heap = []
        code = source
        while True:
            d = code >> 15
            u = code & 32767
            if d == dist[u]:
                indices = target_table[u]
                if indices is not None:
                    target_table[u] = None
                    text = str(d)
                    for i in indices:
                        answers[i] = text
                    remaining -= 1
                    if not remaining:
                        break
                deferred = None
                for v, w in adj[u]:
                    nd = d + w
                    if nd < dist[v]:
                        dist[v] = nd
                        if deferred is not None:
                            push(heap, deferred)
                        deferred = (nd << 15) | v
                if deferred is not None:
                    code = pushpop(heap, deferred) if heap else deferred
                    continue
            if heap:
                code = pop(heap)
            else:
                break


def binary_reused(adj, groups, answers, n):
    inf = 1 << 60
    dist = [inf] * n
    touched = []
    push = heapq.heappush
    pop = heapq.heappop
    pushpop = heapq.heappushpop
    for source, targets in groups.items():
        for u in touched:
            dist[u] = inf
        touched.clear()
        dist[source] = 0
        touched.append(source)
        heap = []
        code = source
        while True:
            d = code >> 15
            u = code & 32767
            if d == dist[u]:
                indices = targets.get(u)
                if indices is not None:
                    del targets[u]
                    text = str(d)
                    for i in indices:
                        answers[i] = text
                    if not targets:
                        break
                deferred = None
                for v, w in adj[u]:
                    nd = d + w
                    if nd < dist[v]:
                        if dist[v] == inf:
                            touched.append(v)
                        dist[v] = nd
                        if deferred is not None:
                            push(heap, deferred)
                        deferred = (nd << 15) | v
                if deferred is not None:
                    code = pushpop(heap, deferred) if heap else deferred
                    continue
            if heap:
                code = pop(heap)
            else:
                break


def zero_grouping(adj, sources, queries, n, forward, max_weight):
    inf = 1 << 60
    maps = {}
    if forward:
        for source in sources:
            dist = [inf] * n
            dist[source] = 0
            for u in range(source, n):
                d = dist[u]
                if d == inf:
                    continue
                for v, w in adj[u]:
                    nd = d + w
                    if nd < dist[v]:
                        dist[v] = nd
            maps[source] = dist
    elif max_weight <= 64:
        modulus = max_weight + 1
        for source in sources:
            dist = [inf] * n
            dist[source] = 0
            buckets = [[] for _ in range(modulus)]
            buckets[0].append(source)
            pending = 1
            d = 0
            while pending:
                bucket = buckets[d % modulus]
                if not bucket:
                    d += 1
                    continue
                u = bucket.pop()
                pending -= 1
                if d != dist[u]:
                    continue
                for v, w in adj[u]:
                    nd = d + w
                    if nd < dist[v]:
                        dist[v] = nd
                        buckets[nd % modulus].append(v)
                        pending += 1
            maps[source] = dist
    else:
        push = heapq.heappush
        pop = heapq.heappop
        pushpop = heapq.heappushpop
        for source in sources:
            dist = [inf] * n
            dist[source] = 0
            heap = []
            code = source
            while True:
                d = code >> 15
                u = code & 32767
                if d == dist[u]:
                    deferred = None
                    for v, w in adj[u]:
                        nd = d + w
                        if nd < dist[v]:
                            dist[v] = nd
                            if deferred is not None:
                                push(heap, deferred)
                            deferred = (nd << 15) | v
                    if deferred is not None:
                        code = pushpop(heap, deferred) if heap else deferred
                        continue
                if heap:
                    code = pop(heap)
                else:
                    break
            maps[source] = dist

    return ["0" if s == t else "-1" if (d := maps[s][t]) == inf else str(d) for s, t in queries]


def small_solve(data, n, m, q):
    values = iter(map(int, data.split()))
    next(values)
    next(values)
    next(values)
    answers = ["-1"] * q

    if not m:
        for i, (s, t) in enumerate(zip(values, values)):
            if s == t:
                answers[i] = "0"
        return "\n".join(answers) + "\n"

    adj = [[] for _ in range(n)]
    for _ in range(m):
        u = next(values)
        v = next(values)
        w = next(values)
        adj[u].append((v, w))

    groups = {}
    for i, (s, t) in enumerate(zip(values, values)):
        if s == t:
            answers[i] = "0"
        else:
            targets = groups.get(s)
            if targets is None:
                groups[s] = {t: [i]}
            else:
                targets.setdefault(t, []).append(i)

    inf = 1 << 60
    for source, targets in groups.items():
        dist = [inf] * n
        done = [False] * n
        dist[source] = 0
        remaining = len(targets)
        while remaining:
            best = inf
            u = -1
            for i, d in enumerate(dist):
                if not done[i] and d < best:
                    best = d
                    u = i
            if u < 0:
                break
            done[u] = True
            indices = targets.get(u)
            if indices is not None:
                del targets[u]
                text = str(best)
                for i in indices:
                    answers[i] = text
                remaining -= 1
                if not remaining:
                    break
            for v, w in adj[u]:
                nd = best + w
                if nd < dist[v]:
                    dist[v] = nd

    return "\n".join(answers) + "\n"


def solve_full(data):
    global _json, heapq, islice, scan
    import _json
    import heapq
    from itertools import islice

    if scan is None:
        ScannerContext.parse_string = _json.scanstring
        scan = _json.make_scanner(ScannerContext())

    values = iter(scan("[" + data[:-1].translate(translate).decode() + "]", 0)[0])
    n = next(values)
    m = next(values)
    q = next(values)

    adj = [[] for _ in range(n)] if m else None
    max_weight = 0
    forward = True
    for u, v, w in islice(zip(values, values, values), m):
        adj[u].append((v, w))
        if max_weight <= 64 and w > max_weight:
            max_weight = w
        if forward and v <= u:
            forward = False

    sources = ()
    if q <= 20000:
        queries = list(zip(values, values))
        sources = {s for s, t in queries if s != t}
        if 0 < len(sources) <= 8 and q >= 512 * len(sources):
            if len(set(queries)) >= 64 * len(sources):
                answers = zero_grouping(adj, sources, queries, n, forward, max_weight)
                return "\n".join(answers) + "\n"
    else:
        queries = zip(values, values)

    answers = ["-1"] * q
    groups = {}
    for i, (s, t) in enumerate(queries):
        if s == t:
            answers[i] = "0"
        else:
            targets = groups.get(s)
            if targets is None:
                groups[s] = {t: [i]}
            else:
                targets.setdefault(t, []).append(i)

    if m and groups:
        if len(groups) <= 8:
            if forward:
                forward_fresh(adj, groups, answers, n)
            elif max_weight <= 64:
                dial_fresh(adj, groups, answers, n, max_weight + 1)
            else:
                binary_fresh(adj, groups, answers, n)
        elif max_weight <= 64:
            dial_reused(adj, groups, answers, n, max_weight + 1)
        else:
            binary_reused(adj, groups, answers, n)

    return "\n".join(answers) + "\n"


def solve(data):
    n, m, q = map(int, data[:data.find(b"\n")].split())
    if not m or (n <= 8 and m <= 32):
        return small_solve(data, n, m, q)
    return solve_full(data)


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = os.listdir(input_dir)[0]
    descriptor = os.open(input_dir + "/" + name, os.O_RDONLY)
    data = os.read(descriptor, os.fstat(descriptor).st_size)
    os.close(descriptor)
    result = solve(data).encode()
    descriptor = os.open(output_dir + "/" + name[:-3] + ".out", os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    position = 0
    while position < len(result):
        position += os.write(descriptor, result[position:])
    os.close(descriptor)
    os._exit(0)


if __name__ == "__main__":
    main()
