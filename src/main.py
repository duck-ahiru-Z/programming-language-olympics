import sys

def run(event, n):
    if event == 'startup':
        return 42
    if event == 'integer':
        r = 1
        for _ in range(n):
            r = (r * 251 + 17) % 65521
        return r
    if event == 'gcd':
        r = 0
        for i in range(1, n+1):
            a, b = (i*73)%65521+1, (i*97)%65521+1
            while b:
                a, b = b, a%b
            r += a
        return r
    if event == 'sieve':
        m = bytearray(n+1)
        p = 2
        while p*p <= n:
            if not m[p]:
                for j in range(p*p, n+1, p):
                    m[j] = 1
            p += 1
        r = 0
        for i in range(2, n+1):
            if not m[i]:
                r += 1
        return r
    raise ValueError(event)

if __name__ == '__main__':
    print(run(sys.argv[1], int(sys.argv[2])))
