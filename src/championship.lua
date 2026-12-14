local function divi(a,b) return a//b end
local function e_startup(n)
  return 42
end

local function e_integer(n)
  local r = 1
  for i=0,(n)-1 do
    r = (r*251+17)%65521
  end
  return r
end

local function e_gcd(n)
  local r = 0
  for i=1,(n+1)-1 do
    local a = (i*73)%65521+1
    local b = (i*97)%65521+1
    while b ~= 0 do
      local t = a%b
      a = b
      b = t
    end
    r = r+a
  end
  return r
end

local function e_sieve(n)
  local m = {}; for z=0,(n+1)-1 do m[z]=0 end
  local p = 2
  while p*p <= n do
    if m[p] == 0 then
      local j = p*p
      while j <= n do
        m[j] = 1
        j = j+p
      end
    end
    p = p+1
  end
  local r = 0
  for i=2,(n+1)-1 do
    if m[i] == 0 then
      r = r+1
    end
  end
  return r
end

local function e_fibonacci(n)
  local a = 0
  local b = 1
  for i=0,(n)-1 do
    local t = (a+b)%65521
    a = b
    b = t
  end
  return a
end

local function e_modpow(n)
  local r = 0
  for i=1,(n+1)-1 do
    local a = i%127+1
    local b = i
    local t = 1
    while b > 0 do
      if b%2 == 1 then
        t = (t*a)%32749
      end
      a = (a*a)%32749
      b = divi(b,2)
    end
    r = (r+t)%65521
  end
  return r
end

local function e_collatz(n)
  local r = 0
  for i=1,(n+1)-1 do
    local x = i
    while x > 1 do
      if x%2 == 0 then
        x = divi(x,2)
      else
        x = 3*x+1
      end
      r = r+1
    end
  end
  return r
end

local function e_popcount(n)
  local r = 0
  for i=0,(n)-1 do
    local x = i
    while x > 0 do
      r = r+x%2
      x = divi(x,2)
    end
  end
  return r
end

local function e_digit_sum(n)
  local r = 0
  for i=0,(n)-1 do
    local x = i
    while x > 0 do
      r = r+x%10
      x = divi(x,10)
    end
  end
  return r
end

local function e_reverse_digits(n)
  local r = 0
  for i=0,(n)-1 do
    local x = i
    local t = 0
    while x > 0 do
      t = t*10+x%10
      x = divi(x,10)
    end
    r = (r+t)%65521
  end
  return r
end

local function e_trial_primes(n)
  local r = 0
  for i=2,(n+1)-1 do
    local p = 2
    while p*p <= i and i%p ~= 0 do
      p = p+1
    end
    if p*p > i then
      r = r+1
    end
  end
  return r
end

local function e_divisor_count(n)
  local r = 0
  for i=1,(n+1)-1 do
    local d = 1
    while d*d <= i do
      if i%d == 0 then
        r = r+1
        if d*d ~= i then
          r = r+1
        end
      end
      d = d+1
    end
  end
  return r
end

local function e_prefix_sum(n)
  local a = {}; for z=0,(n)-1 do a[z]=0 end
  local x = 1
  for i=0,(n)-1 do
    x = (x*251+17)%65521
    a[i] = x%257
  end
  local r = 0
  for i=0,(n)-1 do
    r = (r+a[i])%65521
    a[i] = r
  end
  r = 0
  for i=0,(n)-1 do
    r = (r*31+a[i])%65521
  end
  return r
end

local function e_histogram(n)
  local a = {}; for z=0,(n)-1 do a[z]=0 end
  local x = 1
  for i=0,(n)-1 do
    x = (x*251+17)%65521
    a[i] = x%257
  end
  local h = {}; for z=0,(257)-1 do h[z]=0 end
  for i=0,(n)-1 do
    h[a[i]] = h[a[i]]+1
  end
  local r = 0
  for i=0,(257)-1 do
    r = (r*31+h[i])%65521
  end
  return r
end

local function e_linear_search(n)
  local a = {}; for z=0,(n)-1 do a[z]=0 end
  local x = 1
  for i=0,(n)-1 do
    x = (x*251+17)%65521
    a[i] = x%257
  end
  local r = 0
  for k=0,(257)-1 do
    local i = 0
    while i < n and a[i] ~= k do
      i = i+1
    end
    r = (r*31+i)%65521
  end
  return r
end

local function e_binary_search(n)
  local a = {}; for z=0,(n)-1 do a[z]=0 end
  for i=0,(n)-1 do
    a[i] = i*2
  end
  local r = 0
  for k=0,(n)-1 do
    local lo = 0
    local hi = n
    local target = (k*73)%(n*2)
    while lo < hi do
      local m = divi(lo+hi,2)
      if a[m] < target then
        lo = m+1
      else
        hi = m
      end
    end
    if lo < n and a[lo] == target then
      r = (r*31+lo+1)%65521
    else
      r = (r*31)%65521
    end
  end
  return r
end

local function e_lower_bound(n)
  local a = {}; for z=0,(n)-1 do a[z]=0 end
  for i=0,(n)-1 do
    a[i] = divi(i,4)
  end
  local r = 0
  for k=0,(n)-1 do
    local lo = 0
    local hi = n
    local target = (k*73)%(n+1)
    while lo < hi do
      local m = divi(lo+hi,2)
      if a[m] < target then
        lo = m+1
      else
        hi = m
      end
    end
    r = (r*31+lo)%65521
  end
  return r
end

local function e_bubble_sort(n)
  local a = {}; for z=0,(n)-1 do a[z]=0 end
  local x = 1
  for i=0,(n)-1 do
    x = (x*251+17)%65521
    a[i] = x%257
  end
  for i=0,(n)-1 do
    for j=1,(n-i)-1 do
      if a[j-1] > a[j] then
        local t = a[j]
        a[j] = a[j-1]
        a[j-1] = t
      end
    end
  end
  local r = 0
  for i=0,(n)-1 do
    r = (r*31+a[i])%65521
  end
  return r
end

local function e_insertion_sort(n)
  local a = {}; for z=0,(n)-1 do a[z]=0 end
  local x = 1
  for i=0,(n)-1 do
    x = (x*251+17)%65521
    a[i] = x%257
  end
  for i=1,(n)-1 do
    local t = a[i]
    local j = i
    while j > 0 and a[j-1] > t do
      a[j] = a[j-1]
      j = j-1
    end
    a[j] = t
  end
  local r = 0
  for i=0,(n)-1 do
    r = (r*31+a[i])%65521
  end
  return r
end

local function e_selection_sort(n)
  local a = {}; for z=0,(n)-1 do a[z]=0 end
  local x = 1
  for i=0,(n)-1 do
    x = (x*251+17)%65521
    a[i] = x%257
  end
  for i=0,(n)-1 do
    local p = i
    for j=i+1,(n)-1 do
      if a[j] < a[p] then
        p = j
      end
    end
    local t = a[i]
    a[i] = a[p]
    a[p] = t
  end
  local r = 0
  for i=0,(n)-1 do
    r = (r*31+a[i])%65521
  end
  return r
end

local function e_shell_sort(n)
  local a = {}; for z=0,(n)-1 do a[z]=0 end
  local x = 1
  for i=0,(n)-1 do
    x = (x*251+17)%65521
    a[i] = x%257
  end
  local gap = divi(n,2)
  while gap > 0 do
    for i=gap,(n)-1 do
      local t = a[i]
      local j = i
      while j >= gap and a[j-gap] > t do
        a[j] = a[j-gap]
        j = j-gap
      end
      a[j] = t
    end
    gap = divi(gap,2)
  end
  local r = 0
  for i=0,(n)-1 do
    r = (r*31+a[i])%65521
  end
  return r
end

local function e_counting_sort(n)
  local a = {}; for z=0,(n)-1 do a[z]=0 end
  local x = 1
  for i=0,(n)-1 do
    x = (x*251+17)%65521
    a[i] = x%257
  end
  local h = {}; for z=0,(257)-1 do h[z]=0 end
  for i=0,(n)-1 do
    h[a[i]] = h[a[i]]+1
  end
  local p = 0
  for i=0,(257)-1 do
    for j=0,(h[i])-1 do
      a[p] = i
      p = p+1
    end
  end
  local r = 0
  for i=0,(n)-1 do
    r = (r*31+a[i])%65521
  end
  return r
end

local function e_radix_sort(n)
  local a = {}; for z=0,(n)-1 do a[z]=0 end
  local x = 1
  for i=0,(n)-1 do
    x = (x*251+17)%65521
    a[i] = x%257
  end
  local b = {}; for z=0,(n)-1 do b[z]=0 end
  local h = {}; for z=0,(16)-1 do h[z]=0 end
  local base = 1
  while base <= 256 do
    for i=0,(16)-1 do
      h[i] = 0
    end
    for i=0,(n)-1 do
      local d = divi(a[i],base)%16
      h[d] = h[d]+1
    end
    local p = 0
    for i=0,(16)-1 do
      local t = h[i]
      h[i] = p
      p = p+t
    end
    for i=0,(n)-1 do
      local d = divi(a[i],base)%16
      b[h[d]] = a[i]
      h[d] = h[d]+1
    end
    for i=0,(n)-1 do
      a[i] = b[i]
    end
    base = base*16
  end
  local r = 0
  for i=0,(n)-1 do
    r = (r*31+a[i])%65521
  end
  return r
end

local function e_merge_sort(n)
  local a = {}; for z=0,(n)-1 do a[z]=0 end
  local x = 1
  for i=0,(n)-1 do
    x = (x*251+17)%65521
    a[i] = x%257
  end
  local b = {}; for z=0,(n)-1 do b[z]=0 end
  local w = 1
  while w < n do
    local lo = 0
    while lo < n do
      local mid = lo+w
      local hi = lo+2*w
      if mid > n then
        mid = n
      end
      if hi > n then
        hi = n
      end
      local i = lo
      local j = mid
      for k=lo,(hi)-1 do
        if i < mid and (j >= hi or a[i] <= a[j]) then
          b[k] = a[i]
          i = i+1
        else
          b[k] = a[j]
          j = j+1
        end
      end
      lo = hi
    end
    for k=0,(n)-1 do
      a[k] = b[k]
    end
    w = w*2
  end
  local r = 0
  for i=0,(n)-1 do
    r = (r*31+a[i])%65521
  end
  return r
end

local function e_heap_sort(n)
  local a = {}; for z=0,(n)-1 do a[z]=0 end
  local x = 1
  for i=0,(n)-1 do
    x = (x*251+17)%65521
    a[i] = x%257
  end
  local start = divi(n,2)
  local stop = n
  while stop > 1 do
    local p = 0
    if start > 0 then
      start = start-1
      p = start
    else
      stop = stop-1
      local t = a[0]
      a[0] = a[stop]
      a[stop] = t
    end
    while p*2+1 < stop do
      local c = p*2+1
      if c+1 < stop and a[c] < a[c+1] then
        c = c+1
      end
      if a[p] >= a[c] then
        p = stop
      else
        local t = a[p]
        a[p] = a[c]
        a[c] = t
        p = c
      end
    end
  end
  local r = 0
  for i=0,(n)-1 do
    r = (r*31+a[i])%65521
  end
  return r
end

local function e_quick_sort(n)
  local a = {}; for z=0,(n)-1 do a[z]=0 end
  local x = 1
  for i=0,(n)-1 do
    x = (x*251+17)%65521
    a[i] = x%257
  end
  local ls = {}; for z=0,(n)-1 do ls[z]=0 end
  local hs = {}; for z=0,(n)-1 do hs[z]=0 end
  local top = 1
  ls[0] = 0
  hs[0] = n-1
  while top > 0 do
    top = top-1
    local lo = ls[top]
    local hi = hs[top]
    local pivot = a[hi]
    local p = lo
    for i=lo,(hi)-1 do
      if a[i] < pivot then
        local t = a[i]
        a[i] = a[p]
        a[p] = t
        p = p+1
      end
    end
    local t = a[p]
    a[p] = a[hi]
    a[hi] = t
    if lo < p-1 then
      ls[top] = lo
      hs[top] = p-1
      top = top+1
    end
    if p+1 < hi then
      ls[top] = p+1
      hs[top] = hi
      top = top+1
    end
  end
  local r = 0
  for i=0,(n)-1 do
    r = (r*31+a[i])%65521
  end
  return r
end

local function e_matrix_mul(n)
  local a = {}; for z=0,(n*n)-1 do a[z]=0 end
  local b = {}; for z=0,(n*n)-1 do b[z]=0 end
  local c = {}; for z=0,(n*n)-1 do c[z]=0 end
  for i=0,(n*n)-1 do
    a[i] = (i*73+1)%31
    b[i] = (i*97+3)%31
  end
  for i=0,(n)-1 do
    for j=0,(n)-1 do
      local t = 0
      for k=0,(n)-1 do
        t = t+a[i*n+k]*b[k*n+j]
      end
      c[i*n+j] = t
    end
  end
  local r = 0
  for i=0,(n*n)-1 do
    r = (r*31+c[i])%65521
  end
  return r
end

local function e_transpose(n)
  local a = {}; for z=0,(n*n)-1 do a[z]=0 end
  local b = {}; for z=0,(n*n)-1 do b[z]=0 end
  for i=0,(n*n)-1 do
    a[i] = (i*73+1)%257
  end
  for i=0,(n)-1 do
    for j=0,(n)-1 do
      b[j*n+i] = a[i*n+j]
    end
  end
  local r = 0
  for i=0,(n*n)-1 do
    r = (r*31+b[i])%65521
  end
  return r
end

local function e_dot_product(n)
  local a = {}; for z=0,(n)-1 do a[z]=0 end
  local x = 1
  for i=0,(n)-1 do
    x = (x*251+17)%65521
    a[i] = x%257
  end
  local r = 0
  for i=0,(n)-1 do
    r = (r+a[i]*((i*97+3)%257))%65521
  end
  return r
end

local function e_convolution(n)
  local a = {}; for z=0,(n)-1 do a[z]=0 end
  local x = 1
  for i=0,(n)-1 do
    x = (x*251+17)%65521
    a[i] = x%257
  end
  local b = {}; for z=0,(n)-1 do b[z]=0 end
  for i=0,(n)-1 do
    b[i] = (i*97+3)%31
  end
  local r = 0
  for k=0,(n)-1 do
    local t = 0
    for i=0,(k+1)-1 do
      t = t+a[i]*b[k-i]
    end
    r = (r*31+t)%65521
  end
  return r
end

local function e_polynomial(n)
  local a = {}; for z=0,(n)-1 do a[z]=0 end
  local x = 1
  for i=0,(n)-1 do
    x = (x*251+17)%65521
    a[i] = x%257
  end
  local r = 0
  for k=1,(17)-1 do
    local t = 0
    for i=0,(n)-1 do
      t = (t*k+a[i])%65521
    end
    r = (r*31+t)%65521
  end
  return r
end

local function e_rolling_hash(n)
  local a = {}; for z=0,(n)-1 do a[z]=0 end
  local x = 1
  for i=0,(n)-1 do
    x = (x*251+17)%65521
    a[i] = x%257
  end
  local p = 1
  for i=0,(7)-1 do
    p = p*31%65521
  end
  local h = 0
  for i=0,(8)-1 do
    h = (h*31+a[i])%65521
  end
  local r = h
  for i=8,(n)-1 do
    h = ((h-a[i-8]*p)%65521+65521)%65521
    h = (h*31+a[i])%65521
    r = (r+h)%65521
  end
  return r
end

local function e_substring_naive(n)
  local a = {}; for z=0,(n)-1 do a[z]=0 end
  for i=0,(n)-1 do
    a[i] = (i*73)%17
  end
  local b = {}; for z=0,(8)-1 do b[z]=0 end
  for i=0,(8)-1 do
    b[i] = (i*73)%17
  end
  local r = 0
  for i=0,(n-7)-1 do
    local j = 0
    while j < 8 and a[i+j] == b[j] do
      j = j+1
    end
    if j == 8 then
      r = r+1
    end
  end
  return r
end

local function e_kmp(n)
  local a = {}; for z=0,(n)-1 do a[z]=0 end
  local b = {}; for z=0,(8)-1 do b[z]=0 end
  local pi = {}; for z=0,(8)-1 do pi[z]=0 end
  for i=0,(n)-1 do
    a[i] = (i*73)%17
  end
  for i=0,(8)-1 do
    b[i] = (i*73)%17
  end
  local j = 0
  for i=1,(8)-1 do
    while j > 0 and b[i] ~= b[j] do
      j = pi[j-1]
    end
    if b[i] == b[j] then
      j = j+1
    end
    pi[i] = j
  end
  j = 0
  local r = 0
  for i=0,(n)-1 do
    while j > 0 and a[i] ~= b[j] do
      j = pi[j-1]
    end
    if a[i] == b[j] then
      j = j+1
    end
    if j == 8 then
      r = r+1
      j = pi[j-1]
    end
  end
  return r
end

local function e_edit_distance(n)
  local a = {}; for z=0,(n)-1 do a[z]=0 end
  local b = {}; for z=0,(n)-1 do b[z]=0 end
  local d = {}; for z=0,((n+1)*(n+1))-1 do d[z]=0 end
  for i=0,(n)-1 do
    a[i] = (i*73+1)%17
    b[i] = (i*97+3)%17
  end
  for i=0,(n+1)-1 do
    d[i*(n+1)] = i
    d[i] = i
  end
  for i=1,(n+1)-1 do
    for j=1,(n+1)-1 do
      local t = d[(i-1)*(n+1)+j-1]
      if a[i-1] ~= b[j-1] then
        t = t+1
      end
      local u = d[(i-1)*(n+1)+j]+1
      if u < t then
        t = u
      end
      u = d[i*(n+1)+j-1]+1
      if u < t then
        t = u
      end
      d[i*(n+1)+j] = t
    end
  end
  return d[(n+1)*(n+1)-1]
end

local function e_lcs(n)
  local a = {}; for z=0,(n)-1 do a[z]=0 end
  local b = {}; for z=0,(n)-1 do b[z]=0 end
  local d = {}; for z=0,((n+1)*(n+1))-1 do d[z]=0 end
  for i=0,(n)-1 do
    a[i] = (i*73+1)%17
    b[i] = (i*97+3)%17
  end
  for i=1,(n+1)-1 do
    for j=1,(n+1)-1 do
      local t = d[(i-1)*(n+1)+j]
      local u = d[i*(n+1)+j-1]
      if u > t then
        t = u
      end
      if a[i-1] == b[j-1] then
        t = d[(i-1)*(n+1)+j-1]+1
      end
      d[i*(n+1)+j] = t
    end
  end
  return d[(n+1)*(n+1)-1]
end

local function e_bfs(n)
  local seen = {}; for z=0,(n)-1 do seen[z]=0 end
  local q = {}; for z=0,(n)-1 do q[z]=0 end
  local head = 0
  local tail = 1
  q[0] = 0
  seen[0] = 1
  local r = 0
  while head < tail do
    local u = q[head]
    head = head+1
    r = (r*31+u)%65521
    for k=0,(3)-1 do
      local v = (u*3+k+1)%n
      if seen[v] == 0 then
        seen[v] = 1
        q[tail] = v
        tail = tail+1
      end
    end
  end
  return r
end

local function e_dfs(n)
  local seen = {}; for z=0,(n)-1 do seen[z]=0 end
  local q = {}; for z=0,(n)-1 do q[z]=0 end
  local tail = 1
  q[0] = 0
  seen[0] = 1
  local r = 0
  while tail > 0 do
    tail = tail-1
    local u = q[tail]
    r = (r*31+u)%65521
    for k=0,(3)-1 do
      local v = (u*3+k+1)%n
      if seen[v] == 0 then
        seen[v] = 1
        q[tail] = v
        tail = tail+1
      end
    end
  end
  return r
end

local function e_union_find(n)
  local p = {}; for z=0,(n)-1 do p[z]=0 end
  for i=0,(n)-1 do
    p[i] = i
  end
  local r = n
  for i=0,(n)-1 do
    local a = i
    local b = (i*73+19)%n
    while p[a] ~= a do
      p[a] = p[p[a]]
      a = p[a]
    end
    while p[b] ~= b do
      p[b] = p[p[b]]
      b = p[b]
    end
    if a ~= b then
      p[b] = a
      r = r-1
    end
  end
  return r
end

local function e_dijkstra(n)
  local d = {}; for z=0,(n)-1 do d[z]=0 end
  local seen = {}; for z=0,(n)-1 do seen[z]=0 end
  for i=0,(n)-1 do
    d[i] = 1000000
  end
  d[0] = 0
  for i=0,(n)-1 do
    local u = 0
    local best = 1000001
    for j=0,(n)-1 do
      if seen[j] == 0 and d[j] < best then
        best = d[j]
        u = j
      end
    end
    seen[u] = 1
    for v=0,(n)-1 do
      local t = d[u]+(u*73+v*97)%31+1
      if t < d[v] then
        d[v] = t
      end
    end
  end
  local r = 0
  for i=0,(n)-1 do
    r = (r*31+d[i])%65521
  end
  return r
end

local function e_floyd_warshall(n)
  local d = {}; for z=0,(n*n)-1 do d[z]=0 end
  for i=0,(n)-1 do
    for j=0,(n)-1 do
      if i ~= j then
        d[i*n+j] = (i*73+j*97)%31+1
      end
    end
  end
  for k=0,(n)-1 do
    for i=0,(n)-1 do
      for j=0,(n)-1 do
        local t = d[i*n+k]+d[k*n+j]
        if t < d[i*n+j] then
          d[i*n+j] = t
        end
      end
    end
  end
  local r = 0
  for i=0,(n*n)-1 do
    r = (r*31+d[i])%65521
  end
  return r
end

local function e_knapsack(n)
  local d = {}; for z=0,(n+1)-1 do d[z]=0 end
  for i=1,(n+1)-1 do
    local w = i%31+1
    local v = (i*73)%101+1
    local j = n
    while j >= w do
      local t = d[j-w]+v
      if t > d[j] then
        d[j] = t
      end
      j = j-1
    end
  end
  return d[n]
end

local function e_coin_change(n)
  local d = {}; for z=0,(n+1)-1 do d[z]=0 end
  d[0] = 1
  for k=1,(6)-1 do
    local c = k*k
    for i=c,(n+1)-1 do
      d[i] = (d[i]+d[i-c])%65521
    end
  end
  return d[n]
end

local function e_grid_paths(n)
  local d = {}; for z=0,(n)-1 do d[z]=0 end
  d[0] = 1
  for i=0,(n)-1 do
    for j=1,(n)-1 do
      d[j] = (d[j]+d[j-1])%65521
    end
  end
  return d[n-1]
end

local function e_stack(n)
  local a = {}; for z=0,(n)-1 do a[z]=0 end
  local top = 0
  for i=0,(n)-1 do
    a[top] = (i*73+19)%257
    top = top+1
  end
  local r = 0
  while top > 0 do
    top = top-1
    r = (r*31+a[top])%65521
  end
  return r
end

local function e_queue(n)
  local a = {}; for z=0,(n)-1 do a[z]=0 end
  local head = 0
  local tail = 0
  local r = 0
  for i=0,(n)-1 do
    a[tail] = (i*73+19)%257
    tail = tail+1
    if i%2 == 1 then
      r = (r*31+a[head])%65521
      head = head+1
    end
  end
  while head < tail do
    r = (r*31+a[head])%65521
    head = head+1
  end
  return r
end

local function e_bitset(n)
  local a = {}; for z=0,(divi(n+7,8))-1 do a[z]=0 end
  for i=0,(n)-1 do
    local j = (i*73+19)%n
    local p = 1
    for k=0,(j%8)-1 do
      p = p*2
    end
    local b = divi(j,8)
    if divi(a[b],p)%2 == 0 then
      a[b] = a[b]+p
    end
  end
  local r = 0
  for i=0,(n)-1 do
    local p = 1
    for k=0,(i%8)-1 do
      p = p*2
    end
    r = r+divi(a[divi(i,8)],p)%2
  end
  return r
end

local function e_rle(n)
  local a = {}; for z=0,(n)-1 do a[z]=0 end
  for i=0,(n)-1 do
    a[i] = divi(i,7)%13
  end
  local r = 0
  local i = 0
  while i < n do
    local j = i+1
    while j < n and a[i] == a[j] do
      j = j+1
    end
    r = (r*31+a[i])%65521
    r = (r*31+j-i)%65521
    i = j
  end
  return r
end

local function e_adler32(n)
  local a = 1
  local b = 0
  for i=0,(n)-1 do
    a = (a+(i*73+19)%256)%65521
    b = (b+a)%65521
  end
  return (a*31+b)%65521
end

local function e_max_subarray(n)
  local best = 0
  local cur = 0
  for i=0,(n)-1 do
    local x = (i*73+19)%257-128
    cur = cur+x
    if cur < 0 then
      cur = 0
    end
    if cur > best then
      best = cur
    end
  end
  return best
end

local function e_sliding_window(n)
  local a = {}; for z=0,(n)-1 do a[z]=0 end
  local x = 1
  for i=0,(n)-1 do
    x = (x*251+17)%65521
    a[i] = x%257
  end
  local t = 0
  for i=0,(16)-1 do
    t = t+a[i]
  end
  local best = t
  for i=16,(n)-1 do
    t = t+a[i]-a[i-16]
    if t > best then
      best = t
    end
  end
  return best
end

local events = {
["startup"]=e_startup,
["integer"]=e_integer,
["gcd"]=e_gcd,
["sieve"]=e_sieve,
["fibonacci"]=e_fibonacci,
["modpow"]=e_modpow,
["collatz"]=e_collatz,
["popcount"]=e_popcount,
["digit_sum"]=e_digit_sum,
["reverse_digits"]=e_reverse_digits,
["trial_primes"]=e_trial_primes,
["divisor_count"]=e_divisor_count,
["prefix_sum"]=e_prefix_sum,
["histogram"]=e_histogram,
["linear_search"]=e_linear_search,
["binary_search"]=e_binary_search,
["lower_bound"]=e_lower_bound,
["bubble_sort"]=e_bubble_sort,
["insertion_sort"]=e_insertion_sort,
["selection_sort"]=e_selection_sort,
["shell_sort"]=e_shell_sort,
["counting_sort"]=e_counting_sort,
["radix_sort"]=e_radix_sort,
["merge_sort"]=e_merge_sort,
["heap_sort"]=e_heap_sort,
["quick_sort"]=e_quick_sort,
["matrix_mul"]=e_matrix_mul,
["transpose"]=e_transpose,
["dot_product"]=e_dot_product,
["convolution"]=e_convolution,
["polynomial"]=e_polynomial,
["rolling_hash"]=e_rolling_hash,
["substring_naive"]=e_substring_naive,
["kmp"]=e_kmp,
["edit_distance"]=e_edit_distance,
["lcs"]=e_lcs,
["bfs"]=e_bfs,
["dfs"]=e_dfs,
["union_find"]=e_union_find,
["dijkstra"]=e_dijkstra,
["floyd_warshall"]=e_floyd_warshall,
["knapsack"]=e_knapsack,
["coin_change"]=e_coin_change,
["grid_paths"]=e_grid_paths,
["stack"]=e_stack,
["queue"]=e_queue,
["bitset"]=e_bitset,
["rle"]=e_rle,
["adler32"]=e_adler32,
["max_subarray"]=e_max_subarray,
["sliding_window"]=e_sliding_window,
}; print(events[arg[1]](tonumber(arg[2])))
