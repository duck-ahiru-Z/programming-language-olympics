function divi(a,b){return Math.floor(a/b);}
function e_startup(n){
  return 42;
}

function e_integer(n){
  let r = 1;
  for(let i=0; i<n; ++i) {
    r = (r*251+17)%65521;
  }
  return r;
}

function e_gcd(n){
  let r = 0;
  for(let i=1; i<n+1; ++i) {
    let a = (i*73)%65521+1;
    let b = (i*97)%65521+1;
    while (b != 0) {
      let t = a%b;
      a = b;
      b = t;
    }
    r = r+a;
  }
  return r;
}

function e_sieve(n){
  let m = new Uint8Array(n+1);
  let p = 2;
  while (p*p <= n) {
    if (m[p] == 0) {
      let j = p*p;
      while (j <= n) {
        m[j] = 1;
        j = j+p;
      }
    }
    p = p+1;
  }
  let r = 0;
  for(let i=2; i<n+1; ++i) {
    if (m[i] == 0) {
      r = r+1;
    }
  }
  return r;
}

function e_fibonacci(n){
  let a = 0;
  let b = 1;
  for(let i=0; i<n; ++i) {
    let t = (a+b)%65521;
    a = b;
    b = t;
  }
  return a;
}

function e_modpow(n){
  let r = 0;
  for(let i=1; i<n+1; ++i) {
    let a = i%127+1;
    let b = i;
    let t = 1;
    while (b > 0) {
      if (b%2 == 1) {
        t = (t*a)%32749;
      }
      a = (a*a)%32749;
      b = divi(b,2);
    }
    r = (r+t)%65521;
  }
  return r;
}

function e_collatz(n){
  let r = 0;
  for(let i=1; i<n+1; ++i) {
    let x = i;
    while (x > 1) {
      if (x%2 == 0) {
        x = divi(x,2);
      } else {
        x = 3*x+1;
      }
      r = r+1;
    }
  }
  return r;
}

function e_popcount(n){
  let r = 0;
  for(let i=0; i<n; ++i) {
    let x = i;
    while (x > 0) {
      r = r+x%2;
      x = divi(x,2);
    }
  }
  return r;
}

function e_digit_sum(n){
  let r = 0;
  for(let i=0; i<n; ++i) {
    let x = i;
    while (x > 0) {
      r = r+x%10;
      x = divi(x,10);
    }
  }
  return r;
}

function e_reverse_digits(n){
  let r = 0;
  for(let i=0; i<n; ++i) {
    let x = i;
    let t = 0;
    while (x > 0) {
      t = t*10+x%10;
      x = divi(x,10);
    }
    r = (r+t)%65521;
  }
  return r;
}

function e_trial_primes(n){
  let r = 0;
  for(let i=2; i<n+1; ++i) {
    let p = 2;
    while (p*p <= i && i%p != 0) {
      p = p+1;
    }
    if (p*p > i) {
      r = r+1;
    }
  }
  return r;
}

function e_divisor_count(n){
  let r = 0;
  for(let i=1; i<n+1; ++i) {
    let d = 1;
    while (d*d <= i) {
      if (i%d == 0) {
        r = r+1;
        if (d*d != i) {
          r = r+1;
        }
      }
      d = d+1;
    }
  }
  return r;
}

function e_prefix_sum(n){
  let a = new Int32Array(n);
  let x = 1;
  for(let i=0; i<n; ++i) {
    x = (x*251+17)%65521;
    a[i] = x%257;
  }
  let r = 0;
  for(let i=0; i<n; ++i) {
    r = (r+a[i])%65521;
    a[i] = r;
  }
  r = 0;
  for(let i=0; i<n; ++i) {
    r = (r*31+a[i])%65521;
  }
  return r;
}

function e_histogram(n){
  let a = new Int32Array(n);
  let x = 1;
  for(let i=0; i<n; ++i) {
    x = (x*251+17)%65521;
    a[i] = x%257;
  }
  let h = new Int32Array(257);
  for(let i=0; i<n; ++i) {
    h[a[i]] = h[a[i]]+1;
  }
  let r = 0;
  for(let i=0; i<257; ++i) {
    r = (r*31+h[i])%65521;
  }
  return r;
}

function e_linear_search(n){
  let a = new Int32Array(n);
  let x = 1;
  for(let i=0; i<n; ++i) {
    x = (x*251+17)%65521;
    a[i] = x%257;
  }
  let r = 0;
  for(let k=0; k<257; ++k) {
    let i = 0;
    while (i < n && a[i] != k) {
      i = i+1;
    }
    r = (r*31+i)%65521;
  }
  return r;
}

function e_binary_search(n){
  let a = new Int32Array(n);
  for(let i=0; i<n; ++i) {
    a[i] = i*2;
  }
  let r = 0;
  for(let k=0; k<n; ++k) {
    let lo = 0;
    let hi = n;
    let target = (k*73)%(n*2);
    while (lo < hi) {
      let m = divi(lo+hi,2);
      if (a[m] < target) {
        lo = m+1;
      } else {
        hi = m;
      }
    }
    if (lo < n && a[lo] == target) {
      r = (r*31+lo+1)%65521;
    } else {
      r = (r*31)%65521;
    }
  }
  return r;
}

function e_lower_bound(n){
  let a = new Int32Array(n);
  for(let i=0; i<n; ++i) {
    a[i] = divi(i,4);
  }
  let r = 0;
  for(let k=0; k<n; ++k) {
    let lo = 0;
    let hi = n;
    let target = (k*73)%(n+1);
    while (lo < hi) {
      let m = divi(lo+hi,2);
      if (a[m] < target) {
        lo = m+1;
      } else {
        hi = m;
      }
    }
    r = (r*31+lo)%65521;
  }
  return r;
}

function e_bubble_sort(n){
  let a = new Int32Array(n);
  let x = 1;
  for(let i=0; i<n; ++i) {
    x = (x*251+17)%65521;
    a[i] = x%257;
  }
  for(let i=0; i<n; ++i) {
    for(let j=1; j<n-i; ++j) {
      if (a[j-1] > a[j]) {
        let t = a[j];
        a[j] = a[j-1];
        a[j-1] = t;
      }
    }
  }
  let r = 0;
  for(let i=0; i<n; ++i) {
    r = (r*31+a[i])%65521;
  }
  return r;
}

function e_insertion_sort(n){
  let a = new Int32Array(n);
  let x = 1;
  for(let i=0; i<n; ++i) {
    x = (x*251+17)%65521;
    a[i] = x%257;
  }
  for(let i=1; i<n; ++i) {
    let t = a[i];
    let j = i;
    while (j > 0 && a[j-1] > t) {
      a[j] = a[j-1];
      j = j-1;
    }
    a[j] = t;
  }
  let r = 0;
  for(let i=0; i<n; ++i) {
    r = (r*31+a[i])%65521;
  }
  return r;
}

function e_selection_sort(n){
  let a = new Int32Array(n);
  let x = 1;
  for(let i=0; i<n; ++i) {
    x = (x*251+17)%65521;
    a[i] = x%257;
  }
  for(let i=0; i<n; ++i) {
    let p = i;
    for(let j=i+1; j<n; ++j) {
      if (a[j] < a[p]) {
        p = j;
      }
    }
    let t = a[i];
    a[i] = a[p];
    a[p] = t;
  }
  let r = 0;
  for(let i=0; i<n; ++i) {
    r = (r*31+a[i])%65521;
  }
  return r;
}

function e_shell_sort(n){
  let a = new Int32Array(n);
  let x = 1;
  for(let i=0; i<n; ++i) {
    x = (x*251+17)%65521;
    a[i] = x%257;
  }
  let gap = divi(n,2);
  while (gap > 0) {
    for(let i=gap; i<n; ++i) {
      let t = a[i];
      let j = i;
      while (j >= gap && a[j-gap] > t) {
        a[j] = a[j-gap];
        j = j-gap;
      }
      a[j] = t;
    }
    gap = divi(gap,2);
  }
  let r = 0;
  for(let i=0; i<n; ++i) {
    r = (r*31+a[i])%65521;
  }
  return r;
}

function e_counting_sort(n){
  let a = new Int32Array(n);
  let x = 1;
  for(let i=0; i<n; ++i) {
    x = (x*251+17)%65521;
    a[i] = x%257;
  }
  let h = new Int32Array(257);
  for(let i=0; i<n; ++i) {
    h[a[i]] = h[a[i]]+1;
  }
  let p = 0;
  for(let i=0; i<257; ++i) {
    for(let j=0; j<h[i]; ++j) {
      a[p] = i;
      p = p+1;
    }
  }
  let r = 0;
  for(let i=0; i<n; ++i) {
    r = (r*31+a[i])%65521;
  }
  return r;
}

function e_radix_sort(n){
  let a = new Int32Array(n);
  let x = 1;
  for(let i=0; i<n; ++i) {
    x = (x*251+17)%65521;
    a[i] = x%257;
  }
  let b = new Int32Array(n);
  let h = new Int32Array(16);
  let base = 1;
  while (base <= 256) {
    for(let i=0; i<16; ++i) {
      h[i] = 0;
    }
    for(let i=0; i<n; ++i) {
      let d = divi(a[i],base)%16;
      h[d] = h[d]+1;
    }
    let p = 0;
    for(let i=0; i<16; ++i) {
      let t = h[i];
      h[i] = p;
      p = p+t;
    }
    for(let i=0; i<n; ++i) {
      let d = divi(a[i],base)%16;
      b[h[d]] = a[i];
      h[d] = h[d]+1;
    }
    for(let i=0; i<n; ++i) {
      a[i] = b[i];
    }
    base = base*16;
  }
  let r = 0;
  for(let i=0; i<n; ++i) {
    r = (r*31+a[i])%65521;
  }
  return r;
}

function e_merge_sort(n){
  let a = new Int32Array(n);
  let x = 1;
  for(let i=0; i<n; ++i) {
    x = (x*251+17)%65521;
    a[i] = x%257;
  }
  let b = new Int32Array(n);
  let w = 1;
  while (w < n) {
    let lo = 0;
    while (lo < n) {
      let mid = lo+w;
      let hi = lo+2*w;
      if (mid > n) {
        mid = n;
      }
      if (hi > n) {
        hi = n;
      }
      let i = lo;
      let j = mid;
      for(let k=lo; k<hi; ++k) {
        if (i < mid && (j >= hi || a[i] <= a[j])) {
          b[k] = a[i];
          i = i+1;
        } else {
          b[k] = a[j];
          j = j+1;
        }
      }
      lo = hi;
    }
    for(let k=0; k<n; ++k) {
      a[k] = b[k];
    }
    w = w*2;
  }
  let r = 0;
  for(let i=0; i<n; ++i) {
    r = (r*31+a[i])%65521;
  }
  return r;
}

function e_heap_sort(n){
  let a = new Int32Array(n);
  let x = 1;
  for(let i=0; i<n; ++i) {
    x = (x*251+17)%65521;
    a[i] = x%257;
  }
  let start = divi(n,2);
  let stop = n;
  while (stop > 1) {
    let p = 0;
    if (start > 0) {
      start = start-1;
      p = start;
    } else {
      stop = stop-1;
      let t = a[0];
      a[0] = a[stop];
      a[stop] = t;
    }
    while (p*2+1 < stop) {
      let c = p*2+1;
      if (c+1 < stop && a[c] < a[c+1]) {
        c = c+1;
      }
      if (a[p] >= a[c]) {
        p = stop;
      } else {
        let t = a[p];
        a[p] = a[c];
        a[c] = t;
        p = c;
      }
    }
  }
  let r = 0;
  for(let i=0; i<n; ++i) {
    r = (r*31+a[i])%65521;
  }
  return r;
}

function e_quick_sort(n){
  let a = new Int32Array(n);
  let x = 1;
  for(let i=0; i<n; ++i) {
    x = (x*251+17)%65521;
    a[i] = x%257;
  }
  let ls = new Int32Array(n);
  let hs = new Int32Array(n);
  let top = 1;
  ls[0] = 0;
  hs[0] = n-1;
  while (top > 0) {
    top = top-1;
    let lo = ls[top];
    let hi = hs[top];
    let pivot = a[hi];
    let p = lo;
    for(let i=lo; i<hi; ++i) {
      if (a[i] < pivot) {
        let t = a[i];
        a[i] = a[p];
        a[p] = t;
        p = p+1;
      }
    }
    let t = a[p];
    a[p] = a[hi];
    a[hi] = t;
    if (lo < p-1) {
      ls[top] = lo;
      hs[top] = p-1;
      top = top+1;
    }
    if (p+1 < hi) {
      ls[top] = p+1;
      hs[top] = hi;
      top = top+1;
    }
  }
  let r = 0;
  for(let i=0; i<n; ++i) {
    r = (r*31+a[i])%65521;
  }
  return r;
}

function e_matrix_mul(n){
  let a = new Int32Array(n*n);
  let b = new Int32Array(n*n);
  let c = new Int32Array(n*n);
  for(let i=0; i<n*n; ++i) {
    a[i] = (i*73+1)%31;
    b[i] = (i*97+3)%31;
  }
  for(let i=0; i<n; ++i) {
    for(let j=0; j<n; ++j) {
      let t = 0;
      for(let k=0; k<n; ++k) {
        t = t+a[i*n+k]*b[k*n+j];
      }
      c[i*n+j] = t;
    }
  }
  let r = 0;
  for(let i=0; i<n*n; ++i) {
    r = (r*31+c[i])%65521;
  }
  return r;
}

function e_transpose(n){
  let a = new Int32Array(n*n);
  let b = new Int32Array(n*n);
  for(let i=0; i<n*n; ++i) {
    a[i] = (i*73+1)%257;
  }
  for(let i=0; i<n; ++i) {
    for(let j=0; j<n; ++j) {
      b[j*n+i] = a[i*n+j];
    }
  }
  let r = 0;
  for(let i=0; i<n*n; ++i) {
    r = (r*31+b[i])%65521;
  }
  return r;
}

function e_dot_product(n){
  let a = new Int32Array(n);
  let x = 1;
  for(let i=0; i<n; ++i) {
    x = (x*251+17)%65521;
    a[i] = x%257;
  }
  let r = 0;
  for(let i=0; i<n; ++i) {
    r = (r+a[i]*((i*97+3)%257))%65521;
  }
  return r;
}

function e_convolution(n){
  let a = new Int32Array(n);
  let x = 1;
  for(let i=0; i<n; ++i) {
    x = (x*251+17)%65521;
    a[i] = x%257;
  }
  let b = new Int32Array(n);
  for(let i=0; i<n; ++i) {
    b[i] = (i*97+3)%31;
  }
  let r = 0;
  for(let k=0; k<n; ++k) {
    let t = 0;
    for(let i=0; i<k+1; ++i) {
      t = t+a[i]*b[k-i];
    }
    r = (r*31+t)%65521;
  }
  return r;
}

function e_polynomial(n){
  let a = new Int32Array(n);
  let x = 1;
  for(let i=0; i<n; ++i) {
    x = (x*251+17)%65521;
    a[i] = x%257;
  }
  let r = 0;
  for(let k=1; k<17; ++k) {
    let t = 0;
    for(let i=0; i<n; ++i) {
      t = (t*k+a[i])%65521;
    }
    r = (r*31+t)%65521;
  }
  return r;
}

function e_rolling_hash(n){
  let a = new Int32Array(n);
  let x = 1;
  for(let i=0; i<n; ++i) {
    x = (x*251+17)%65521;
    a[i] = x%257;
  }
  let p = 1;
  for(let i=0; i<7; ++i) {
    p = p*31%65521;
  }
  let h = 0;
  for(let i=0; i<8; ++i) {
    h = (h*31+a[i])%65521;
  }
  let r = h;
  for(let i=8; i<n; ++i) {
    h = ((h-a[i-8]*p)%65521+65521)%65521;
    h = (h*31+a[i])%65521;
    r = (r+h)%65521;
  }
  return r;
}

function e_substring_naive(n){
  let a = new Int32Array(n);
  for(let i=0; i<n; ++i) {
    a[i] = (i*73)%17;
  }
  let b = new Int32Array(8);
  for(let i=0; i<8; ++i) {
    b[i] = (i*73)%17;
  }
  let r = 0;
  for(let i=0; i<n-7; ++i) {
    let j = 0;
    while (j < 8 && a[i+j] == b[j]) {
      j = j+1;
    }
    if (j == 8) {
      r = r+1;
    }
  }
  return r;
}

function e_kmp(n){
  let a = new Int32Array(n);
  let b = new Int32Array(8);
  let pi = new Int32Array(8);
  for(let i=0; i<n; ++i) {
    a[i] = (i*73)%17;
  }
  for(let i=0; i<8; ++i) {
    b[i] = (i*73)%17;
  }
  let j = 0;
  for(let i=1; i<8; ++i) {
    while (j > 0 && b[i] != b[j]) {
      j = pi[j-1];
    }
    if (b[i] == b[j]) {
      j = j+1;
    }
    pi[i] = j;
  }
  j = 0;
  let r = 0;
  for(let i=0; i<n; ++i) {
    while (j > 0 && a[i] != b[j]) {
      j = pi[j-1];
    }
    if (a[i] == b[j]) {
      j = j+1;
    }
    if (j == 8) {
      r = r+1;
      j = pi[j-1];
    }
  }
  return r;
}

function e_edit_distance(n){
  let a = new Int32Array(n);
  let b = new Int32Array(n);
  let d = new Int32Array((n+1)*(n+1));
  for(let i=0; i<n; ++i) {
    a[i] = (i*73+1)%17;
    b[i] = (i*97+3)%17;
  }
  for(let i=0; i<n+1; ++i) {
    d[i*(n+1)] = i;
    d[i] = i;
  }
  for(let i=1; i<n+1; ++i) {
    for(let j=1; j<n+1; ++j) {
      let t = d[(i-1)*(n+1)+j-1];
      if (a[i-1] != b[j-1]) {
        t = t+1;
      }
      let u = d[(i-1)*(n+1)+j]+1;
      if (u < t) {
        t = u;
      }
      u = d[i*(n+1)+j-1]+1;
      if (u < t) {
        t = u;
      }
      d[i*(n+1)+j] = t;
    }
  }
  return d[(n+1)*(n+1)-1];
}

function e_lcs(n){
  let a = new Int32Array(n);
  let b = new Int32Array(n);
  let d = new Int32Array((n+1)*(n+1));
  for(let i=0; i<n; ++i) {
    a[i] = (i*73+1)%17;
    b[i] = (i*97+3)%17;
  }
  for(let i=1; i<n+1; ++i) {
    for(let j=1; j<n+1; ++j) {
      let t = d[(i-1)*(n+1)+j];
      let u = d[i*(n+1)+j-1];
      if (u > t) {
        t = u;
      }
      if (a[i-1] == b[j-1]) {
        t = d[(i-1)*(n+1)+j-1]+1;
      }
      d[i*(n+1)+j] = t;
    }
  }
  return d[(n+1)*(n+1)-1];
}

function e_bfs(n){
  let seen = new Int32Array(n);
  let q = new Int32Array(n);
  let head = 0;
  let tail = 1;
  q[0] = 0;
  seen[0] = 1;
  let r = 0;
  while (head < tail) {
    let u = q[head];
    head = head+1;
    r = (r*31+u)%65521;
    for(let k=0; k<3; ++k) {
      let v = (u*3+k+1)%n;
      if (seen[v] == 0) {
        seen[v] = 1;
        q[tail] = v;
        tail = tail+1;
      }
    }
  }
  return r;
}

function e_dfs(n){
  let seen = new Int32Array(n);
  let q = new Int32Array(n);
  let tail = 1;
  q[0] = 0;
  seen[0] = 1;
  let r = 0;
  while (tail > 0) {
    tail = tail-1;
    let u = q[tail];
    r = (r*31+u)%65521;
    for(let k=0; k<3; ++k) {
      let v = (u*3+k+1)%n;
      if (seen[v] == 0) {
        seen[v] = 1;
        q[tail] = v;
        tail = tail+1;
      }
    }
  }
  return r;
}

function e_union_find(n){
  let p = new Int32Array(n);
  for(let i=0; i<n; ++i) {
    p[i] = i;
  }
  let r = n;
  for(let i=0; i<n; ++i) {
    let a = i;
    let b = (i*73+19)%n;
    while (p[a] != a) {
      p[a] = p[p[a]];
      a = p[a];
    }
    while (p[b] != b) {
      p[b] = p[p[b]];
      b = p[b];
    }
    if (a != b) {
      p[b] = a;
      r = r-1;
    }
  }
  return r;
}

function e_dijkstra(n){
  let d = new Int32Array(n);
  let seen = new Int32Array(n);
  for(let i=0; i<n; ++i) {
    d[i] = 1000000;
  }
  d[0] = 0;
  for(let i=0; i<n; ++i) {
    let u = 0;
    let best = 1000001;
    for(let j=0; j<n; ++j) {
      if (seen[j] == 0 && d[j] < best) {
        best = d[j];
        u = j;
      }
    }
    seen[u] = 1;
    for(let v=0; v<n; ++v) {
      let t = d[u]+(u*73+v*97)%31+1;
      if (t < d[v]) {
        d[v] = t;
      }
    }
  }
  let r = 0;
  for(let i=0; i<n; ++i) {
    r = (r*31+d[i])%65521;
  }
  return r;
}

function e_floyd_warshall(n){
  let d = new Int32Array(n*n);
  for(let i=0; i<n; ++i) {
    for(let j=0; j<n; ++j) {
      if (i != j) {
        d[i*n+j] = (i*73+j*97)%31+1;
      }
    }
  }
  for(let k=0; k<n; ++k) {
    for(let i=0; i<n; ++i) {
      for(let j=0; j<n; ++j) {
        let t = d[i*n+k]+d[k*n+j];
        if (t < d[i*n+j]) {
          d[i*n+j] = t;
        }
      }
    }
  }
  let r = 0;
  for(let i=0; i<n*n; ++i) {
    r = (r*31+d[i])%65521;
  }
  return r;
}

function e_knapsack(n){
  let d = new Int32Array(n+1);
  for(let i=1; i<n+1; ++i) {
    let w = i%31+1;
    let v = (i*73)%101+1;
    let j = n;
    while (j >= w) {
      let t = d[j-w]+v;
      if (t > d[j]) {
        d[j] = t;
      }
      j = j-1;
    }
  }
  return d[n];
}

function e_coin_change(n){
  let d = new Int32Array(n+1);
  d[0] = 1;
  for(let k=1; k<6; ++k) {
    let c = k*k;
    for(let i=c; i<n+1; ++i) {
      d[i] = (d[i]+d[i-c])%65521;
    }
  }
  return d[n];
}

function e_grid_paths(n){
  let d = new Int32Array(n);
  d[0] = 1;
  for(let i=0; i<n; ++i) {
    for(let j=1; j<n; ++j) {
      d[j] = (d[j]+d[j-1])%65521;
    }
  }
  return d[n-1];
}

function e_stack(n){
  let a = new Int32Array(n);
  let top = 0;
  for(let i=0; i<n; ++i) {
    a[top] = (i*73+19)%257;
    top = top+1;
  }
  let r = 0;
  while (top > 0) {
    top = top-1;
    r = (r*31+a[top])%65521;
  }
  return r;
}

function e_queue(n){
  let a = new Int32Array(n);
  let head = 0;
  let tail = 0;
  let r = 0;
  for(let i=0; i<n; ++i) {
    a[tail] = (i*73+19)%257;
    tail = tail+1;
    if (i%2 == 1) {
      r = (r*31+a[head])%65521;
      head = head+1;
    }
  }
  while (head < tail) {
    r = (r*31+a[head])%65521;
    head = head+1;
  }
  return r;
}

function e_bitset(n){
  let a = new Int32Array(divi(n+7,8));
  for(let i=0; i<n; ++i) {
    let j = (i*73+19)%n;
    let p = 1;
    for(let k=0; k<j%8; ++k) {
      p = p*2;
    }
    let b = divi(j,8);
    if (divi(a[b],p)%2 == 0) {
      a[b] = a[b]+p;
    }
  }
  let r = 0;
  for(let i=0; i<n; ++i) {
    let p = 1;
    for(let k=0; k<i%8; ++k) {
      p = p*2;
    }
    r = r+divi(a[divi(i,8)],p)%2;
  }
  return r;
}

function e_rle(n){
  let a = new Int32Array(n);
  for(let i=0; i<n; ++i) {
    a[i] = divi(i,7)%13;
  }
  let r = 0;
  let i = 0;
  while (i < n) {
    let j = i+1;
    while (j < n && a[i] == a[j]) {
      j = j+1;
    }
    r = (r*31+a[i])%65521;
    r = (r*31+j-i)%65521;
    i = j;
  }
  return r;
}

function e_adler32(n){
  let a = 1;
  let b = 0;
  for(let i=0; i<n; ++i) {
    a = (a+(i*73+19)%256)%65521;
    b = (b+a)%65521;
  }
  return (a*31+b)%65521;
}

function e_max_subarray(n){
  let best = 0;
  let cur = 0;
  for(let i=0; i<n; ++i) {
    let x = (i*73+19)%257-128;
    cur = cur+x;
    if (cur < 0) {
      cur = 0;
    }
    if (cur > best) {
      best = cur;
    }
  }
  return best;
}

function e_sliding_window(n){
  let a = new Int32Array(n);
  let x = 1;
  for(let i=0; i<n; ++i) {
    x = (x*251+17)%65521;
    a[i] = x%257;
  }
  let t = 0;
  for(let i=0; i<16; ++i) {
    t = t+a[i];
  }
  let best = t;
  for(let i=16; i<n; ++i) {
    t = t+a[i]-a[i-16];
    if (t > best) {
      best = t;
    }
  }
  return best;
}

const events = {
"startup":e_startup,
"integer":e_integer,
"gcd":e_gcd,
"sieve":e_sieve,
"fibonacci":e_fibonacci,
"modpow":e_modpow,
"collatz":e_collatz,
"popcount":e_popcount,
"digit_sum":e_digit_sum,
"reverse_digits":e_reverse_digits,
"trial_primes":e_trial_primes,
"divisor_count":e_divisor_count,
"prefix_sum":e_prefix_sum,
"histogram":e_histogram,
"linear_search":e_linear_search,
"binary_search":e_binary_search,
"lower_bound":e_lower_bound,
"bubble_sort":e_bubble_sort,
"insertion_sort":e_insertion_sort,
"selection_sort":e_selection_sort,
"shell_sort":e_shell_sort,
"counting_sort":e_counting_sort,
"radix_sort":e_radix_sort,
"merge_sort":e_merge_sort,
"heap_sort":e_heap_sort,
"quick_sort":e_quick_sort,
"matrix_mul":e_matrix_mul,
"transpose":e_transpose,
"dot_product":e_dot_product,
"convolution":e_convolution,
"polynomial":e_polynomial,
"rolling_hash":e_rolling_hash,
"substring_naive":e_substring_naive,
"kmp":e_kmp,
"edit_distance":e_edit_distance,
"lcs":e_lcs,
"bfs":e_bfs,
"dfs":e_dfs,
"union_find":e_union_find,
"dijkstra":e_dijkstra,
"floyd_warshall":e_floyd_warshall,
"knapsack":e_knapsack,
"coin_change":e_coin_change,
"grid_paths":e_grid_paths,
"stack":e_stack,
"queue":e_queue,
"bitset":e_bitset,
"rle":e_rle,
"adler32":e_adler32,
"max_subarray":e_max_subarray,
"sliding_window":e_sliding_window,
};console.log(events[process.argv[2]](Number(process.argv[3])));
