package main
import ("fmt";"os";"strconv")
func divi(a,b int) int { return a/b }
func e_startup(n int) int {
  return 42
}

func e_integer(n int) int {
  r := 1
  for i:=0; i<n; i++ {
    r = (r*251+17)%65521
  }
  return r
}

func e_gcd(n int) int {
  r := 0
  for i:=1; i<n+1; i++ {
    a := (i*73)%65521+1
    b := (i*97)%65521+1
    while b != 0 {
      t := a%b
      a = b
      b = t
    }
    r = r+a
  }
  return r
}

func e_sieve(n int) int {
  m := make([]int,n+1)
  p := 2
  while p*p <= n {
    if m[p] == 0 {
      j := p*p
      while j <= n {
        m[j] = 1
        j = j+p
      }
    }
    p = p+1
  }
  r := 0
  for i:=2; i<n+1; i++ {
    if m[i] == 0 {
      r = r+1
    }
  }
  return r
}

func e_fibonacci(n int) int {
  a := 0
  b := 1
  for i:=0; i<n; i++ {
    t := (a+b)%65521
    a = b
    b = t
  }
  return a
}

func e_modpow(n int) int {
  r := 0
  for i:=1; i<n+1; i++ {
    a := i%127+1
    b := i
    t := 1
    while b > 0 {
      if b%2 == 1 {
        t = (t*a)%32749
      }
      a = (a*a)%32749
      b = divi(b,2)
    }
    r = (r+t)%65521
  }
  return r
}

func e_collatz(n int) int {
  r := 0
  for i:=1; i<n+1; i++ {
    x := i
    while x > 1 {
      if x%2 == 0 {
        x = divi(x,2)
      } else {
        x = 3*x+1
      }
      r = r+1
    }
  }
  return r
}

func e_popcount(n int) int {
  r := 0
  for i:=0; i<n; i++ {
    x := i
    while x > 0 {
      r = r+x%2
      x = divi(x,2)
    }
  }
  return r
}

func e_digit_sum(n int) int {
  r := 0
  for i:=0; i<n; i++ {
    x := i
    while x > 0 {
      r = r+x%10
      x = divi(x,10)
    }
  }
  return r
}

func e_reverse_digits(n int) int {
  r := 0
  for i:=0; i<n; i++ {
    x := i
    t := 0
    while x > 0 {
      t = t*10+x%10
      x = divi(x,10)
    }
    r = (r+t)%65521
  }
  return r
}

func e_trial_primes(n int) int {
  r := 0
  for i:=2; i<n+1; i++ {
    p := 2
    while p*p <= i && i%p != 0 {
      p = p+1
    }
    if p*p > i {
      r = r+1
    }
  }
  return r
}

func e_divisor_count(n int) int {
  r := 0
  for i:=1; i<n+1; i++ {
    d := 1
    while d*d <= i {
      if i%d == 0 {
        r = r+1
        if d*d != i {
          r = r+1
        }
      }
      d = d+1
    }
  }
  return r
}

func e_prefix_sum(n int) int {
  a := make([]int,n)
  x := 1
  for i:=0; i<n; i++ {
    x = (x*251+17)%65521
    a[i] = x%257
  }
  r := 0
  for i:=0; i<n; i++ {
    r = (r+a[i])%65521
    a[i] = r
  }
  r = 0
  for i:=0; i<n; i++ {
    r = (r*31+a[i])%65521
  }
  return r
}

func e_histogram(n int) int {
  a := make([]int,n)
  x := 1
  for i:=0; i<n; i++ {
    x = (x*251+17)%65521
    a[i] = x%257
  }
  h := make([]int,257)
  for i:=0; i<n; i++ {
    h[a[i]] = h[a[i]]+1
  }
  r := 0
  for i:=0; i<257; i++ {
    r = (r*31+h[i])%65521
  }
  return r
}

func e_linear_search(n int) int {
  a := make([]int,n)
  x := 1
  for i:=0; i<n; i++ {
    x = (x*251+17)%65521
    a[i] = x%257
  }
  r := 0
  for k:=0; k<257; k++ {
    i := 0
    while i < n && a[i] != k {
      i = i+1
    }
    r = (r*31+i)%65521
  }
  return r
}

func e_binary_search(n int) int {
  a := make([]int,n)
  for i:=0; i<n; i++ {
    a[i] = i*2
  }
  r := 0
  for k:=0; k<n; k++ {
    lo := 0
    hi := n
    target := (k*73)%(n*2)
    while lo < hi {
      m := divi(lo+hi,2)
      if a[m] < target {
        lo = m+1
      } else {
        hi = m
      }
    }
    if lo < n && a[lo] == target {
      r = (r*31+lo+1)%65521
    } else {
      r = (r*31)%65521
    }
  }
  return r
}

func e_lower_bound(n int) int {
  a := make([]int,n)
  for i:=0; i<n; i++ {
    a[i] = divi(i,4)
  }
  r := 0
  for k:=0; k<n; k++ {
    lo := 0
    hi := n
    target := (k*73)%(n+1)
    while lo < hi {
      m := divi(lo+hi,2)
      if a[m] < target {
        lo = m+1
      } else {
        hi = m
      }
    }
    r = (r*31+lo)%65521
  }
  return r
}

func e_bubble_sort(n int) int {
  a := make([]int,n)
  x := 1
  for i:=0; i<n; i++ {
    x = (x*251+17)%65521
    a[i] = x%257
  }
  for i:=0; i<n; i++ {
    for j:=1; j<n-i; j++ {
      if a[j-1] > a[j] {
        t := a[j]
        a[j] = a[j-1]
        a[j-1] = t
      }
    }
  }
  r := 0
  for i:=0; i<n; i++ {
    r = (r*31+a[i])%65521
  }
  return r
}

func e_insertion_sort(n int) int {
  a := make([]int,n)
  x := 1
  for i:=0; i<n; i++ {
    x = (x*251+17)%65521
    a[i] = x%257
  }
  for i:=1; i<n; i++ {
    t := a[i]
    j := i
    while j > 0 && a[j-1] > t {
      a[j] = a[j-1]
      j = j-1
    }
    a[j] = t
  }
  r := 0
  for i:=0; i<n; i++ {
    r = (r*31+a[i])%65521
  }
  return r
}

func e_selection_sort(n int) int {
  a := make([]int,n)
  x := 1
  for i:=0; i<n; i++ {
    x = (x*251+17)%65521
    a[i] = x%257
  }
  for i:=0; i<n; i++ {
    p := i
    for j:=i+1; j<n; j++ {
      if a[j] < a[p] {
        p = j
      }
    }
    t := a[i]
    a[i] = a[p]
    a[p] = t
  }
  r := 0
  for i:=0; i<n; i++ {
    r = (r*31+a[i])%65521
  }
  return r
}

func e_shell_sort(n int) int {
  a := make([]int,n)
  x := 1
  for i:=0; i<n; i++ {
    x = (x*251+17)%65521
    a[i] = x%257
  }
  gap := divi(n,2)
  while gap > 0 {
    for i:=gap; i<n; i++ {
      t := a[i]
      j := i
      while j >= gap && a[j-gap] > t {
        a[j] = a[j-gap]
        j = j-gap
      }
      a[j] = t
    }
    gap = divi(gap,2)
  }
  r := 0
  for i:=0; i<n; i++ {
    r = (r*31+a[i])%65521
  }
  return r
}

func e_counting_sort(n int) int {
  a := make([]int,n)
  x := 1
  for i:=0; i<n; i++ {
    x = (x*251+17)%65521
    a[i] = x%257
  }
  h := make([]int,257)
  for i:=0; i<n; i++ {
    h[a[i]] = h[a[i]]+1
  }
  p := 0
  for i:=0; i<257; i++ {
    for j:=0; j<h[i]; j++ {
      a[p] = i
      p = p+1
    }
  }
  r := 0
  for i:=0; i<n; i++ {
    r = (r*31+a[i])%65521
  }
  return r
}

func e_radix_sort(n int) int {
  a := make([]int,n)
  x := 1
  for i:=0; i<n; i++ {
    x = (x*251+17)%65521
    a[i] = x%257
  }
  b := make([]int,n)
  h := make([]int,16)
  base := 1
  while base <= 256 {
    for i:=0; i<16; i++ {
      h[i] = 0
    }
    for i:=0; i<n; i++ {
      d := divi(a[i],base)%16
      h[d] = h[d]+1
    }
    p := 0
    for i:=0; i<16; i++ {
      t := h[i]
      h[i] = p
      p = p+t
    }
    for i:=0; i<n; i++ {
      d := divi(a[i],base)%16
      b[h[d]] = a[i]
      h[d] = h[d]+1
    }
    for i:=0; i<n; i++ {
      a[i] = b[i]
    }
    base = base*16
  }
  r := 0
  for i:=0; i<n; i++ {
    r = (r*31+a[i])%65521
  }
  return r
}

func e_merge_sort(n int) int {
  a := make([]int,n)
  x := 1
  for i:=0; i<n; i++ {
    x = (x*251+17)%65521
    a[i] = x%257
  }
  b := make([]int,n)
  w := 1
  while w < n {
    lo := 0
    while lo < n {
      mid := lo+w
      hi := lo+2*w
      if mid > n {
        mid = n
      }
      if hi > n {
        hi = n
      }
      i := lo
      j := mid
      for k:=lo; k<hi; k++ {
        if i < mid && (j >= hi || a[i] <= a[j]) {
          b[k] = a[i]
          i = i+1
        } else {
          b[k] = a[j]
          j = j+1
        }
      }
      lo = hi
    }
    for k:=0; k<n; k++ {
      a[k] = b[k]
    }
    w = w*2
  }
  r := 0
  for i:=0; i<n; i++ {
    r = (r*31+a[i])%65521
  }
  return r
}

func e_heap_sort(n int) int {
  a := make([]int,n)
  x := 1
  for i:=0; i<n; i++ {
    x = (x*251+17)%65521
    a[i] = x%257
  }
  start := divi(n,2)
  stop := n
  while stop > 1 {
    p := 0
    if start > 0 {
      start = start-1
      p = start
    } else {
      stop = stop-1
      t := a[0]
      a[0] = a[stop]
      a[stop] = t
    }
    while p*2+1 < stop {
      c := p*2+1
      if c+1 < stop && a[c] < a[c+1] {
        c = c+1
      }
      if a[p] >= a[c] {
        p = stop
      } else {
        t := a[p]
        a[p] = a[c]
        a[c] = t
        p = c
      }
    }
  }
  r := 0
  for i:=0; i<n; i++ {
    r = (r*31+a[i])%65521
  }
  return r
}

func e_quick_sort(n int) int {
  a := make([]int,n)
  x := 1
  for i:=0; i<n; i++ {
    x = (x*251+17)%65521
    a[i] = x%257
  }
  ls := make([]int,n)
  hs := make([]int,n)
  top := 1
  ls[0] = 0
  hs[0] = n-1
  while top > 0 {
    top = top-1
    lo := ls[top]
    hi := hs[top]
    pivot := a[hi]
    p := lo
    for i:=lo; i<hi; i++ {
      if a[i] < pivot {
        t := a[i]
        a[i] = a[p]
        a[p] = t
        p = p+1
      }
    }
    t := a[p]
    a[p] = a[hi]
    a[hi] = t
    if lo < p-1 {
      ls[top] = lo
      hs[top] = p-1
      top = top+1
    }
    if p+1 < hi {
      ls[top] = p+1
      hs[top] = hi
      top = top+1
    }
  }
  r := 0
  for i:=0; i<n; i++ {
    r = (r*31+a[i])%65521
  }
  return r
}

func e_matrix_mul(n int) int {
  a := make([]int,n*n)
  b := make([]int,n*n)
  c := make([]int,n*n)
  for i:=0; i<n*n; i++ {
    a[i] = (i*73+1)%31
    b[i] = (i*97+3)%31
  }
  for i:=0; i<n; i++ {
    for j:=0; j<n; j++ {
      t := 0
      for k:=0; k<n; k++ {
        t = t+a[i*n+k]*b[k*n+j]
      }
      c[i*n+j] = t
    }
  }
  r := 0
  for i:=0; i<n*n; i++ {
    r = (r*31+c[i])%65521
  }
  return r
}

func e_transpose(n int) int {
  a := make([]int,n*n)
  b := make([]int,n*n)
  for i:=0; i<n*n; i++ {
    a[i] = (i*73+1)%257
  }
  for i:=0; i<n; i++ {
    for j:=0; j<n; j++ {
      b[j*n+i] = a[i*n+j]
    }
  }
  r := 0
  for i:=0; i<n*n; i++ {
    r = (r*31+b[i])%65521
  }
  return r
}

func e_dot_product(n int) int {
  a := make([]int,n)
  x := 1
  for i:=0; i<n; i++ {
    x = (x*251+17)%65521
    a[i] = x%257
  }
  r := 0
  for i:=0; i<n; i++ {
    r = (r+a[i]*((i*97+3)%257))%65521
  }
  return r
}

func e_convolution(n int) int {
  a := make([]int,n)
  x := 1
  for i:=0; i<n; i++ {
    x = (x*251+17)%65521
    a[i] = x%257
  }
  b := make([]int,n)
  for i:=0; i<n; i++ {
    b[i] = (i*97+3)%31
  }
  r := 0
  for k:=0; k<n; k++ {
    t := 0
    for i:=0; i<k+1; i++ {
      t = t+a[i]*b[k-i]
    }
    r = (r*31+t)%65521
  }
  return r
}

func e_polynomial(n int) int {
  a := make([]int,n)
  x := 1
  for i:=0; i<n; i++ {
    x = (x*251+17)%65521
    a[i] = x%257
  }
  r := 0
  for k:=1; k<17; k++ {
    t := 0
    for i:=0; i<n; i++ {
      t = (t*k+a[i])%65521
    }
    r = (r*31+t)%65521
  }
  return r
}

func e_rolling_hash(n int) int {
  a := make([]int,n)
  x := 1
  for i:=0; i<n; i++ {
    x = (x*251+17)%65521
    a[i] = x%257
  }
  p := 1
  for i:=0; i<7; i++ {
    p = p*31%65521
  }
  h := 0
  for i:=0; i<8; i++ {
    h = (h*31+a[i])%65521
  }
  r := h
  for i:=8; i<n; i++ {
    h = ((h-a[i-8]*p)%65521+65521)%65521
    h = (h*31+a[i])%65521
    r = (r+h)%65521
  }
  return r
}

func e_substring_naive(n int) int {
  a := make([]int,n)
  for i:=0; i<n; i++ {
    a[i] = (i*73)%17
  }
  b := make([]int,8)
  for i:=0; i<8; i++ {
    b[i] = (i*73)%17
  }
  r := 0
  for i:=0; i<n-7; i++ {
    j := 0
    while j < 8 && a[i+j] == b[j] {
      j = j+1
    }
    if j == 8 {
      r = r+1
    }
  }
  return r
}

func e_kmp(n int) int {
  a := make([]int,n)
  b := make([]int,8)
  pi := make([]int,8)
  for i:=0; i<n; i++ {
    a[i] = (i*73)%17
  }
  for i:=0; i<8; i++ {
    b[i] = (i*73)%17
  }
  j := 0
  for i:=1; i<8; i++ {
    while j > 0 && b[i] != b[j] {
      j = pi[j-1]
    }
    if b[i] == b[j] {
      j = j+1
    }
    pi[i] = j
  }
  j = 0
  r := 0
  for i:=0; i<n; i++ {
    while j > 0 && a[i] != b[j] {
      j = pi[j-1]
    }
    if a[i] == b[j] {
      j = j+1
    }
    if j == 8 {
      r = r+1
      j = pi[j-1]
    }
  }
  return r
}

func e_edit_distance(n int) int {
  a := make([]int,n)
  b := make([]int,n)
  d := make([]int,(n+1)*(n+1))
  for i:=0; i<n; i++ {
    a[i] = (i*73+1)%17
    b[i] = (i*97+3)%17
  }
  for i:=0; i<n+1; i++ {
    d[i*(n+1)] = i
    d[i] = i
  }
  for i:=1; i<n+1; i++ {
    for j:=1; j<n+1; j++ {
      t := d[(i-1)*(n+1)+j-1]
      if a[i-1] != b[j-1] {
        t = t+1
      }
      u := d[(i-1)*(n+1)+j]+1
      if u < t {
        t = u
      }
      u = d[i*(n+1)+j-1]+1
      if u < t {
        t = u
      }
      d[i*(n+1)+j] = t
    }
  }
  return d[(n+1)*(n+1)-1]
}

func e_lcs(n int) int {
  a := make([]int,n)
  b := make([]int,n)
  d := make([]int,(n+1)*(n+1))
  for i:=0; i<n; i++ {
    a[i] = (i*73+1)%17
    b[i] = (i*97+3)%17
  }
  for i:=1; i<n+1; i++ {
    for j:=1; j<n+1; j++ {
      t := d[(i-1)*(n+1)+j]
      u := d[i*(n+1)+j-1]
      if u > t {
        t = u
      }
      if a[i-1] == b[j-1] {
        t = d[(i-1)*(n+1)+j-1]+1
      }
      d[i*(n+1)+j] = t
    }
  }
  return d[(n+1)*(n+1)-1]
}

func e_bfs(n int) int {
  seen := make([]int,n)
  q := make([]int,n)
  head := 0
  tail := 1
  q[0] = 0
  seen[0] = 1
  r := 0
  while head < tail {
    u := q[head]
    head = head+1
    r = (r*31+u)%65521
    for k:=0; k<3; k++ {
      v := (u*3+k+1)%n
      if seen[v] == 0 {
        seen[v] = 1
        q[tail] = v
        tail = tail+1
      }
    }
  }
  return r
}

func e_dfs(n int) int {
  seen := make([]int,n)
  q := make([]int,n)
  tail := 1
  q[0] = 0
  seen[0] = 1
  r := 0
  while tail > 0 {
    tail = tail-1
    u := q[tail]
    r = (r*31+u)%65521
    for k:=0; k<3; k++ {
      v := (u*3+k+1)%n
      if seen[v] == 0 {
        seen[v] = 1
        q[tail] = v
        tail = tail+1
      }
    }
  }
  return r
}

func e_union_find(n int) int {
  p := make([]int,n)
  for i:=0; i<n; i++ {
    p[i] = i
  }
  r := n
  for i:=0; i<n; i++ {
    a := i
    b := (i*73+19)%n
    while p[a] != a {
      p[a] = p[p[a]]
      a = p[a]
    }
    while p[b] != b {
      p[b] = p[p[b]]
      b = p[b]
    }
    if a != b {
      p[b] = a
      r = r-1
    }
  }
  return r
}

func e_dijkstra(n int) int {
  d := make([]int,n)
  seen := make([]int,n)
  for i:=0; i<n; i++ {
    d[i] = 1000000
  }
  d[0] = 0
  for i:=0; i<n; i++ {
    u := 0
    best := 1000001
    for j:=0; j<n; j++ {
      if seen[j] == 0 && d[j] < best {
        best = d[j]
        u = j
      }
    }
    seen[u] = 1
    for v:=0; v<n; v++ {
      t := d[u]+(u*73+v*97)%31+1
      if t < d[v] {
        d[v] = t
      }
    }
  }
  r := 0
  for i:=0; i<n; i++ {
    r = (r*31+d[i])%65521
  }
  return r
}

func e_floyd_warshall(n int) int {
  d := make([]int,n*n)
  for i:=0; i<n; i++ {
    for j:=0; j<n; j++ {
      if i != j {
        d[i*n+j] = (i*73+j*97)%31+1
      }
    }
  }
  for k:=0; k<n; k++ {
    for i:=0; i<n; i++ {
      for j:=0; j<n; j++ {
        t := d[i*n+k]+d[k*n+j]
        if t < d[i*n+j] {
          d[i*n+j] = t
        }
      }
    }
  }
  r := 0
  for i:=0; i<n*n; i++ {
    r = (r*31+d[i])%65521
  }
  return r
}

func e_knapsack(n int) int {
  d := make([]int,n+1)
  for i:=1; i<n+1; i++ {
    w := i%31+1
    v := (i*73)%101+1
    j := n
    while j >= w {
      t := d[j-w]+v
      if t > d[j] {
        d[j] = t
      }
      j = j-1
    }
  }
  return d[n]
}

func e_coin_change(n int) int {
  d := make([]int,n+1)
  d[0] = 1
  for k:=1; k<6; k++ {
    c := k*k
    for i:=c; i<n+1; i++ {
      d[i] = (d[i]+d[i-c])%65521
    }
  }
  return d[n]
}

func e_grid_paths(n int) int {
  d := make([]int,n)
  d[0] = 1
  for i:=0; i<n; i++ {
    for j:=1; j<n; j++ {
      d[j] = (d[j]+d[j-1])%65521
    }
  }
  return d[n-1]
}

func e_stack(n int) int {
  a := make([]int,n)
  top := 0
  for i:=0; i<n; i++ {
    a[top] = (i*73+19)%257
    top = top+1
  }
  r := 0
  while top > 0 {
    top = top-1
    r = (r*31+a[top])%65521
  }
  return r
}

func e_queue(n int) int {
  a := make([]int,n)
  head := 0
  tail := 0
  r := 0
  for i:=0; i<n; i++ {
    a[tail] = (i*73+19)%257
    tail = tail+1
    if i%2 == 1 {
      r = (r*31+a[head])%65521
      head = head+1
    }
  }
  while head < tail {
    r = (r*31+a[head])%65521
    head = head+1
  }
  return r
}

func e_bitset(n int) int {
  a := make([]int,divi(n+7,8))
  for i:=0; i<n; i++ {
    j := (i*73+19)%n
    p := 1
    for k:=0; k<j%8; k++ {
      p = p*2
    }
    b := divi(j,8)
    if divi(a[b],p)%2 == 0 {
      a[b] = a[b]+p
    }
  }
  r := 0
  for i:=0; i<n; i++ {
    p := 1
    for k:=0; k<i%8; k++ {
      p = p*2
    }
    r = r+divi(a[divi(i,8)],p)%2
  }
  return r
}

func e_rle(n int) int {
  a := make([]int,n)
  for i:=0; i<n; i++ {
    a[i] = divi(i,7)%13
  }
  r := 0
  i := 0
  while i < n {
    j := i+1
    while j < n && a[i] == a[j] {
      j = j+1
    }
    r = (r*31+a[i])%65521
    r = (r*31+j-i)%65521
    i = j
  }
  return r
}

func e_adler32(n int) int {
  a := 1
  b := 0
  for i:=0; i<n; i++ {
    a = (a+(i*73+19)%256)%65521
    b = (b+a)%65521
  }
  return (a*31+b)%65521
}

func e_max_subarray(n int) int {
  best := 0
  cur := 0
  for i:=0; i<n; i++ {
    x := (i*73+19)%257-128
    cur = cur+x
    if cur < 0 {
      cur = 0
    }
    if cur > best {
      best = cur
    }
  }
  return best
}

func e_sliding_window(n int) int {
  a := make([]int,n)
  x := 1
  for i:=0; i<n; i++ {
    x = (x*251+17)%65521
    a[i] = x%257
  }
  t := 0
  for i:=0; i<16; i++ {
    t = t+a[i]
  }
  best := t
  for i:=16; i<n; i++ {
    t = t+a[i]-a[i-16]
    if t > best {
      best = t
    }
  }
  return best
}

func main(){ n,err:=strconv.Atoi(os.Args[2]);if err!=nil{panic(err)};var r int;switch os.Args[1] {
case "startup": r=e_startup(n)
case "integer": r=e_integer(n)
case "gcd": r=e_gcd(n)
case "sieve": r=e_sieve(n)
case "fibonacci": r=e_fibonacci(n)
case "modpow": r=e_modpow(n)
case "collatz": r=e_collatz(n)
case "popcount": r=e_popcount(n)
case "digit_sum": r=e_digit_sum(n)
case "reverse_digits": r=e_reverse_digits(n)
case "trial_primes": r=e_trial_primes(n)
case "divisor_count": r=e_divisor_count(n)
case "prefix_sum": r=e_prefix_sum(n)
case "histogram": r=e_histogram(n)
case "linear_search": r=e_linear_search(n)
case "binary_search": r=e_binary_search(n)
case "lower_bound": r=e_lower_bound(n)
case "bubble_sort": r=e_bubble_sort(n)
case "insertion_sort": r=e_insertion_sort(n)
case "selection_sort": r=e_selection_sort(n)
case "shell_sort": r=e_shell_sort(n)
case "counting_sort": r=e_counting_sort(n)
case "radix_sort": r=e_radix_sort(n)
case "merge_sort": r=e_merge_sort(n)
case "heap_sort": r=e_heap_sort(n)
case "quick_sort": r=e_quick_sort(n)
case "matrix_mul": r=e_matrix_mul(n)
case "transpose": r=e_transpose(n)
case "dot_product": r=e_dot_product(n)
case "convolution": r=e_convolution(n)
case "polynomial": r=e_polynomial(n)
case "rolling_hash": r=e_rolling_hash(n)
case "substring_naive": r=e_substring_naive(n)
case "kmp": r=e_kmp(n)
case "edit_distance": r=e_edit_distance(n)
case "lcs": r=e_lcs(n)
case "bfs": r=e_bfs(n)
case "dfs": r=e_dfs(n)
case "union_find": r=e_union_find(n)
case "dijkstra": r=e_dijkstra(n)
case "floyd_warshall": r=e_floyd_warshall(n)
case "knapsack": r=e_knapsack(n)
case "coin_change": r=e_coin_change(n)
case "grid_paths": r=e_grid_paths(n)
case "stack": r=e_stack(n)
case "queue": r=e_queue(n)
case "bitset": r=e_bitset(n)
case "rle": r=e_rle(n)
case "adler32": r=e_adler32(n)
case "max_subarray": r=e_max_subarray(n)
case "sliding_window": r=e_sliding_window(n)
default: panic("event")};fmt.Println(r)}
