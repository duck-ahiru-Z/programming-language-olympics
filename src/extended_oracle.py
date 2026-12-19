"""Small-input mathematical references. Never used for timed trials.

These functions intentionally favor independent definitions over performance.
The caller limits input size to keep exhaustive checks inexpensive.
"""
from bisect import bisect_left
from collections import deque
from functools import lru_cache
from itertools import accumulate, groupby
from math import comb, gcd, isqrt

M = 65521


def data(n):
    return [x % 257 for x in generator(n)]


def generator(n):
    x = 1
    for _ in range(n):
        x = (251 * x + 17) % M
        yield x


def digest(values):
    values = list(values)
    return sum(v * pow(31, len(values)-1-i, M) for i, v in enumerate(values)) % M


def prime(i):
    return i >= 2 and all(i % j for j in range(2, isqrt(i)+1))


def fib(n):
    # Fast doubling, independent of the iterative participant recurrence.
    if n == 0:
        return 0, 1
    a, b = fib(n // 2)
    c, d = a*(2*b-a) % M, (a*a+b*b) % M
    return (d, (c+d) % M) if n % 2 else (c, d)


def collatz_length(n):
    length = 0
    while n != 1:
        n = n//2 if n % 2 == 0 else 3*n+1
        length += 1
    return length


def matrix(n, transpose=False):
    if transpose:
        return digest(((j*73+1) % 257 for i in range(n) for j in range(i, n*n, n)))
    a = [[((i*n+k)*73+1) % 31 for k in range(n)] for i in range(n)]
    b = [[((k*n+j)*97+3) % 31 for j in range(n)] for k in range(n)]
    return digest(sum(a[i][k]*b[k][j] for k in range(n)) for i in range(n) for j in range(n))


def edit(a, b, lcs=False):
    # Prefix recursion evaluates only the requested subproblems.
    @lru_cache(None)
    def solve(i, j):
        if not i or not j:
            return 0 if lcs else i+j
        if lcs:
            return 1+solve(i-1,j-1) if a[i-1] == b[j-1] else max(solve(i-1,j), solve(i,j-1))
        return min(solve(i-1,j)+1, solve(i,j-1)+1, solve(i-1,j-1)+(a[i-1] != b[j-1]))
    return solve(len(a), len(b))


def neighbors(u, n):
    return [(3*u+k) % n for k in (1, 2, 3)]


def traversal(n, depth):
    frontier = deque([0])
    seen, order = {0}, []
    while frontier:
        u = frontier.pop() if depth else frontier.popleft()
        order.append(u)
        fresh = set()
        for v in neighbors(u, n):
            if v not in seen and v not in fresh:
                frontier.append(v)
                fresh.add(v)
        seen.update(fresh)
    return digest(order)


def components(n):
    adj = [set() for _ in range(n)]
    for i in range(n):
        j = (i*73+19) % n
        adj[i].add(j)
        adj[j].add(i)
    unseen, count = set(range(n)), 0
    while unseen:
        stack = [unseen.pop()]
        count += 1
        while stack:
            for v in adj[stack.pop()] & unseen:
                unseen.remove(v)
                stack.append(v)
    return count


def distances(n, all_pairs):
    # Bellman-Ford relaxation from each source, independent of Dijkstra/Floyd.
    def edge(i, j):
        return (i*73+j*97) % 31 + 1
    def from_source(source):
        d = [10**9]*n
        d[source] = 0
        for _ in range(n-1):
            previous = d
            d = [min(previous[j], min(previous[i]+edge(i,j) for i in range(n) if i != j))
                 if n > 1 else 0 for j in range(n)]
        return d
    return digest(v for s in (range(n) if all_pairs else (0,)) for v in from_source(s))


def knapsack(n):
    @lru_cache(None)
    def best(i, capacity):
        if i > n:
            return 0
        weight, value = i % 31+1, (i*73) % 101+1
        skip = best(i+1, capacity)
        return max(skip, value+best(i+1, capacity-weight)) if weight <= capacity else skip
    return best(1, n)


def coins(n):
    @lru_cache(None)
    def count(remaining, denomination):
        if remaining == 0:
            return 1
        if denomination == 6:
            return 0
        coin = denomination**2
        return sum(count(remaining-k*coin, denomination+1)
                   for k in range(remaining//coin+1)) % M
    return count(n, 1)


def reference(event, n):
    if not isinstance(n, int) or not 0 <= n <= 64:
        raise ValueError("reference supports integer sizes 0..64 only")
    if n == 0 and event not in ("startup", "integer", "fibonacci"):
        raise ValueError("positive size required")
    if event in ("substring_naive", "kmp", "rolling_hash") and n < 8:
        raise ValueError("size must be at least 8")
    if event == "sliding_window" and n < 16:
        raise ValueError("size must be at least 16")
    if event == "startup": return 42
    if event == "integer":
        return (pow(251,n,M) + 17*(pow(251,n,M)-1)*pow(250,-1,M)) % M
    if event == "gcd": return sum(gcd(i*73 % M+1, i*97 % M+1) for i in range(1,n+1))
    if event == "sieve": return sum(prime(i) for i in range(n+1))
    if event == "fibonacci": return fib(n)[0]
    if event == "modpow": return sum(pow(i%127+1,i,32749) for i in range(1,n+1)) % M
    if event == "collatz": return sum(map(collatz_length, range(1,n+1)))
    if event == "popcount": return sum(i.bit_count() for i in range(n))
    if event == "digit_sum": return sum(int(c) for i in range(n) for c in str(i))
    if event == "reverse_digits": return sum(int(str(i)[::-1]) for i in range(n)) % M
    if event == "trial_primes": return sum(prime(i) for i in range(2,n+1))
    if event == "divisor_count": return sum(n//i for i in range(1,n+1))
    values = data(n)
    if event == "prefix_sum": return digest(x % M for x in accumulate(values))
    if event == "histogram": return digest(values.count(i) for i in range(257))
    if event == "linear_search": return digest(values.index(i) if i in values else n for i in range(257))
    if event == "binary_search":
        def hit(k):
            target = k*73 % (2*n)
            return target//2+1 if target % 2 == 0 else 0
        return digest(hit(k) for k in range(n))
    if event == "lower_bound": return digest(bisect_left([i//4 for i in range(n)], k*73 % (n+1)) for k in range(n))
    if event in ("bubble_sort","insertion_sort","selection_sort","shell_sort","counting_sort","radix_sort","merge_sort","heap_sort","quick_sort"):
        return digest(sorted(values))
    if event == "matrix_mul": return matrix(n)
    if event == "transpose":
        return digest(((i*n+j)*73+1) % 257 for j in range(n) for i in range(n))
    if event == "dot_product": return sum(v*((i*97+3)%257) for i,v in enumerate(values)) % M
    if event == "convolution":
        b = [(i*97+3)%31 for i in range(n)]
        return digest(sum(values[i]*b[k-i] for i in range(k+1)) for k in range(n))
    if event == "polynomial":
        return digest(sum(v*pow(k,n-1-i,M) for i,v in enumerate(values)) % M for k in range(1,17))
    if event == "rolling_hash":
        return sum(digest(values[i:i+8]) for i in range(n-7)) % M
    if event in ("substring_naive", "kmp"):
        text = [(i*73)%17 for i in range(n)]
        pattern = [(i*73)%17 for i in range(8)]
        return sum(text[i:i+8] == pattern for i in range(n-7))
    if event in ("edit_distance", "lcs"):
        a = [(i*73+1)%17 for i in range(n)]
        b = [(i*97+3)%17 for i in range(n)]
        return edit(a,b,event == "lcs")
    if event in ("bfs", "dfs"): return traversal(n, event == "dfs")
    if event == "union_find": return components(n)
    if event in ("dijkstra", "floyd_warshall"): return distances(n,event == "floyd_warshall")
    if event == "knapsack": return knapsack(n)
    if event == "coin_change": return coins(n)
    if event == "grid_paths": return comb(2*n-2,n-1) % M
    if event == "stack": return digest((i*73+19)%257 for i in reversed(range(n)))
    if event == "queue": return digest((i*73+19)%257 for i in range(n))
    if event == "bitset": return len({(i*73+19)%n for i in range(n)})
    if event == "rle":
        runs = [(key,len(list(group))) for key,group in groupby((i//7)%13 for i in range(n))]
        return digest(x for pair in runs for x in pair)
    if event == "adler32":
        a = [((i*73+19)%256) for i in range(n)]
        return ((1+sum(a))*31 + (n + sum((n-i)*v for i,v in enumerate(a)))) % M
    if event == "max_subarray":
        a = [(i*73+19)%257-128 for i in range(n)]
        return max([0]+[sum(a[i:j]) for i in range(n) for j in range(i+1,n+1)])
    if event == "sliding_window": return max(sum(values[i:i+16]) for i in range(n-15))
    raise KeyError(event)
