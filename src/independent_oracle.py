"""Independent, deliberately direct references for selected championship events.

These use mathematical definitions and simple collections rather than the DSL.
They are intended for small verification inputs, outside measured processes.
"""
from collections import Counter

MOD = 65521


def samples(n):
    x = 1
    values = []
    for _ in range(n):
        x = (251 * x + 17) % MOD
        values.append(x % 257)
    return values


def checksum(values):
    result = 0
    for value in values:
        result = (31 * result + value) % MOD
    return result


def histogram(n):
    counts = Counter(samples(n))
    return checksum(counts[i] for i in range(257))


def linear_search(n):
    values = samples(n)
    first = {}
    for i, value in enumerate(values):
        first.setdefault(value, i)
    return checksum(first.get(i, n) for i in range(257))


def polynomial(n):
    values = samples(n)
    evaluations = (
        sum(value * pow(k, n - 1 - i, MOD) for i, value in enumerate(values)) % MOD
        for k in range(1, 17)
    )
    return checksum(evaluations)


def rolling_hash(n):
    if n < 8:
        raise ValueError("rolling_hash requires n >= 8")
    values = samples(n)
    hashes = [
        sum(value * pow(31, 7 - j, MOD) for j, value in enumerate(values[i:i + 8])) % MOD
        for i in range(n - 7)
    ]
    return sum(hashes) % MOD


def sliding_window(n):
    if n < 16:
        raise ValueError("sliding_window requires n >= 16")
    values = samples(n)
    return max(sum(values[i:i + 16]) for i in range(n - 15))


REFERENCES = {
    "histogram": histogram,
    "linear_search": linear_search,
    "polynomial": polynomial,
    "rolling_hash": rolling_hash,
    "sliding_window": sliding_window,
}
