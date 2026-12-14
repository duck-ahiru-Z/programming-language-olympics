#include <stdio.h>
#include <stdlib.h>
#include <string.h>
static int divi(int a,int b){return a/b;}
static int e_startup(int n){
  return 42;
}

static int e_integer(int n){
  int r = 1;
  for(int i=0; i<n; ++i) {
    r = (r*251+17)%65521;
  }
  return r;
}

static int e_gcd(int n){
  int r = 0;
  for(int i=1; i<n+1; ++i) {
    int a = (i*73)%65521+1;
    int b = (i*97)%65521+1;
    while (b != 0) {
      int t = a%b;
      a = b;
      b = t;
    }
    r = r+a;
  }
  return r;
}

static int e_sieve(int n){
  unsigned char *m = calloc((n+1),sizeof(*m)); if(!m) exit(3);
  int p = 2;
  while (p*p <= n) {
    if (m[p] == 0) {
      int j = p*p;
      while (j <= n) {
        m[j] = 1;
        j = j+p;
      }
    }
    p = p+1;
  }
  int r = 0;
  for(int i=2; i<n+1; ++i) {
    if (m[i] == 0) {
      r = r+1;
    }
  }
  return r;
}

static int e_fibonacci(int n){
  int a = 0;
  int b = 1;
  for(int i=0; i<n; ++i) {
    int t = (a+b)%65521;
    a = b;
    b = t;
  }
  return a;
}

static int e_modpow(int n){
  int r = 0;
  for(int i=1; i<n+1; ++i) {
    int a = i%127+1;
    int b = i;
    int t = 1;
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

static int e_collatz(int n){
  int r = 0;
  for(int i=1; i<n+1; ++i) {
    int x = i;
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

static int e_popcount(int n){
  int r = 0;
  for(int i=0; i<n; ++i) {
    int x = i;
    while (x > 0) {
      r = r+x%2;
      x = divi(x,2);
    }
  }
  return r;
}

static int e_digit_sum(int n){
  int r = 0;
  for(int i=0; i<n; ++i) {
    int x = i;
    while (x > 0) {
      r = r+x%10;
      x = divi(x,10);
    }
  }
  return r;
}

static int e_reverse_digits(int n){
  int r = 0;
  for(int i=0; i<n; ++i) {
    int x = i;
    int t = 0;
    while (x > 0) {
      t = t*10+x%10;
      x = divi(x,10);
    }
    r = (r+t)%65521;
  }
  return r;
}

static int e_trial_primes(int n){
  int r = 0;
  for(int i=2; i<n+1; ++i) {
    int p = 2;
    while (p*p <= i && i%p != 0) {
      p = p+1;
    }
    if (p*p > i) {
      r = r+1;
    }
  }
  return r;
}

static int e_divisor_count(int n){
  int r = 0;
  for(int i=1; i<n+1; ++i) {
    int d = 1;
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

static int e_prefix_sum(int n){
  int *a = calloc((n),sizeof(*a)); if(!a) exit(3);
  int x = 1;
  for(int i=0; i<n; ++i) {
    x = (x*251+17)%65521;
    a[i] = x%257;
  }
  int r = 0;
  for(int i=0; i<n; ++i) {
    r = (r+a[i])%65521;
    a[i] = r;
  }
  r = 0;
  for(int i=0; i<n; ++i) {
    r = (r*31+a[i])%65521;
  }
  return r;
}

static int e_histogram(int n){
  int *a = calloc((n),sizeof(*a)); if(!a) exit(3);
  int x = 1;
  for(int i=0; i<n; ++i) {
    x = (x*251+17)%65521;
    a[i] = x%257;
  }
  int *h = calloc((257),sizeof(*h)); if(!h) exit(3);
  for(int i=0; i<n; ++i) {
    h[a[i]] = h[a[i]]+1;
  }
  int r = 0;
  for(int i=0; i<257; ++i) {
    r = (r*31+h[i])%65521;
  }
  return r;
}

static int e_linear_search(int n){
  int *a = calloc((n),sizeof(*a)); if(!a) exit(3);
  int x = 1;
  for(int i=0; i<n; ++i) {
    x = (x*251+17)%65521;
    a[i] = x%257;
  }
  int r = 0;
  for(int k=0; k<257; ++k) {
    int i = 0;
    while (i < n && a[i] != k) {
      i = i+1;
    }
    r = (r*31+i)%65521;
  }
  return r;
}

static int e_binary_search(int n){
  int *a = calloc((n),sizeof(*a)); if(!a) exit(3);
  for(int i=0; i<n; ++i) {
    a[i] = i*2;
  }
  int r = 0;
  for(int k=0; k<n; ++k) {
    int lo = 0;
    int hi = n;
    int target = (k*73)%(n*2);
    while (lo < hi) {
      int m = divi(lo+hi,2);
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

static int e_lower_bound(int n){
  int *a = calloc((n),sizeof(*a)); if(!a) exit(3);
  for(int i=0; i<n; ++i) {
    a[i] = divi(i,4);
  }
  int r = 0;
  for(int k=0; k<n; ++k) {
    int lo = 0;
    int hi = n;
    int target = (k*73)%(n+1);
    while (lo < hi) {
      int m = divi(lo+hi,2);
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

static int e_bubble_sort(int n){
  int *a = calloc((n),sizeof(*a)); if(!a) exit(3);
  int x = 1;
  for(int i=0; i<n; ++i) {
    x = (x*251+17)%65521;
    a[i] = x%257;
  }
  for(int i=0; i<n; ++i) {
    for(int j=1; j<n-i; ++j) {
      if (a[j-1] > a[j]) {
        int t = a[j];
        a[j] = a[j-1];
        a[j-1] = t;
      }
    }
  }
  int r = 0;
  for(int i=0; i<n; ++i) {
    r = (r*31+a[i])%65521;
  }
  return r;
}

static int e_insertion_sort(int n){
  int *a = calloc((n),sizeof(*a)); if(!a) exit(3);
  int x = 1;
  for(int i=0; i<n; ++i) {
    x = (x*251+17)%65521;
    a[i] = x%257;
  }
  for(int i=1; i<n; ++i) {
    int t = a[i];
    int j = i;
    while (j > 0 && a[j-1] > t) {
      a[j] = a[j-1];
      j = j-1;
    }
    a[j] = t;
  }
  int r = 0;
  for(int i=0; i<n; ++i) {
    r = (r*31+a[i])%65521;
  }
  return r;
}

static int e_selection_sort(int n){
  int *a = calloc((n),sizeof(*a)); if(!a) exit(3);
  int x = 1;
  for(int i=0; i<n; ++i) {
    x = (x*251+17)%65521;
    a[i] = x%257;
  }
  for(int i=0; i<n; ++i) {
    int p = i;
    for(int j=i+1; j<n; ++j) {
      if (a[j] < a[p]) {
        p = j;
      }
    }
    int t = a[i];
    a[i] = a[p];
    a[p] = t;
  }
  int r = 0;
  for(int i=0; i<n; ++i) {
    r = (r*31+a[i])%65521;
  }
  return r;
}

static int e_shell_sort(int n){
  int *a = calloc((n),sizeof(*a)); if(!a) exit(3);
  int x = 1;
  for(int i=0; i<n; ++i) {
    x = (x*251+17)%65521;
    a[i] = x%257;
  }
  int gap = divi(n,2);
  while (gap > 0) {
    for(int i=gap; i<n; ++i) {
      int t = a[i];
      int j = i;
      while (j >= gap && a[j-gap] > t) {
        a[j] = a[j-gap];
        j = j-gap;
      }
      a[j] = t;
    }
    gap = divi(gap,2);
  }
  int r = 0;
  for(int i=0; i<n; ++i) {
    r = (r*31+a[i])%65521;
  }
  return r;
}

static int e_counting_sort(int n){
  int *a = calloc((n),sizeof(*a)); if(!a) exit(3);
  int x = 1;
  for(int i=0; i<n; ++i) {
    x = (x*251+17)%65521;
    a[i] = x%257;
  }
  int *h = calloc((257),sizeof(*h)); if(!h) exit(3);
  for(int i=0; i<n; ++i) {
    h[a[i]] = h[a[i]]+1;
  }
  int p = 0;
  for(int i=0; i<257; ++i) {
    for(int j=0; j<h[i]; ++j) {
      a[p] = i;
      p = p+1;
    }
  }
  int r = 0;
  for(int i=0; i<n; ++i) {
    r = (r*31+a[i])%65521;
  }
  return r;
}

static int e_radix_sort(int n){
  int *a = calloc((n),sizeof(*a)); if(!a) exit(3);
  int x = 1;
  for(int i=0; i<n; ++i) {
    x = (x*251+17)%65521;
    a[i] = x%257;
  }
  int *b = calloc((n),sizeof(*b)); if(!b) exit(3);
  int *h = calloc((16),sizeof(*h)); if(!h) exit(3);
  int base = 1;
  while (base <= 256) {
    for(int i=0; i<16; ++i) {
      h[i] = 0;
    }
    for(int i=0; i<n; ++i) {
      int d = divi(a[i],base)%16;
      h[d] = h[d]+1;
    }
    int p = 0;
    for(int i=0; i<16; ++i) {
      int t = h[i];
      h[i] = p;
      p = p+t;
    }
    for(int i=0; i<n; ++i) {
      int d = divi(a[i],base)%16;
      b[h[d]] = a[i];
      h[d] = h[d]+1;
    }
    for(int i=0; i<n; ++i) {
      a[i] = b[i];
    }
    base = base*16;
  }
  int r = 0;
  for(int i=0; i<n; ++i) {
    r = (r*31+a[i])%65521;
  }
  return r;
}

static int e_merge_sort(int n){
  int *a = calloc((n),sizeof(*a)); if(!a) exit(3);
  int x = 1;
  for(int i=0; i<n; ++i) {
    x = (x*251+17)%65521;
    a[i] = x%257;
  }
  int *b = calloc((n),sizeof(*b)); if(!b) exit(3);
  int w = 1;
  while (w < n) {
    int lo = 0;
    while (lo < n) {
      int mid = lo+w;
      int hi = lo+2*w;
      if (mid > n) {
        mid = n;
      }
      if (hi > n) {
        hi = n;
      }
      int i = lo;
      int j = mid;
      for(int k=lo; k<hi; ++k) {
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
    for(int k=0; k<n; ++k) {
      a[k] = b[k];
    }
    w = w*2;
  }
  int r = 0;
  for(int i=0; i<n; ++i) {
    r = (r*31+a[i])%65521;
  }
  return r;
}

static int e_heap_sort(int n){
  int *a = calloc((n),sizeof(*a)); if(!a) exit(3);
  int x = 1;
  for(int i=0; i<n; ++i) {
    x = (x*251+17)%65521;
    a[i] = x%257;
  }
  int start = divi(n,2);
  int stop = n;
  while (stop > 1) {
    int p = 0;
    if (start > 0) {
      start = start-1;
      p = start;
    } else {
      stop = stop-1;
      int t = a[0];
      a[0] = a[stop];
      a[stop] = t;
    }
    while (p*2+1 < stop) {
      int c = p*2+1;
      if (c+1 < stop && a[c] < a[c+1]) {
        c = c+1;
      }
      if (a[p] >= a[c]) {
        p = stop;
      } else {
        int t = a[p];
        a[p] = a[c];
        a[c] = t;
        p = c;
      }
    }
  }
  int r = 0;
  for(int i=0; i<n; ++i) {
    r = (r*31+a[i])%65521;
  }
  return r;
}

static int e_quick_sort(int n){
  int *a = calloc((n),sizeof(*a)); if(!a) exit(3);
  int x = 1;
  for(int i=0; i<n; ++i) {
    x = (x*251+17)%65521;
    a[i] = x%257;
  }
  int *ls = calloc((n),sizeof(*ls)); if(!ls) exit(3);
  int *hs = calloc((n),sizeof(*hs)); if(!hs) exit(3);
  int top = 1;
  ls[0] = 0;
  hs[0] = n-1;
  while (top > 0) {
    top = top-1;
    int lo = ls[top];
    int hi = hs[top];
    int pivot = a[hi];
    int p = lo;
    for(int i=lo; i<hi; ++i) {
      if (a[i] < pivot) {
        int t = a[i];
        a[i] = a[p];
        a[p] = t;
        p = p+1;
      }
    }
    int t = a[p];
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
  int r = 0;
  for(int i=0; i<n; ++i) {
    r = (r*31+a[i])%65521;
  }
  return r;
}

static int e_matrix_mul(int n){
  int *a = calloc((n*n),sizeof(*a)); if(!a) exit(3);
  int *b = calloc((n*n),sizeof(*b)); if(!b) exit(3);
  int *c = calloc((n*n),sizeof(*c)); if(!c) exit(3);
  for(int i=0; i<n*n; ++i) {
    a[i] = (i*73+1)%31;
    b[i] = (i*97+3)%31;
  }
  for(int i=0; i<n; ++i) {
    for(int j=0; j<n; ++j) {
      int t = 0;
      for(int k=0; k<n; ++k) {
        t = t+a[i*n+k]*b[k*n+j];
      }
      c[i*n+j] = t;
    }
  }
  int r = 0;
  for(int i=0; i<n*n; ++i) {
    r = (r*31+c[i])%65521;
  }
  return r;
}

static int e_transpose(int n){
  int *a = calloc((n*n),sizeof(*a)); if(!a) exit(3);
  int *b = calloc((n*n),sizeof(*b)); if(!b) exit(3);
  for(int i=0; i<n*n; ++i) {
    a[i] = (i*73+1)%257;
  }
  for(int i=0; i<n; ++i) {
    for(int j=0; j<n; ++j) {
      b[j*n+i] = a[i*n+j];
    }
  }
  int r = 0;
  for(int i=0; i<n*n; ++i) {
    r = (r*31+b[i])%65521;
  }
  return r;
}

static int e_dot_product(int n){
  int *a = calloc((n),sizeof(*a)); if(!a) exit(3);
  int x = 1;
  for(int i=0; i<n; ++i) {
    x = (x*251+17)%65521;
    a[i] = x%257;
  }
  int r = 0;
  for(int i=0; i<n; ++i) {
    r = (r+a[i]*((i*97+3)%257))%65521;
  }
  return r;
}

static int e_convolution(int n){
  int *a = calloc((n),sizeof(*a)); if(!a) exit(3);
  int x = 1;
  for(int i=0; i<n; ++i) {
    x = (x*251+17)%65521;
    a[i] = x%257;
  }
  int *b = calloc((n),sizeof(*b)); if(!b) exit(3);
  for(int i=0; i<n; ++i) {
    b[i] = (i*97+3)%31;
  }
  int r = 0;
  for(int k=0; k<n; ++k) {
    int t = 0;
    for(int i=0; i<k+1; ++i) {
      t = t+a[i]*b[k-i];
    }
    r = (r*31+t)%65521;
  }
  return r;
}

static int e_polynomial(int n){
  int *a = calloc((n),sizeof(*a)); if(!a) exit(3);
  int x = 1;
  for(int i=0; i<n; ++i) {
    x = (x*251+17)%65521;
    a[i] = x%257;
  }
  int r = 0;
  for(int k=1; k<17; ++k) {
    int t = 0;
    for(int i=0; i<n; ++i) {
      t = (t*k+a[i])%65521;
    }
    r = (r*31+t)%65521;
  }
  return r;
}

static int e_rolling_hash(int n){
  int *a = calloc((n),sizeof(*a)); if(!a) exit(3);
  int x = 1;
  for(int i=0; i<n; ++i) {
    x = (x*251+17)%65521;
    a[i] = x%257;
  }
  int p = 1;
  for(int i=0; i<7; ++i) {
    p = p*31%65521;
  }
  int h = 0;
  for(int i=0; i<8; ++i) {
    h = (h*31+a[i])%65521;
  }
  int r = h;
  for(int i=8; i<n; ++i) {
    h = ((h-a[i-8]*p)%65521+65521)%65521;
    h = (h*31+a[i])%65521;
    r = (r+h)%65521;
  }
  return r;
}

static int e_substring_naive(int n){
  int *a = calloc((n),sizeof(*a)); if(!a) exit(3);
  for(int i=0; i<n; ++i) {
    a[i] = (i*73)%17;
  }
  int *b = calloc((8),sizeof(*b)); if(!b) exit(3);
  for(int i=0; i<8; ++i) {
    b[i] = (i*73)%17;
  }
  int r = 0;
  for(int i=0; i<n-7; ++i) {
    int j = 0;
    while (j < 8 && a[i+j] == b[j]) {
      j = j+1;
    }
    if (j == 8) {
      r = r+1;
    }
  }
  return r;
}

static int e_kmp(int n){
  int *a = calloc((n),sizeof(*a)); if(!a) exit(3);
  int *b = calloc((8),sizeof(*b)); if(!b) exit(3);
  int *pi = calloc((8),sizeof(*pi)); if(!pi) exit(3);
  for(int i=0; i<n; ++i) {
    a[i] = (i*73)%17;
  }
  for(int i=0; i<8; ++i) {
    b[i] = (i*73)%17;
  }
  int j = 0;
  for(int i=1; i<8; ++i) {
    while (j > 0 && b[i] != b[j]) {
      j = pi[j-1];
    }
    if (b[i] == b[j]) {
      j = j+1;
    }
    pi[i] = j;
  }
  j = 0;
  int r = 0;
  for(int i=0; i<n; ++i) {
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

static int e_edit_distance(int n){
  int *a = calloc((n),sizeof(*a)); if(!a) exit(3);
  int *b = calloc((n),sizeof(*b)); if(!b) exit(3);
  int *d = calloc(((n+1)*(n+1)),sizeof(*d)); if(!d) exit(3);
  for(int i=0; i<n; ++i) {
    a[i] = (i*73+1)%17;
    b[i] = (i*97+3)%17;
  }
  for(int i=0; i<n+1; ++i) {
    d[i*(n+1)] = i;
    d[i] = i;
  }
  for(int i=1; i<n+1; ++i) {
    for(int j=1; j<n+1; ++j) {
      int t = d[(i-1)*(n+1)+j-1];
      if (a[i-1] != b[j-1]) {
        t = t+1;
      }
      int u = d[(i-1)*(n+1)+j]+1;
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

static int e_lcs(int n){
  int *a = calloc((n),sizeof(*a)); if(!a) exit(3);
  int *b = calloc((n),sizeof(*b)); if(!b) exit(3);
  int *d = calloc(((n+1)*(n+1)),sizeof(*d)); if(!d) exit(3);
  for(int i=0; i<n; ++i) {
    a[i] = (i*73+1)%17;
    b[i] = (i*97+3)%17;
  }
  for(int i=1; i<n+1; ++i) {
    for(int j=1; j<n+1; ++j) {
      int t = d[(i-1)*(n+1)+j];
      int u = d[i*(n+1)+j-1];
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

static int e_bfs(int n){
  int *seen = calloc((n),sizeof(*seen)); if(!seen) exit(3);
  int *q = calloc((n),sizeof(*q)); if(!q) exit(3);
  int head = 0;
  int tail = 1;
  q[0] = 0;
  seen[0] = 1;
  int r = 0;
  while (head < tail) {
    int u = q[head];
    head = head+1;
    r = (r*31+u)%65521;
    for(int k=0; k<3; ++k) {
      int v = (u*3+k+1)%n;
      if (seen[v] == 0) {
        seen[v] = 1;
        q[tail] = v;
        tail = tail+1;
      }
    }
  }
  return r;
}

static int e_dfs(int n){
  int *seen = calloc((n),sizeof(*seen)); if(!seen) exit(3);
  int *q = calloc((n),sizeof(*q)); if(!q) exit(3);
  int tail = 1;
  q[0] = 0;
  seen[0] = 1;
  int r = 0;
  while (tail > 0) {
    tail = tail-1;
    int u = q[tail];
    r = (r*31+u)%65521;
    for(int k=0; k<3; ++k) {
      int v = (u*3+k+1)%n;
      if (seen[v] == 0) {
        seen[v] = 1;
        q[tail] = v;
        tail = tail+1;
      }
    }
  }
  return r;
}

static int e_union_find(int n){
  int *p = calloc((n),sizeof(*p)); if(!p) exit(3);
  for(int i=0; i<n; ++i) {
    p[i] = i;
  }
  int r = n;
  for(int i=0; i<n; ++i) {
    int a = i;
    int b = (i*73+19)%n;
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

static int e_dijkstra(int n){
  int *d = calloc((n),sizeof(*d)); if(!d) exit(3);
  int *seen = calloc((n),sizeof(*seen)); if(!seen) exit(3);
  for(int i=0; i<n; ++i) {
    d[i] = 1000000;
  }
  d[0] = 0;
  for(int i=0; i<n; ++i) {
    int u = 0;
    int best = 1000001;
    for(int j=0; j<n; ++j) {
      if (seen[j] == 0 && d[j] < best) {
        best = d[j];
        u = j;
      }
    }
    seen[u] = 1;
    for(int v=0; v<n; ++v) {
      int t = d[u]+(u*73+v*97)%31+1;
      if (t < d[v]) {
        d[v] = t;
      }
    }
  }
  int r = 0;
  for(int i=0; i<n; ++i) {
    r = (r*31+d[i])%65521;
  }
  return r;
}

static int e_floyd_warshall(int n){
  int *d = calloc((n*n),sizeof(*d)); if(!d) exit(3);
  for(int i=0; i<n; ++i) {
    for(int j=0; j<n; ++j) {
      if (i != j) {
        d[i*n+j] = (i*73+j*97)%31+1;
      }
    }
  }
  for(int k=0; k<n; ++k) {
    for(int i=0; i<n; ++i) {
      for(int j=0; j<n; ++j) {
        int t = d[i*n+k]+d[k*n+j];
        if (t < d[i*n+j]) {
          d[i*n+j] = t;
        }
      }
    }
  }
  int r = 0;
  for(int i=0; i<n*n; ++i) {
    r = (r*31+d[i])%65521;
  }
  return r;
}

static int e_knapsack(int n){
  int *d = calloc((n+1),sizeof(*d)); if(!d) exit(3);
  for(int i=1; i<n+1; ++i) {
    int w = i%31+1;
    int v = (i*73)%101+1;
    int j = n;
    while (j >= w) {
      int t = d[j-w]+v;
      if (t > d[j]) {
        d[j] = t;
      }
      j = j-1;
    }
  }
  return d[n];
}

static int e_coin_change(int n){
  int *d = calloc((n+1),sizeof(*d)); if(!d) exit(3);
  d[0] = 1;
  for(int k=1; k<6; ++k) {
    int c = k*k;
    for(int i=c; i<n+1; ++i) {
      d[i] = (d[i]+d[i-c])%65521;
    }
  }
  return d[n];
}

static int e_grid_paths(int n){
  int *d = calloc((n),sizeof(*d)); if(!d) exit(3);
  d[0] = 1;
  for(int i=0; i<n; ++i) {
    for(int j=1; j<n; ++j) {
      d[j] = (d[j]+d[j-1])%65521;
    }
  }
  return d[n-1];
}

static int e_stack(int n){
  int *a = calloc((n),sizeof(*a)); if(!a) exit(3);
  int top = 0;
  for(int i=0; i<n; ++i) {
    a[top] = (i*73+19)%257;
    top = top+1;
  }
  int r = 0;
  while (top > 0) {
    top = top-1;
    r = (r*31+a[top])%65521;
  }
  return r;
}

static int e_queue(int n){
  int *a = calloc((n),sizeof(*a)); if(!a) exit(3);
  int head = 0;
  int tail = 0;
  int r = 0;
  for(int i=0; i<n; ++i) {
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

static int e_bitset(int n){
  int *a = calloc((divi(n+7,8)),sizeof(*a)); if(!a) exit(3);
  for(int i=0; i<n; ++i) {
    int j = (i*73+19)%n;
    int p = 1;
    for(int k=0; k<j%8; ++k) {
      p = p*2;
    }
    int b = divi(j,8);
    if (divi(a[b],p)%2 == 0) {
      a[b] = a[b]+p;
    }
  }
  int r = 0;
  for(int i=0; i<n; ++i) {
    int p = 1;
    for(int k=0; k<i%8; ++k) {
      p = p*2;
    }
    r = r+divi(a[divi(i,8)],p)%2;
  }
  return r;
}

static int e_rle(int n){
  int *a = calloc((n),sizeof(*a)); if(!a) exit(3);
  for(int i=0; i<n; ++i) {
    a[i] = divi(i,7)%13;
  }
  int r = 0;
  int i = 0;
  while (i < n) {
    int j = i+1;
    while (j < n && a[i] == a[j]) {
      j = j+1;
    }
    r = (r*31+a[i])%65521;
    r = (r*31+j-i)%65521;
    i = j;
  }
  return r;
}

static int e_adler32(int n){
  int a = 1;
  int b = 0;
  for(int i=0; i<n; ++i) {
    a = (a+(i*73+19)%256)%65521;
    b = (b+a)%65521;
  }
  return (a*31+b)%65521;
}

static int e_max_subarray(int n){
  int best = 0;
  int cur = 0;
  for(int i=0; i<n; ++i) {
    int x = (i*73+19)%257-128;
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

static int e_sliding_window(int n){
  int *a = calloc((n),sizeof(*a)); if(!a) exit(3);
  int x = 1;
  for(int i=0; i<n; ++i) {
    x = (x*251+17)%65521;
    a[i] = x%257;
  }
  int t = 0;
  for(int i=0; i<16; ++i) {
    t = t+a[i];
  }
  int best = t;
  for(int i=16; i<n; ++i) {
    t = t+a[i]-a[i-16];
    if (t > best) {
      best = t;
    }
  }
  return best;
}

int main(int argc,char **argv){if(argc!=3)return 2;int n=atoi(argv[2]);int r;
if(!strcmp(argv[1],"startup")) r=e_startup(n);
else if(!strcmp(argv[1],"integer")) r=e_integer(n);
else if(!strcmp(argv[1],"gcd")) r=e_gcd(n);
else if(!strcmp(argv[1],"sieve")) r=e_sieve(n);
else if(!strcmp(argv[1],"fibonacci")) r=e_fibonacci(n);
else if(!strcmp(argv[1],"modpow")) r=e_modpow(n);
else if(!strcmp(argv[1],"collatz")) r=e_collatz(n);
else if(!strcmp(argv[1],"popcount")) r=e_popcount(n);
else if(!strcmp(argv[1],"digit_sum")) r=e_digit_sum(n);
else if(!strcmp(argv[1],"reverse_digits")) r=e_reverse_digits(n);
else if(!strcmp(argv[1],"trial_primes")) r=e_trial_primes(n);
else if(!strcmp(argv[1],"divisor_count")) r=e_divisor_count(n);
else if(!strcmp(argv[1],"prefix_sum")) r=e_prefix_sum(n);
else if(!strcmp(argv[1],"histogram")) r=e_histogram(n);
else if(!strcmp(argv[1],"linear_search")) r=e_linear_search(n);
else if(!strcmp(argv[1],"binary_search")) r=e_binary_search(n);
else if(!strcmp(argv[1],"lower_bound")) r=e_lower_bound(n);
else if(!strcmp(argv[1],"bubble_sort")) r=e_bubble_sort(n);
else if(!strcmp(argv[1],"insertion_sort")) r=e_insertion_sort(n);
else if(!strcmp(argv[1],"selection_sort")) r=e_selection_sort(n);
else if(!strcmp(argv[1],"shell_sort")) r=e_shell_sort(n);
else if(!strcmp(argv[1],"counting_sort")) r=e_counting_sort(n);
else if(!strcmp(argv[1],"radix_sort")) r=e_radix_sort(n);
else if(!strcmp(argv[1],"merge_sort")) r=e_merge_sort(n);
else if(!strcmp(argv[1],"heap_sort")) r=e_heap_sort(n);
else if(!strcmp(argv[1],"quick_sort")) r=e_quick_sort(n);
else if(!strcmp(argv[1],"matrix_mul")) r=e_matrix_mul(n);
else if(!strcmp(argv[1],"transpose")) r=e_transpose(n);
else if(!strcmp(argv[1],"dot_product")) r=e_dot_product(n);
else if(!strcmp(argv[1],"convolution")) r=e_convolution(n);
else if(!strcmp(argv[1],"polynomial")) r=e_polynomial(n);
else if(!strcmp(argv[1],"rolling_hash")) r=e_rolling_hash(n);
else if(!strcmp(argv[1],"substring_naive")) r=e_substring_naive(n);
else if(!strcmp(argv[1],"kmp")) r=e_kmp(n);
else if(!strcmp(argv[1],"edit_distance")) r=e_edit_distance(n);
else if(!strcmp(argv[1],"lcs")) r=e_lcs(n);
else if(!strcmp(argv[1],"bfs")) r=e_bfs(n);
else if(!strcmp(argv[1],"dfs")) r=e_dfs(n);
else if(!strcmp(argv[1],"union_find")) r=e_union_find(n);
else if(!strcmp(argv[1],"dijkstra")) r=e_dijkstra(n);
else if(!strcmp(argv[1],"floyd_warshall")) r=e_floyd_warshall(n);
else if(!strcmp(argv[1],"knapsack")) r=e_knapsack(n);
else if(!strcmp(argv[1],"coin_change")) r=e_coin_change(n);
else if(!strcmp(argv[1],"grid_paths")) r=e_grid_paths(n);
else if(!strcmp(argv[1],"stack")) r=e_stack(n);
else if(!strcmp(argv[1],"queue")) r=e_queue(n);
else if(!strcmp(argv[1],"bitset")) r=e_bitset(n);
else if(!strcmp(argv[1],"rle")) r=e_rle(n);
else if(!strcmp(argv[1],"adler32")) r=e_adler32(n);
else if(!strcmp(argv[1],"max_subarray")) r=e_max_subarray(n);
else if(!strcmp(argv[1],"sliding_window")) r=e_sliding_window(n);
else return 2; printf("%d\n",r);return 0;}
