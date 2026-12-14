from array import array
import sys
def divi(a,b): return a//b
def e_startup(n):
  return 42

def e_integer(n):
  r = 1
  for i in range(0,n):
    r = (r*251+17)%65521
  return r

def e_gcd(n):
  r = 0
  for i in range(1,n+1):
    a = (i*73)%65521+1
    b = (i*97)%65521+1
    while b != 0:
      t = a%b
      a = b
      b = t
    r = r+a
  return r

def e_sieve(n):
  m = array('B',[0])*(n+1)
  p = 2
  while p*p <= n:
    if m[p] == 0:
      j = p*p
      while j <= n:
        m[j] = 1
        j = j+p
    p = p+1
  r = 0
  for i in range(2,n+1):
    if m[i] == 0:
      r = r+1
  return r

def e_fibonacci(n):
  a = 0
  b = 1
  for i in range(0,n):
    t = (a+b)%65521
    a = b
    b = t
  return a

def e_modpow(n):
  r = 0
  for i in range(1,n+1):
    a = i%127+1
    b = i
    t = 1
    while b > 0:
      if b%2 == 1:
        t = (t*a)%32749
      a = (a*a)%32749
      b = divi(b,2)
    r = (r+t)%65521
  return r

def e_collatz(n):
  r = 0
  for i in range(1,n+1):
    x = i
    while x > 1:
      if x%2 == 0:
        x = divi(x,2)
      else:
        x = 3*x+1
      r = r+1
  return r

def e_popcount(n):
  r = 0
  for i in range(0,n):
    x = i
    while x > 0:
      r = r+x%2
      x = divi(x,2)
  return r

def e_digit_sum(n):
  r = 0
  for i in range(0,n):
    x = i
    while x > 0:
      r = r+x%10
      x = divi(x,10)
  return r

def e_reverse_digits(n):
  r = 0
  for i in range(0,n):
    x = i
    t = 0
    while x > 0:
      t = t*10+x%10
      x = divi(x,10)
    r = (r+t)%65521
  return r

def e_trial_primes(n):
  r = 0
  for i in range(2,n+1):
    p = 2
    while p*p <= i and i%p != 0:
      p = p+1
    if p*p > i:
      r = r+1
  return r

def e_divisor_count(n):
  r = 0
  for i in range(1,n+1):
    d = 1
    while d*d <= i:
      if i%d == 0:
        r = r+1
        if d*d != i:
          r = r+1
      d = d+1
  return r

def e_prefix_sum(n):
  a = array('i',[0])*(n)
  x = 1
  for i in range(0,n):
    x = (x*251+17)%65521
    a[i] = x%257
  r = 0
  for i in range(0,n):
    r = (r+a[i])%65521
    a[i] = r
  r = 0
  for i in range(0,n):
    r = (r*31+a[i])%65521
  return r

def e_histogram(n):
  a = array('i',[0])*(n)
  x = 1
  for i in range(0,n):
    x = (x*251+17)%65521
    a[i] = x%257
  h = array('i',[0])*(257)
  for i in range(0,n):
    h[a[i]] = h[a[i]]+1
  r = 0
  for i in range(0,257):
    r = (r*31+h[i])%65521
  return r

def e_linear_search(n):
  a = array('i',[0])*(n)
  x = 1
  for i in range(0,n):
    x = (x*251+17)%65521
    a[i] = x%257
  r = 0
  for k in range(0,257):
    i = 0
    while i < n and a[i] != k:
      i = i+1
    r = (r*31+i)%65521
  return r

def e_binary_search(n):
  a = array('i',[0])*(n)
  for i in range(0,n):
    a[i] = i*2
  r = 0
  for k in range(0,n):
    lo = 0
    hi = n
    target = (k*73)%(n*2)
    while lo < hi:
      m = divi(lo+hi,2)
      if a[m] < target:
        lo = m+1
      else:
        hi = m
    if lo < n and a[lo] == target:
      r = (r*31+lo+1)%65521
    else:
      r = (r*31)%65521
  return r

def e_lower_bound(n):
  a = array('i',[0])*(n)
  for i in range(0,n):
    a[i] = divi(i,4)
  r = 0
  for k in range(0,n):
    lo = 0
    hi = n
    target = (k*73)%(n+1)
    while lo < hi:
      m = divi(lo+hi,2)
      if a[m] < target:
        lo = m+1
      else:
        hi = m
    r = (r*31+lo)%65521
  return r

def e_bubble_sort(n):
  a = array('i',[0])*(n)
  x = 1
  for i in range(0,n):
    x = (x*251+17)%65521
    a[i] = x%257
  for i in range(0,n):
    for j in range(1,n-i):
      if a[j-1] > a[j]:
        t = a[j]
        a[j] = a[j-1]
        a[j-1] = t
  r = 0
  for i in range(0,n):
    r = (r*31+a[i])%65521
  return r

def e_insertion_sort(n):
  a = array('i',[0])*(n)
  x = 1
  for i in range(0,n):
    x = (x*251+17)%65521
    a[i] = x%257
  for i in range(1,n):
    t = a[i]
    j = i
    while j > 0 and a[j-1] > t:
      a[j] = a[j-1]
      j = j-1
    a[j] = t
  r = 0
  for i in range(0,n):
    r = (r*31+a[i])%65521
  return r

def e_selection_sort(n):
  a = array('i',[0])*(n)
  x = 1
  for i in range(0,n):
    x = (x*251+17)%65521
    a[i] = x%257
  for i in range(0,n):
    p = i
    for j in range(i+1,n):
      if a[j] < a[p]:
        p = j
    t = a[i]
    a[i] = a[p]
    a[p] = t
  r = 0
  for i in range(0,n):
    r = (r*31+a[i])%65521
  return r

def e_shell_sort(n):
  a = array('i',[0])*(n)
  x = 1
  for i in range(0,n):
    x = (x*251+17)%65521
    a[i] = x%257
  gap = divi(n,2)
  while gap > 0:
    for i in range(gap,n):
      t = a[i]
      j = i
      while j >= gap and a[j-gap] > t:
        a[j] = a[j-gap]
        j = j-gap
      a[j] = t
    gap = divi(gap,2)
  r = 0
  for i in range(0,n):
    r = (r*31+a[i])%65521
  return r

def e_counting_sort(n):
  a = array('i',[0])*(n)
  x = 1
  for i in range(0,n):
    x = (x*251+17)%65521
    a[i] = x%257
  h = array('i',[0])*(257)
  for i in range(0,n):
    h[a[i]] = h[a[i]]+1
  p = 0
  for i in range(0,257):
    for j in range(0,h[i]):
      a[p] = i
      p = p+1
  r = 0
  for i in range(0,n):
    r = (r*31+a[i])%65521
  return r

def e_radix_sort(n):
  a = array('i',[0])*(n)
  x = 1
  for i in range(0,n):
    x = (x*251+17)%65521
    a[i] = x%257
  b = array('i',[0])*(n)
  h = array('i',[0])*(16)
  base = 1
  while base <= 256:
    for i in range(0,16):
      h[i] = 0
    for i in range(0,n):
      d = divi(a[i],base)%16
      h[d] = h[d]+1
    p = 0
    for i in range(0,16):
      t = h[i]
      h[i] = p
      p = p+t
    for i in range(0,n):
      d = divi(a[i],base)%16
      b[h[d]] = a[i]
      h[d] = h[d]+1
    for i in range(0,n):
      a[i] = b[i]
    base = base*16
  r = 0
  for i in range(0,n):
    r = (r*31+a[i])%65521
  return r

def e_merge_sort(n):
  a = array('i',[0])*(n)
  x = 1
  for i in range(0,n):
    x = (x*251+17)%65521
    a[i] = x%257
  b = array('i',[0])*(n)
  w = 1
  while w < n:
    lo = 0
    while lo < n:
      mid = lo+w
      hi = lo+2*w
      if mid > n:
        mid = n
      if hi > n:
        hi = n
      i = lo
      j = mid
      for k in range(lo,hi):
        if i < mid and (j >= hi or a[i] <= a[j]):
          b[k] = a[i]
          i = i+1
        else:
          b[k] = a[j]
          j = j+1
      lo = hi
    for k in range(0,n):
      a[k] = b[k]
    w = w*2
  r = 0
  for i in range(0,n):
    r = (r*31+a[i])%65521
  return r

def e_heap_sort(n):
  a = array('i',[0])*(n)
  x = 1
  for i in range(0,n):
    x = (x*251+17)%65521
    a[i] = x%257
  start = divi(n,2)
  stop = n
  while stop > 1:
    p = 0
    if start > 0:
      start = start-1
      p = start
    else:
      stop = stop-1
      t = a[0]
      a[0] = a[stop]
      a[stop] = t
    while p*2+1 < stop:
      c = p*2+1
      if c+1 < stop and a[c] < a[c+1]:
        c = c+1
      if a[p] >= a[c]:
        p = stop
      else:
        t = a[p]
        a[p] = a[c]
        a[c] = t
        p = c
  r = 0
  for i in range(0,n):
    r = (r*31+a[i])%65521
  return r

def e_quick_sort(n):
  a = array('i',[0])*(n)
  x = 1
  for i in range(0,n):
    x = (x*251+17)%65521
    a[i] = x%257
  ls = array('i',[0])*(n)
  hs = array('i',[0])*(n)
  top = 1
  ls[0] = 0
  hs[0] = n-1
  while top > 0:
    top = top-1
    lo = ls[top]
    hi = hs[top]
    pivot = a[hi]
    p = lo
    for i in range(lo,hi):
      if a[i] < pivot:
        t = a[i]
        a[i] = a[p]
        a[p] = t
        p = p+1
    t = a[p]
    a[p] = a[hi]
    a[hi] = t
    if lo < p-1:
      ls[top] = lo
      hs[top] = p-1
      top = top+1
    if p+1 < hi:
      ls[top] = p+1
      hs[top] = hi
      top = top+1
  r = 0
  for i in range(0,n):
    r = (r*31+a[i])%65521
  return r

def e_matrix_mul(n):
  a = array('i',[0])*(n*n)
  b = array('i',[0])*(n*n)
  c = array('i',[0])*(n*n)
  for i in range(0,n*n):
    a[i] = (i*73+1)%31
    b[i] = (i*97+3)%31
  for i in range(0,n):
    for j in range(0,n):
      t = 0
      for k in range(0,n):
        t = t+a[i*n+k]*b[k*n+j]
      c[i*n+j] = t
  r = 0
  for i in range(0,n*n):
    r = (r*31+c[i])%65521
  return r

def e_transpose(n):
  a = array('i',[0])*(n*n)
  b = array('i',[0])*(n*n)
  for i in range(0,n*n):
    a[i] = (i*73+1)%257
  for i in range(0,n):
    for j in range(0,n):
      b[j*n+i] = a[i*n+j]
  r = 0
  for i in range(0,n*n):
    r = (r*31+b[i])%65521
  return r

def e_dot_product(n):
  a = array('i',[0])*(n)
  x = 1
  for i in range(0,n):
    x = (x*251+17)%65521
    a[i] = x%257
  r = 0
  for i in range(0,n):
    r = (r+a[i]*((i*97+3)%257))%65521
  return r

def e_convolution(n):
  a = array('i',[0])*(n)
  x = 1
  for i in range(0,n):
    x = (x*251+17)%65521
    a[i] = x%257
  b = array('i',[0])*(n)
  for i in range(0,n):
    b[i] = (i*97+3)%31
  r = 0
  for k in range(0,n):
    t = 0
    for i in range(0,k+1):
      t = t+a[i]*b[k-i]
    r = (r*31+t)%65521
  return r

def e_polynomial(n):
  a = array('i',[0])*(n)
  x = 1
  for i in range(0,n):
    x = (x*251+17)%65521
    a[i] = x%257
  r = 0
  for k in range(1,17):
    t = 0
    for i in range(0,n):
      t = (t*k+a[i])%65521
    r = (r*31+t)%65521
  return r

def e_rolling_hash(n):
  a = array('i',[0])*(n)
  x = 1
  for i in range(0,n):
    x = (x*251+17)%65521
    a[i] = x%257
  p = 1
  for i in range(0,7):
    p = p*31%65521
  h = 0
  for i in range(0,8):
    h = (h*31+a[i])%65521
  r = h
  for i in range(8,n):
    h = ((h-a[i-8]*p)%65521+65521)%65521
    h = (h*31+a[i])%65521
    r = (r+h)%65521
  return r

def e_substring_naive(n):
  a = array('i',[0])*(n)
  for i in range(0,n):
    a[i] = (i*73)%17
  b = array('i',[0])*(8)
  for i in range(0,8):
    b[i] = (i*73)%17
  r = 0
  for i in range(0,n-7):
    j = 0
    while j < 8 and a[i+j] == b[j]:
      j = j+1
    if j == 8:
      r = r+1
  return r

def e_kmp(n):
  a = array('i',[0])*(n)
  b = array('i',[0])*(8)
  pi = array('i',[0])*(8)
  for i in range(0,n):
    a[i] = (i*73)%17
  for i in range(0,8):
    b[i] = (i*73)%17
  j = 0
  for i in range(1,8):
    while j > 0 and b[i] != b[j]:
      j = pi[j-1]
    if b[i] == b[j]:
      j = j+1
    pi[i] = j
  j = 0
  r = 0
  for i in range(0,n):
    while j > 0 and a[i] != b[j]:
      j = pi[j-1]
    if a[i] == b[j]:
      j = j+1
    if j == 8:
      r = r+1
      j = pi[j-1]
  return r

def e_edit_distance(n):
  a = array('i',[0])*(n)
  b = array('i',[0])*(n)
  d = array('i',[0])*((n+1)*(n+1))
  for i in range(0,n):
    a[i] = (i*73+1)%17
    b[i] = (i*97+3)%17
  for i in range(0,n+1):
    d[i*(n+1)] = i
    d[i] = i
  for i in range(1,n+1):
    for j in range(1,n+1):
      t = d[(i-1)*(n+1)+j-1]
      if a[i-1] != b[j-1]:
        t = t+1
      u = d[(i-1)*(n+1)+j]+1
      if u < t:
        t = u
      u = d[i*(n+1)+j-1]+1
      if u < t:
        t = u
      d[i*(n+1)+j] = t
  return d[(n+1)*(n+1)-1]

def e_lcs(n):
  a = array('i',[0])*(n)
  b = array('i',[0])*(n)
  d = array('i',[0])*((n+1)*(n+1))
  for i in range(0,n):
    a[i] = (i*73+1)%17
    b[i] = (i*97+3)%17
  for i in range(1,n+1):
    for j in range(1,n+1):
      t = d[(i-1)*(n+1)+j]
      u = d[i*(n+1)+j-1]
      if u > t:
        t = u
      if a[i-1] == b[j-1]:
        t = d[(i-1)*(n+1)+j-1]+1
      d[i*(n+1)+j] = t
  return d[(n+1)*(n+1)-1]

def e_bfs(n):
  seen = array('i',[0])*(n)
  q = array('i',[0])*(n)
  head = 0
  tail = 1
  q[0] = 0
  seen[0] = 1
  r = 0
  while head < tail:
    u = q[head]
    head = head+1
    r = (r*31+u)%65521
    for k in range(0,3):
      v = (u*3+k+1)%n
      if seen[v] == 0:
        seen[v] = 1
        q[tail] = v
        tail = tail+1
  return r

def e_dfs(n):
  seen = array('i',[0])*(n)
  q = array('i',[0])*(n)
  tail = 1
  q[0] = 0
  seen[0] = 1
  r = 0
  while tail > 0:
    tail = tail-1
    u = q[tail]
    r = (r*31+u)%65521
    for k in range(0,3):
      v = (u*3+k+1)%n
      if seen[v] == 0:
        seen[v] = 1
        q[tail] = v
        tail = tail+1
  return r

def e_union_find(n):
  p = array('i',[0])*(n)
  for i in range(0,n):
    p[i] = i
  r = n
  for i in range(0,n):
    a = i
    b = (i*73+19)%n
    while p[a] != a:
      p[a] = p[p[a]]
      a = p[a]
    while p[b] != b:
      p[b] = p[p[b]]
      b = p[b]
    if a != b:
      p[b] = a
      r = r-1
  return r

def e_dijkstra(n):
  d = array('i',[0])*(n)
  seen = array('i',[0])*(n)
  for i in range(0,n):
    d[i] = 1000000
  d[0] = 0
  for i in range(0,n):
    u = 0
    best = 1000001
    for j in range(0,n):
      if seen[j] == 0 and d[j] < best:
        best = d[j]
        u = j
    seen[u] = 1
    for v in range(0,n):
      t = d[u]+(u*73+v*97)%31+1
      if t < d[v]:
        d[v] = t
  r = 0
  for i in range(0,n):
    r = (r*31+d[i])%65521
  return r

def e_floyd_warshall(n):
  d = array('i',[0])*(n*n)
  for i in range(0,n):
    for j in range(0,n):
      if i != j:
        d[i*n+j] = (i*73+j*97)%31+1
  for k in range(0,n):
    for i in range(0,n):
      for j in range(0,n):
        t = d[i*n+k]+d[k*n+j]
        if t < d[i*n+j]:
          d[i*n+j] = t
  r = 0
  for i in range(0,n*n):
    r = (r*31+d[i])%65521
  return r

def e_knapsack(n):
  d = array('i',[0])*(n+1)
  for i in range(1,n+1):
    w = i%31+1
    v = (i*73)%101+1
    j = n
    while j >= w:
      t = d[j-w]+v
      if t > d[j]:
        d[j] = t
      j = j-1
  return d[n]

def e_coin_change(n):
  d = array('i',[0])*(n+1)
  d[0] = 1
  for k in range(1,6):
    c = k*k
    for i in range(c,n+1):
      d[i] = (d[i]+d[i-c])%65521
  return d[n]

def e_grid_paths(n):
  d = array('i',[0])*(n)
  d[0] = 1
  for i in range(0,n):
    for j in range(1,n):
      d[j] = (d[j]+d[j-1])%65521
  return d[n-1]

def e_stack(n):
  a = array('i',[0])*(n)
  top = 0
  for i in range(0,n):
    a[top] = (i*73+19)%257
    top = top+1
  r = 0
  while top > 0:
    top = top-1
    r = (r*31+a[top])%65521
  return r

def e_queue(n):
  a = array('i',[0])*(n)
  head = 0
  tail = 0
  r = 0
  for i in range(0,n):
    a[tail] = (i*73+19)%257
    tail = tail+1
    if i%2 == 1:
      r = (r*31+a[head])%65521
      head = head+1
  while head < tail:
    r = (r*31+a[head])%65521
    head = head+1
  return r

def e_bitset(n):
  a = array('i',[0])*(divi(n+7,8))
  for i in range(0,n):
    j = (i*73+19)%n
    p = 1
    for k in range(0,j%8):
      p = p*2
    b = divi(j,8)
    if divi(a[b],p)%2 == 0:
      a[b] = a[b]+p
  r = 0
  for i in range(0,n):
    p = 1
    for k in range(0,i%8):
      p = p*2
    r = r+divi(a[divi(i,8)],p)%2
  return r

def e_rle(n):
  a = array('i',[0])*(n)
  for i in range(0,n):
    a[i] = divi(i,7)%13
  r = 0
  i = 0
  while i < n:
    j = i+1
    while j < n and a[i] == a[j]:
      j = j+1
    r = (r*31+a[i])%65521
    r = (r*31+j-i)%65521
    i = j
  return r

def e_adler32(n):
  a = 1
  b = 0
  for i in range(0,n):
    a = (a+(i*73+19)%256)%65521
    b = (b+a)%65521
  return (a*31+b)%65521

def e_max_subarray(n):
  best = 0
  cur = 0
  for i in range(0,n):
    x = (i*73+19)%257-128
    cur = cur+x
    if cur < 0:
      cur = 0
    if cur > best:
      best = cur
  return best

def e_sliding_window(n):
  a = array('i',[0])*(n)
  x = 1
  for i in range(0,n):
    x = (x*251+17)%65521
    a[i] = x%257
  t = 0
  for i in range(0,16):
    t = t+a[i]
  best = t
  for i in range(16,n):
    t = t+a[i]-a[i-16]
    if t > best:
      best = t
  return best

EVENTS = {
    "startup": e_startup,
    "integer": e_integer,
    "gcd": e_gcd,
    "sieve": e_sieve,
    "fibonacci": e_fibonacci,
    "modpow": e_modpow,
    "collatz": e_collatz,
    "popcount": e_popcount,
    "digit_sum": e_digit_sum,
    "reverse_digits": e_reverse_digits,
    "trial_primes": e_trial_primes,
    "divisor_count": e_divisor_count,
    "prefix_sum": e_prefix_sum,
    "histogram": e_histogram,
    "linear_search": e_linear_search,
    "binary_search": e_binary_search,
    "lower_bound": e_lower_bound,
    "bubble_sort": e_bubble_sort,
    "insertion_sort": e_insertion_sort,
    "selection_sort": e_selection_sort,
    "shell_sort": e_shell_sort,
    "counting_sort": e_counting_sort,
    "radix_sort": e_radix_sort,
    "merge_sort": e_merge_sort,
    "heap_sort": e_heap_sort,
    "quick_sort": e_quick_sort,
    "matrix_mul": e_matrix_mul,
    "transpose": e_transpose,
    "dot_product": e_dot_product,
    "convolution": e_convolution,
    "polynomial": e_polynomial,
    "rolling_hash": e_rolling_hash,
    "substring_naive": e_substring_naive,
    "kmp": e_kmp,
    "edit_distance": e_edit_distance,
    "lcs": e_lcs,
    "bfs": e_bfs,
    "dfs": e_dfs,
    "union_find": e_union_find,
    "dijkstra": e_dijkstra,
    "floyd_warshall": e_floyd_warshall,
    "knapsack": e_knapsack,
    "coin_change": e_coin_change,
    "grid_paths": e_grid_paths,
    "stack": e_stack,
    "queue": e_queue,
    "bitset": e_bitset,
    "rle": e_rle,
    "adler32": e_adler32,
    "max_subarray": e_max_subarray,
    "sliding_window": e_sliding_window,
}
if __name__ == "__main__": print(EVENTS[sys.argv[1]](int(sys.argv[2])))
