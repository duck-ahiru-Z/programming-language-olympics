def divi(a,b); a/b; end
def e_startup(n)
  return 42
end

def e_integer(n)
  r = 1
  i = 0
  while i < n
    r = (r*251+17)%65521
    i += 1
  end
  return r
end

def e_gcd(n)
  r = 0
  i = 1
  while i < n+1
    a = (i*73)%65521+1
    b = (i*97)%65521+1
    while b != 0
      t = a%b
      a = b
      b = t
    end
    r = r+a
    i += 1
  end
  return r
end

def e_sieve(n)
  m = Array.new(n+1,0)
  p = 2
  while p*p <= n
    if m[p] == 0
      j = p*p
      while j <= n
        m[j] = 1
        j = j+p
      end
    end
    p = p+1
  end
  r = 0
  i = 2
  while i < n+1
    if m[i] == 0
      r = r+1
    end
    i += 1
  end
  return r
end

def e_fibonacci(n)
  a = 0
  b = 1
  i = 0
  while i < n
    t = (a+b)%65521
    a = b
    b = t
    i += 1
  end
  return a
end

def e_modpow(n)
  r = 0
  i = 1
  while i < n+1
    a = i%127+1
    b = i
    t = 1
    while b > 0
      if b%2 == 1
        t = (t*a)%32749
      end
      a = (a*a)%32749
      b = divi(b,2)
    end
    r = (r+t)%65521
    i += 1
  end
  return r
end

def e_collatz(n)
  r = 0
  i = 1
  while i < n+1
    x = i
    while x > 1
      if x%2 == 0
        x = divi(x,2)
      else
        x = 3*x+1
      end
      r = r+1
    end
    i += 1
  end
  return r
end

def e_popcount(n)
  r = 0
  i = 0
  while i < n
    x = i
    while x > 0
      r = r+x%2
      x = divi(x,2)
    end
    i += 1
  end
  return r
end

def e_digit_sum(n)
  r = 0
  i = 0
  while i < n
    x = i
    while x > 0
      r = r+x%10
      x = divi(x,10)
    end
    i += 1
  end
  return r
end

def e_reverse_digits(n)
  r = 0
  i = 0
  while i < n
    x = i
    t = 0
    while x > 0
      t = t*10+x%10
      x = divi(x,10)
    end
    r = (r+t)%65521
    i += 1
  end
  return r
end

def e_trial_primes(n)
  r = 0
  i = 2
  while i < n+1
    p = 2
    while p*p <= i && i%p != 0
      p = p+1
    end
    if p*p > i
      r = r+1
    end
    i += 1
  end
  return r
end

def e_divisor_count(n)
  r = 0
  i = 1
  while i < n+1
    d = 1
    while d*d <= i
      if i%d == 0
        r = r+1
        if d*d != i
          r = r+1
        end
      end
      d = d+1
    end
    i += 1
  end
  return r
end

def e_prefix_sum(n)
  a = Array.new(n,0)
  x = 1
  i = 0
  while i < n
    x = (x*251+17)%65521
    a[i] = x%257
    i += 1
  end
  r = 0
  i = 0
  while i < n
    r = (r+a[i])%65521
    a[i] = r
    i += 1
  end
  r = 0
  i = 0
  while i < n
    r = (r*31+a[i])%65521
    i += 1
  end
  return r
end

def e_histogram(n)
  a = Array.new(n,0)
  x = 1
  i = 0
  while i < n
    x = (x*251+17)%65521
    a[i] = x%257
    i += 1
  end
  h = Array.new(257,0)
  i = 0
  while i < n
    h[a[i]] = h[a[i]]+1
    i += 1
  end
  r = 0
  i = 0
  while i < 257
    r = (r*31+h[i])%65521
    i += 1
  end
  return r
end

def e_linear_search(n)
  a = Array.new(n,0)
  x = 1
  i = 0
  while i < n
    x = (x*251+17)%65521
    a[i] = x%257
    i += 1
  end
  r = 0
  k = 0
  while k < 257
    i = 0
    while i < n && a[i] != k
      i = i+1
    end
    r = (r*31+i)%65521
    k += 1
  end
  return r
end

def e_binary_search(n)
  a = Array.new(n,0)
  i = 0
  while i < n
    a[i] = i*2
    i += 1
  end
  r = 0
  k = 0
  while k < n
    lo = 0
    hi = n
    target = (k*73)%(n*2)
    while lo < hi
      m = divi(lo+hi,2)
      if a[m] < target
        lo = m+1
      else
        hi = m
      end
    end
    if lo < n && a[lo] == target
      r = (r*31+lo+1)%65521
    else
      r = (r*31)%65521
    end
    k += 1
  end
  return r
end

def e_lower_bound(n)
  a = Array.new(n,0)
  i = 0
  while i < n
    a[i] = divi(i,4)
    i += 1
  end
  r = 0
  k = 0
  while k < n
    lo = 0
    hi = n
    target = (k*73)%(n+1)
    while lo < hi
      m = divi(lo+hi,2)
      if a[m] < target
        lo = m+1
      else
        hi = m
      end
    end
    r = (r*31+lo)%65521
    k += 1
  end
  return r
end

def e_bubble_sort(n)
  a = Array.new(n,0)
  x = 1
  i = 0
  while i < n
    x = (x*251+17)%65521
    a[i] = x%257
    i += 1
  end
  i = 0
  while i < n
    j = 1
    while j < n-i
      if a[j-1] > a[j]
        t = a[j]
        a[j] = a[j-1]
        a[j-1] = t
      end
      j += 1
    end
    i += 1
  end
  r = 0
  i = 0
  while i < n
    r = (r*31+a[i])%65521
    i += 1
  end
  return r
end

def e_insertion_sort(n)
  a = Array.new(n,0)
  x = 1
  i = 0
  while i < n
    x = (x*251+17)%65521
    a[i] = x%257
    i += 1
  end
  i = 1
  while i < n
    t = a[i]
    j = i
    while j > 0 && a[j-1] > t
      a[j] = a[j-1]
      j = j-1
    end
    a[j] = t
    i += 1
  end
  r = 0
  i = 0
  while i < n
    r = (r*31+a[i])%65521
    i += 1
  end
  return r
end

def e_selection_sort(n)
  a = Array.new(n,0)
  x = 1
  i = 0
  while i < n
    x = (x*251+17)%65521
    a[i] = x%257
    i += 1
  end
  i = 0
  while i < n
    p = i
    j = i+1
    while j < n
      if a[j] < a[p]
        p = j
      end
      j += 1
    end
    t = a[i]
    a[i] = a[p]
    a[p] = t
    i += 1
  end
  r = 0
  i = 0
  while i < n
    r = (r*31+a[i])%65521
    i += 1
  end
  return r
end

def e_shell_sort(n)
  a = Array.new(n,0)
  x = 1
  i = 0
  while i < n
    x = (x*251+17)%65521
    a[i] = x%257
    i += 1
  end
  gap = divi(n,2)
  while gap > 0
    i = gap
    while i < n
      t = a[i]
      j = i
      while j >= gap && a[j-gap] > t
        a[j] = a[j-gap]
        j = j-gap
      end
      a[j] = t
      i += 1
    end
    gap = divi(gap,2)
  end
  r = 0
  i = 0
  while i < n
    r = (r*31+a[i])%65521
    i += 1
  end
  return r
end

def e_counting_sort(n)
  a = Array.new(n,0)
  x = 1
  i = 0
  while i < n
    x = (x*251+17)%65521
    a[i] = x%257
    i += 1
  end
  h = Array.new(257,0)
  i = 0
  while i < n
    h[a[i]] = h[a[i]]+1
    i += 1
  end
  p = 0
  i = 0
  while i < 257
    j = 0
    while j < h[i]
      a[p] = i
      p = p+1
      j += 1
    end
    i += 1
  end
  r = 0
  i = 0
  while i < n
    r = (r*31+a[i])%65521
    i += 1
  end
  return r
end

def e_radix_sort(n)
  a = Array.new(n,0)
  x = 1
  i = 0
  while i < n
    x = (x*251+17)%65521
    a[i] = x%257
    i += 1
  end
  b = Array.new(n,0)
  h = Array.new(16,0)
  base = 1
  while base <= 256
    i = 0
    while i < 16
      h[i] = 0
      i += 1
    end
    i = 0
    while i < n
      d = divi(a[i],base)%16
      h[d] = h[d]+1
      i += 1
    end
    p = 0
    i = 0
    while i < 16
      t = h[i]
      h[i] = p
      p = p+t
      i += 1
    end
    i = 0
    while i < n
      d = divi(a[i],base)%16
      b[h[d]] = a[i]
      h[d] = h[d]+1
      i += 1
    end
    i = 0
    while i < n
      a[i] = b[i]
      i += 1
    end
    base = base*16
  end
  r = 0
  i = 0
  while i < n
    r = (r*31+a[i])%65521
    i += 1
  end
  return r
end

def e_merge_sort(n)
  a = Array.new(n,0)
  x = 1
  i = 0
  while i < n
    x = (x*251+17)%65521
    a[i] = x%257
    i += 1
  end
  b = Array.new(n,0)
  w = 1
  while w < n
    lo = 0
    while lo < n
      mid = lo+w
      hi = lo+2*w
      if mid > n
        mid = n
      end
      if hi > n
        hi = n
      end
      i = lo
      j = mid
      k = lo
      while k < hi
        if i < mid && (j >= hi || a[i] <= a[j])
          b[k] = a[i]
          i = i+1
        else
          b[k] = a[j]
          j = j+1
        end
        k += 1
      end
      lo = hi
    end
    k = 0
    while k < n
      a[k] = b[k]
      k += 1
    end
    w = w*2
  end
  r = 0
  i = 0
  while i < n
    r = (r*31+a[i])%65521
    i += 1
  end
  return r
end

def e_heap_sort(n)
  a = Array.new(n,0)
  x = 1
  i = 0
  while i < n
    x = (x*251+17)%65521
    a[i] = x%257
    i += 1
  end
  start = divi(n,2)
  stop = n
  while stop > 1
    p = 0
    if start > 0
      start = start-1
      p = start
    else
      stop = stop-1
      t = a[0]
      a[0] = a[stop]
      a[stop] = t
    end
    while p*2+1 < stop
      c = p*2+1
      if c+1 < stop && a[c] < a[c+1]
        c = c+1
      end
      if a[p] >= a[c]
        p = stop
      else
        t = a[p]
        a[p] = a[c]
        a[c] = t
        p = c
      end
    end
  end
  r = 0
  i = 0
  while i < n
    r = (r*31+a[i])%65521
    i += 1
  end
  return r
end

def e_quick_sort(n)
  a = Array.new(n,0)
  x = 1
  i = 0
  while i < n
    x = (x*251+17)%65521
    a[i] = x%257
    i += 1
  end
  ls = Array.new(n,0)
  hs = Array.new(n,0)
  top = 1
  ls[0] = 0
  hs[0] = n-1
  while top > 0
    top = top-1
    lo = ls[top]
    hi = hs[top]
    pivot = a[hi]
    p = lo
    i = lo
    while i < hi
      if a[i] < pivot
        t = a[i]
        a[i] = a[p]
        a[p] = t
        p = p+1
      end
      i += 1
    end
    t = a[p]
    a[p] = a[hi]
    a[hi] = t
    if lo < p-1
      ls[top] = lo
      hs[top] = p-1
      top = top+1
    end
    if p+1 < hi
      ls[top] = p+1
      hs[top] = hi
      top = top+1
    end
  end
  r = 0
  i = 0
  while i < n
    r = (r*31+a[i])%65521
    i += 1
  end
  return r
end

def e_matrix_mul(n)
  a = Array.new(n*n,0)
  b = Array.new(n*n,0)
  c = Array.new(n*n,0)
  i = 0
  while i < n*n
    a[i] = (i*73+1)%31
    b[i] = (i*97+3)%31
    i += 1
  end
  i = 0
  while i < n
    j = 0
    while j < n
      t = 0
      k = 0
      while k < n
        t = t+a[i*n+k]*b[k*n+j]
        k += 1
      end
      c[i*n+j] = t
      j += 1
    end
    i += 1
  end
  r = 0
  i = 0
  while i < n*n
    r = (r*31+c[i])%65521
    i += 1
  end
  return r
end

def e_transpose(n)
  a = Array.new(n*n,0)
  b = Array.new(n*n,0)
  i = 0
  while i < n*n
    a[i] = (i*73+1)%257
    i += 1
  end
  i = 0
  while i < n
    j = 0
    while j < n
      b[j*n+i] = a[i*n+j]
      j += 1
    end
    i += 1
  end
  r = 0
  i = 0
  while i < n*n
    r = (r*31+b[i])%65521
    i += 1
  end
  return r
end

def e_dot_product(n)
  a = Array.new(n,0)
  x = 1
  i = 0
  while i < n
    x = (x*251+17)%65521
    a[i] = x%257
    i += 1
  end
  r = 0
  i = 0
  while i < n
    r = (r+a[i]*((i*97+3)%257))%65521
    i += 1
  end
  return r
end

def e_convolution(n)
  a = Array.new(n,0)
  x = 1
  i = 0
  while i < n
    x = (x*251+17)%65521
    a[i] = x%257
    i += 1
  end
  b = Array.new(n,0)
  i = 0
  while i < n
    b[i] = (i*97+3)%31
    i += 1
  end
  r = 0
  k = 0
  while k < n
    t = 0
    i = 0
    while i < k+1
      t = t+a[i]*b[k-i]
      i += 1
    end
    r = (r*31+t)%65521
    k += 1
  end
  return r
end

def e_polynomial(n)
  a = Array.new(n,0)
  x = 1
  i = 0
  while i < n
    x = (x*251+17)%65521
    a[i] = x%257
    i += 1
  end
  r = 0
  k = 1
  while k < 17
    t = 0
    i = 0
    while i < n
      t = (t*k+a[i])%65521
      i += 1
    end
    r = (r*31+t)%65521
    k += 1
  end
  return r
end

def e_rolling_hash(n)
  a = Array.new(n,0)
  x = 1
  i = 0
  while i < n
    x = (x*251+17)%65521
    a[i] = x%257
    i += 1
  end
  p = 1
  i = 0
  while i < 7
    p = p*31%65521
    i += 1
  end
  h = 0
  i = 0
  while i < 8
    h = (h*31+a[i])%65521
    i += 1
  end
  r = h
  i = 8
  while i < n
    h = ((h-a[i-8]*p)%65521+65521)%65521
    h = (h*31+a[i])%65521
    r = (r+h)%65521
    i += 1
  end
  return r
end

def e_substring_naive(n)
  a = Array.new(n,0)
  i = 0
  while i < n
    a[i] = (i*73)%17
    i += 1
  end
  b = Array.new(8,0)
  i = 0
  while i < 8
    b[i] = (i*73)%17
    i += 1
  end
  r = 0
  i = 0
  while i < n-7
    j = 0
    while j < 8 && a[i+j] == b[j]
      j = j+1
    end
    if j == 8
      r = r+1
    end
    i += 1
  end
  return r
end

def e_kmp(n)
  a = Array.new(n,0)
  b = Array.new(8,0)
  pi = Array.new(8,0)
  i = 0
  while i < n
    a[i] = (i*73)%17
    i += 1
  end
  i = 0
  while i < 8
    b[i] = (i*73)%17
    i += 1
  end
  j = 0
  i = 1
  while i < 8
    while j > 0 && b[i] != b[j]
      j = pi[j-1]
    end
    if b[i] == b[j]
      j = j+1
    end
    pi[i] = j
    i += 1
  end
  j = 0
  r = 0
  i = 0
  while i < n
    while j > 0 && a[i] != b[j]
      j = pi[j-1]
    end
    if a[i] == b[j]
      j = j+1
    end
    if j == 8
      r = r+1
      j = pi[j-1]
    end
    i += 1
  end
  return r
end

def e_edit_distance(n)
  a = Array.new(n,0)
  b = Array.new(n,0)
  d = Array.new((n+1)*(n+1),0)
  i = 0
  while i < n
    a[i] = (i*73+1)%17
    b[i] = (i*97+3)%17
    i += 1
  end
  i = 0
  while i < n+1
    d[i*(n+1)] = i
    d[i] = i
    i += 1
  end
  i = 1
  while i < n+1
    j = 1
    while j < n+1
      t = d[(i-1)*(n+1)+j-1]
      if a[i-1] != b[j-1]
        t = t+1
      end
      u = d[(i-1)*(n+1)+j]+1
      if u < t
        t = u
      end
      u = d[i*(n+1)+j-1]+1
      if u < t
        t = u
      end
      d[i*(n+1)+j] = t
      j += 1
    end
    i += 1
  end
  return d[(n+1)*(n+1)-1]
end

def e_lcs(n)
  a = Array.new(n,0)
  b = Array.new(n,0)
  d = Array.new((n+1)*(n+1),0)
  i = 0
  while i < n
    a[i] = (i*73+1)%17
    b[i] = (i*97+3)%17
    i += 1
  end
  i = 1
  while i < n+1
    j = 1
    while j < n+1
      t = d[(i-1)*(n+1)+j]
      u = d[i*(n+1)+j-1]
      if u > t
        t = u
      end
      if a[i-1] == b[j-1]
        t = d[(i-1)*(n+1)+j-1]+1
      end
      d[i*(n+1)+j] = t
      j += 1
    end
    i += 1
  end
  return d[(n+1)*(n+1)-1]
end

def e_bfs(n)
  seen = Array.new(n,0)
  q = Array.new(n,0)
  head = 0
  tail = 1
  q[0] = 0
  seen[0] = 1
  r = 0
  while head < tail
    u = q[head]
    head = head+1
    r = (r*31+u)%65521
    k = 0
    while k < 3
      v = (u*3+k+1)%n
      if seen[v] == 0
        seen[v] = 1
        q[tail] = v
        tail = tail+1
      end
      k += 1
    end
  end
  return r
end

def e_dfs(n)
  seen = Array.new(n,0)
  q = Array.new(n,0)
  tail = 1
  q[0] = 0
  seen[0] = 1
  r = 0
  while tail > 0
    tail = tail-1
    u = q[tail]
    r = (r*31+u)%65521
    k = 0
    while k < 3
      v = (u*3+k+1)%n
      if seen[v] == 0
        seen[v] = 1
        q[tail] = v
        tail = tail+1
      end
      k += 1
    end
  end
  return r
end

def e_union_find(n)
  p = Array.new(n,0)
  i = 0
  while i < n
    p[i] = i
    i += 1
  end
  r = n
  i = 0
  while i < n
    a = i
    b = (i*73+19)%n
    while p[a] != a
      p[a] = p[p[a]]
      a = p[a]
    end
    while p[b] != b
      p[b] = p[p[b]]
      b = p[b]
    end
    if a != b
      p[b] = a
      r = r-1
    end
    i += 1
  end
  return r
end

def e_dijkstra(n)
  d = Array.new(n,0)
  seen = Array.new(n,0)
  i = 0
  while i < n
    d[i] = 1000000
    i += 1
  end
  d[0] = 0
  i = 0
  while i < n
    u = 0
    best = 1000001
    j = 0
    while j < n
      if seen[j] == 0 && d[j] < best
        best = d[j]
        u = j
      end
      j += 1
    end
    seen[u] = 1
    v = 0
    while v < n
      t = d[u]+(u*73+v*97)%31+1
      if t < d[v]
        d[v] = t
      end
      v += 1
    end
    i += 1
  end
  r = 0
  i = 0
  while i < n
    r = (r*31+d[i])%65521
    i += 1
  end
  return r
end

def e_floyd_warshall(n)
  d = Array.new(n*n,0)
  i = 0
  while i < n
    j = 0
    while j < n
      if i != j
        d[i*n+j] = (i*73+j*97)%31+1
      end
      j += 1
    end
    i += 1
  end
  k = 0
  while k < n
    i = 0
    while i < n
      j = 0
      while j < n
        t = d[i*n+k]+d[k*n+j]
        if t < d[i*n+j]
          d[i*n+j] = t
        end
        j += 1
      end
      i += 1
    end
    k += 1
  end
  r = 0
  i = 0
  while i < n*n
    r = (r*31+d[i])%65521
    i += 1
  end
  return r
end

def e_knapsack(n)
  d = Array.new(n+1,0)
  i = 1
  while i < n+1
    w = i%31+1
    v = (i*73)%101+1
    j = n
    while j >= w
      t = d[j-w]+v
      if t > d[j]
        d[j] = t
      end
      j = j-1
    end
    i += 1
  end
  return d[n]
end

def e_coin_change(n)
  d = Array.new(n+1,0)
  d[0] = 1
  k = 1
  while k < 6
    c = k*k
    i = c
    while i < n+1
      d[i] = (d[i]+d[i-c])%65521
      i += 1
    end
    k += 1
  end
  return d[n]
end

def e_grid_paths(n)
  d = Array.new(n,0)
  d[0] = 1
  i = 0
  while i < n
    j = 1
    while j < n
      d[j] = (d[j]+d[j-1])%65521
      j += 1
    end
    i += 1
  end
  return d[n-1]
end

def e_stack(n)
  a = Array.new(n,0)
  top = 0
  i = 0
  while i < n
    a[top] = (i*73+19)%257
    top = top+1
    i += 1
  end
  r = 0
  while top > 0
    top = top-1
    r = (r*31+a[top])%65521
  end
  return r
end

def e_queue(n)
  a = Array.new(n,0)
  head = 0
  tail = 0
  r = 0
  i = 0
  while i < n
    a[tail] = (i*73+19)%257
    tail = tail+1
    if i%2 == 1
      r = (r*31+a[head])%65521
      head = head+1
    end
    i += 1
  end
  while head < tail
    r = (r*31+a[head])%65521
    head = head+1
  end
  return r
end

def e_bitset(n)
  a = Array.new(divi(n+7,8),0)
  i = 0
  while i < n
    j = (i*73+19)%n
    p = 1
    k = 0
    while k < j%8
      p = p*2
      k += 1
    end
    b = divi(j,8)
    if divi(a[b],p)%2 == 0
      a[b] = a[b]+p
    end
    i += 1
  end
  r = 0
  i = 0
  while i < n
    p = 1
    k = 0
    while k < i%8
      p = p*2
      k += 1
    end
    r = r+divi(a[divi(i,8)],p)%2
    i += 1
  end
  return r
end

def e_rle(n)
  a = Array.new(n,0)
  i = 0
  while i < n
    a[i] = divi(i,7)%13
    i += 1
  end
  r = 0
  i = 0
  while i < n
    j = i+1
    while j < n && a[i] == a[j]
      j = j+1
    end
    r = (r*31+a[i])%65521
    r = (r*31+j-i)%65521
    i = j
  end
  return r
end

def e_adler32(n)
  a = 1
  b = 0
  i = 0
  while i < n
    a = (a+(i*73+19)%256)%65521
    b = (b+a)%65521
    i += 1
  end
  return (a*31+b)%65521
end

def e_max_subarray(n)
  best = 0
  cur = 0
  i = 0
  while i < n
    x = (i*73+19)%257-128
    cur = cur+x
    if cur < 0
      cur = 0
    end
    if cur > best
      best = cur
    end
    i += 1
  end
  return best
end

def e_sliding_window(n)
  a = Array.new(n,0)
  x = 1
  i = 0
  while i < n
    x = (x*251+17)%65521
    a[i] = x%257
    i += 1
  end
  t = 0
  i = 0
  while i < 16
    t = t+a[i]
    i += 1
  end
  best = t
  i = 16
  while i < n
    t = t+a[i]-a[i-16]
    if t > best
      best = t
    end
    i += 1
  end
  return best
end

case ARGV[0]
when "startup" then puts e_startup(Integer(ARGV[1]))
when "integer" then puts e_integer(Integer(ARGV[1]))
when "gcd" then puts e_gcd(Integer(ARGV[1]))
when "sieve" then puts e_sieve(Integer(ARGV[1]))
when "fibonacci" then puts e_fibonacci(Integer(ARGV[1]))
when "modpow" then puts e_modpow(Integer(ARGV[1]))
when "collatz" then puts e_collatz(Integer(ARGV[1]))
when "popcount" then puts e_popcount(Integer(ARGV[1]))
when "digit_sum" then puts e_digit_sum(Integer(ARGV[1]))
when "reverse_digits" then puts e_reverse_digits(Integer(ARGV[1]))
when "trial_primes" then puts e_trial_primes(Integer(ARGV[1]))
when "divisor_count" then puts e_divisor_count(Integer(ARGV[1]))
when "prefix_sum" then puts e_prefix_sum(Integer(ARGV[1]))
when "histogram" then puts e_histogram(Integer(ARGV[1]))
when "linear_search" then puts e_linear_search(Integer(ARGV[1]))
when "binary_search" then puts e_binary_search(Integer(ARGV[1]))
when "lower_bound" then puts e_lower_bound(Integer(ARGV[1]))
when "bubble_sort" then puts e_bubble_sort(Integer(ARGV[1]))
when "insertion_sort" then puts e_insertion_sort(Integer(ARGV[1]))
when "selection_sort" then puts e_selection_sort(Integer(ARGV[1]))
when "shell_sort" then puts e_shell_sort(Integer(ARGV[1]))
when "counting_sort" then puts e_counting_sort(Integer(ARGV[1]))
when "radix_sort" then puts e_radix_sort(Integer(ARGV[1]))
when "merge_sort" then puts e_merge_sort(Integer(ARGV[1]))
when "heap_sort" then puts e_heap_sort(Integer(ARGV[1]))
when "quick_sort" then puts e_quick_sort(Integer(ARGV[1]))
when "matrix_mul" then puts e_matrix_mul(Integer(ARGV[1]))
when "transpose" then puts e_transpose(Integer(ARGV[1]))
when "dot_product" then puts e_dot_product(Integer(ARGV[1]))
when "convolution" then puts e_convolution(Integer(ARGV[1]))
when "polynomial" then puts e_polynomial(Integer(ARGV[1]))
when "rolling_hash" then puts e_rolling_hash(Integer(ARGV[1]))
when "substring_naive" then puts e_substring_naive(Integer(ARGV[1]))
when "kmp" then puts e_kmp(Integer(ARGV[1]))
when "edit_distance" then puts e_edit_distance(Integer(ARGV[1]))
when "lcs" then puts e_lcs(Integer(ARGV[1]))
when "bfs" then puts e_bfs(Integer(ARGV[1]))
when "dfs" then puts e_dfs(Integer(ARGV[1]))
when "union_find" then puts e_union_find(Integer(ARGV[1]))
when "dijkstra" then puts e_dijkstra(Integer(ARGV[1]))
when "floyd_warshall" then puts e_floyd_warshall(Integer(ARGV[1]))
when "knapsack" then puts e_knapsack(Integer(ARGV[1]))
when "coin_change" then puts e_coin_change(Integer(ARGV[1]))
when "grid_paths" then puts e_grid_paths(Integer(ARGV[1]))
when "stack" then puts e_stack(Integer(ARGV[1]))
when "queue" then puts e_queue(Integer(ARGV[1]))
when "bitset" then puts e_bitset(Integer(ARGV[1]))
when "rle" then puts e_rle(Integer(ARGV[1]))
when "adler32" then puts e_adler32(Integer(ARGV[1]))
when "max_subarray" then puts e_max_subarray(Integer(ARGV[1]))
when "sliding_window" then puts e_sliding_window(Integer(ARGV[1]))
else abort "event"
end
