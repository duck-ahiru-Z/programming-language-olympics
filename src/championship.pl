use strict; use warnings;
sub divi { return int($_[0]/$_[1]); }
sub e_startup { my ($n)=@_;
  return 42;
}

sub e_integer { my ($n)=@_;
  my $r = 1;
  for(my $i=0; $i<$n; ++$i) {
    $r = ($r*251+17)%65521;
  }
  return $r;
}

sub e_gcd { my ($n)=@_;
  my $r = 0;
  for(my $i=1; $i<$n+1; ++$i) {
    my $a = ($i*73)%65521+1;
    my $b = ($i*97)%65521+1;
    while ($b != 0) {
      my $t = $a%$b;
      $a = $b;
      $b = $t;
    }
    $r = $r+$a;
  }
  return $r;
}

sub e_sieve { my ($n)=@_;
  my @m = (0) x ($n+1);
  my $p = 2;
  while ($p*$p <= $n) {
    if ($m[$p] == 0) {
      my $j = $p*$p;
      while ($j <= $n) {
        $m[$j] = 1;
        $j = $j+$p;
      }
    }
    $p = $p+1;
  }
  my $r = 0;
  for(my $i=2; $i<$n+1; ++$i) {
    if ($m[$i] == 0) {
      $r = $r+1;
    }
  }
  return $r;
}

sub e_fibonacci { my ($n)=@_;
  my $a = 0;
  my $b = 1;
  for(my $i=0; $i<$n; ++$i) {
    my $t = ($a+$b)%65521;
    $a = $b;
    $b = $t;
  }
  return $a;
}

sub e_modpow { my ($n)=@_;
  my $r = 0;
  for(my $i=1; $i<$n+1; ++$i) {
    my $a = $i%127+1;
    my $b = $i;
    my $t = 1;
    while ($b > 0) {
      if ($b%2 == 1) {
        $t = ($t*$a)%32749;
      }
      $a = ($a*$a)%32749;
      $b = divi($b,2);
    }
    $r = ($r+$t)%65521;
  }
  return $r;
}

sub e_collatz { my ($n)=@_;
  my $r = 0;
  for(my $i=1; $i<$n+1; ++$i) {
    my $x = $i;
    while ($x > 1) {
      if ($x%2 == 0) {
        $x = divi($x,2);
      } else {
        $x = 3*$x+1;
      }
      $r = $r+1;
    }
  }
  return $r;
}

sub e_popcount { my ($n)=@_;
  my $r = 0;
  for(my $i=0; $i<$n; ++$i) {
    my $x = $i;
    while ($x > 0) {
      $r = $r+$x%2;
      $x = divi($x,2);
    }
  }
  return $r;
}

sub e_digit_sum { my ($n)=@_;
  my $r = 0;
  for(my $i=0; $i<$n; ++$i) {
    my $x = $i;
    while ($x > 0) {
      $r = $r+$x%10;
      $x = divi($x,10);
    }
  }
  return $r;
}

sub e_reverse_digits { my ($n)=@_;
  my $r = 0;
  for(my $i=0; $i<$n; ++$i) {
    my $x = $i;
    my $t = 0;
    while ($x > 0) {
      $t = $t*10+$x%10;
      $x = divi($x,10);
    }
    $r = ($r+$t)%65521;
  }
  return $r;
}

sub e_trial_primes { my ($n)=@_;
  my $r = 0;
  for(my $i=2; $i<$n+1; ++$i) {
    my $p = 2;
    while ($p*$p <= $i && $i%$p != 0) {
      $p = $p+1;
    }
    if ($p*$p > $i) {
      $r = $r+1;
    }
  }
  return $r;
}

sub e_divisor_count { my ($n)=@_;
  my $r = 0;
  for(my $i=1; $i<$n+1; ++$i) {
    my $d = 1;
    while ($d*$d <= $i) {
      if ($i%$d == 0) {
        $r = $r+1;
        if ($d*$d != $i) {
          $r = $r+1;
        }
      }
      $d = $d+1;
    }
  }
  return $r;
}

sub e_prefix_sum { my ($n)=@_;
  my @a = (0) x ($n);
  my $x = 1;
  for(my $i=0; $i<$n; ++$i) {
    $x = ($x*251+17)%65521;
    $a[$i] = $x%257;
  }
  my $r = 0;
  for(my $i=0; $i<$n; ++$i) {
    $r = ($r+$a[$i])%65521;
    $a[$i] = $r;
  }
  $r = 0;
  for(my $i=0; $i<$n; ++$i) {
    $r = ($r*31+$a[$i])%65521;
  }
  return $r;
}

sub e_histogram { my ($n)=@_;
  my @a = (0) x ($n);
  my $x = 1;
  for(my $i=0; $i<$n; ++$i) {
    $x = ($x*251+17)%65521;
    $a[$i] = $x%257;
  }
  my @h = (0) x (257);
  for(my $i=0; $i<$n; ++$i) {
    $h[$a[$i]] = $h[$a[$i]]+1;
  }
  my $r = 0;
  for(my $i=0; $i<257; ++$i) {
    $r = ($r*31+$h[$i])%65521;
  }
  return $r;
}

sub e_linear_search { my ($n)=@_;
  my @a = (0) x ($n);
  my $x = 1;
  for(my $i=0; $i<$n; ++$i) {
    $x = ($x*251+17)%65521;
    $a[$i] = $x%257;
  }
  my $r = 0;
  for(my $k=0; $k<257; ++$k) {
    my $i = 0;
    while ($i < $n && $a[$i] != $k) {
      $i = $i+1;
    }
    $r = ($r*31+$i)%65521;
  }
  return $r;
}

sub e_binary_search { my ($n)=@_;
  my @a = (0) x ($n);
  for(my $i=0; $i<$n; ++$i) {
    $a[$i] = $i*2;
  }
  my $r = 0;
  for(my $k=0; $k<$n; ++$k) {
    my $lo = 0;
    my $hi = $n;
    my $target = ($k*73)%($n*2);
    while ($lo < $hi) {
      my $m = divi($lo+$hi,2);
      if ($a[$m] < $target) {
        $lo = $m+1;
      } else {
        $hi = $m;
      }
    }
    if ($lo < $n && $a[$lo] == $target) {
      $r = ($r*31+$lo+1)%65521;
    } else {
      $r = ($r*31)%65521;
    }
  }
  return $r;
}

sub e_lower_bound { my ($n)=@_;
  my @a = (0) x ($n);
  for(my $i=0; $i<$n; ++$i) {
    $a[$i] = divi($i,4);
  }
  my $r = 0;
  for(my $k=0; $k<$n; ++$k) {
    my $lo = 0;
    my $hi = $n;
    my $target = ($k*73)%($n+1);
    while ($lo < $hi) {
      my $m = divi($lo+$hi,2);
      if ($a[$m] < $target) {
        $lo = $m+1;
      } else {
        $hi = $m;
      }
    }
    $r = ($r*31+$lo)%65521;
  }
  return $r;
}

sub e_bubble_sort { my ($n)=@_;
  my @a = (0) x ($n);
  my $x = 1;
  for(my $i=0; $i<$n; ++$i) {
    $x = ($x*251+17)%65521;
    $a[$i] = $x%257;
  }
  for(my $i=0; $i<$n; ++$i) {
    for(my $j=1; $j<$n-$i; ++$j) {
      if ($a[$j-1] > $a[$j]) {
        my $t = $a[$j];
        $a[$j] = $a[$j-1];
        $a[$j-1] = $t;
      }
    }
  }
  my $r = 0;
  for(my $i=0; $i<$n; ++$i) {
    $r = ($r*31+$a[$i])%65521;
  }
  return $r;
}

sub e_insertion_sort { my ($n)=@_;
  my @a = (0) x ($n);
  my $x = 1;
  for(my $i=0; $i<$n; ++$i) {
    $x = ($x*251+17)%65521;
    $a[$i] = $x%257;
  }
  for(my $i=1; $i<$n; ++$i) {
    my $t = $a[$i];
    my $j = $i;
    while ($j > 0 && $a[$j-1] > $t) {
      $a[$j] = $a[$j-1];
      $j = $j-1;
    }
    $a[$j] = $t;
  }
  my $r = 0;
  for(my $i=0; $i<$n; ++$i) {
    $r = ($r*31+$a[$i])%65521;
  }
  return $r;
}

sub e_selection_sort { my ($n)=@_;
  my @a = (0) x ($n);
  my $x = 1;
  for(my $i=0; $i<$n; ++$i) {
    $x = ($x*251+17)%65521;
    $a[$i] = $x%257;
  }
  for(my $i=0; $i<$n; ++$i) {
    my $p = $i;
    for(my $j=$i+1; $j<$n; ++$j) {
      if ($a[$j] < $a[$p]) {
        $p = $j;
      }
    }
    my $t = $a[$i];
    $a[$i] = $a[$p];
    $a[$p] = $t;
  }
  my $r = 0;
  for(my $i=0; $i<$n; ++$i) {
    $r = ($r*31+$a[$i])%65521;
  }
  return $r;
}

sub e_shell_sort { my ($n)=@_;
  my @a = (0) x ($n);
  my $x = 1;
  for(my $i=0; $i<$n; ++$i) {
    $x = ($x*251+17)%65521;
    $a[$i] = $x%257;
  }
  my $gap = divi($n,2);
  while ($gap > 0) {
    for(my $i=$gap; $i<$n; ++$i) {
      my $t = $a[$i];
      my $j = $i;
      while ($j >= $gap && $a[$j-$gap] > $t) {
        $a[$j] = $a[$j-$gap];
        $j = $j-$gap;
      }
      $a[$j] = $t;
    }
    $gap = divi($gap,2);
  }
  my $r = 0;
  for(my $i=0; $i<$n; ++$i) {
    $r = ($r*31+$a[$i])%65521;
  }
  return $r;
}

sub e_counting_sort { my ($n)=@_;
  my @a = (0) x ($n);
  my $x = 1;
  for(my $i=0; $i<$n; ++$i) {
    $x = ($x*251+17)%65521;
    $a[$i] = $x%257;
  }
  my @h = (0) x (257);
  for(my $i=0; $i<$n; ++$i) {
    $h[$a[$i]] = $h[$a[$i]]+1;
  }
  my $p = 0;
  for(my $i=0; $i<257; ++$i) {
    for(my $j=0; $j<$h[$i]; ++$j) {
      $a[$p] = $i;
      $p = $p+1;
    }
  }
  my $r = 0;
  for(my $i=0; $i<$n; ++$i) {
    $r = ($r*31+$a[$i])%65521;
  }
  return $r;
}

sub e_radix_sort { my ($n)=@_;
  my @a = (0) x ($n);
  my $x = 1;
  for(my $i=0; $i<$n; ++$i) {
    $x = ($x*251+17)%65521;
    $a[$i] = $x%257;
  }
  my @b = (0) x ($n);
  my @h = (0) x (16);
  my $base = 1;
  while ($base <= 256) {
    for(my $i=0; $i<16; ++$i) {
      $h[$i] = 0;
    }
    for(my $i=0; $i<$n; ++$i) {
      my $d = divi($a[$i],$base)%16;
      $h[$d] = $h[$d]+1;
    }
    my $p = 0;
    for(my $i=0; $i<16; ++$i) {
      my $t = $h[$i];
      $h[$i] = $p;
      $p = $p+$t;
    }
    for(my $i=0; $i<$n; ++$i) {
      my $d = divi($a[$i],$base)%16;
      $b[$h[$d]] = $a[$i];
      $h[$d] = $h[$d]+1;
    }
    for(my $i=0; $i<$n; ++$i) {
      $a[$i] = $b[$i];
    }
    $base = $base*16;
  }
  my $r = 0;
  for(my $i=0; $i<$n; ++$i) {
    $r = ($r*31+$a[$i])%65521;
  }
  return $r;
}

sub e_merge_sort { my ($n)=@_;
  my @a = (0) x ($n);
  my $x = 1;
  for(my $i=0; $i<$n; ++$i) {
    $x = ($x*251+17)%65521;
    $a[$i] = $x%257;
  }
  my @b = (0) x ($n);
  my $w = 1;
  while ($w < $n) {
    my $lo = 0;
    while ($lo < $n) {
      my $mid = $lo+$w;
      my $hi = $lo+2*$w;
      if ($mid > $n) {
        $mid = $n;
      }
      if ($hi > $n) {
        $hi = $n;
      }
      my $i = $lo;
      my $j = $mid;
      for(my $k=$lo; $k<$hi; ++$k) {
        if ($i < $mid && ($j >= $hi || $a[$i] <= $a[$j])) {
          $b[$k] = $a[$i];
          $i = $i+1;
        } else {
          $b[$k] = $a[$j];
          $j = $j+1;
        }
      }
      $lo = $hi;
    }
    for(my $k=0; $k<$n; ++$k) {
      $a[$k] = $b[$k];
    }
    $w = $w*2;
  }
  my $r = 0;
  for(my $i=0; $i<$n; ++$i) {
    $r = ($r*31+$a[$i])%65521;
  }
  return $r;
}

sub e_heap_sort { my ($n)=@_;
  my @a = (0) x ($n);
  my $x = 1;
  for(my $i=0; $i<$n; ++$i) {
    $x = ($x*251+17)%65521;
    $a[$i] = $x%257;
  }
  my $start = divi($n,2);
  my $stop = $n;
  while ($stop > 1) {
    my $p = 0;
    if ($start > 0) {
      $start = $start-1;
      $p = $start;
    } else {
      $stop = $stop-1;
      my $t = $a[0];
      $a[0] = $a[$stop];
      $a[$stop] = $t;
    }
    while ($p*2+1 < $stop) {
      my $c = $p*2+1;
      if ($c+1 < $stop && $a[$c] < $a[$c+1]) {
        $c = $c+1;
      }
      if ($a[$p] >= $a[$c]) {
        $p = $stop;
      } else {
        my $t = $a[$p];
        $a[$p] = $a[$c];
        $a[$c] = $t;
        $p = $c;
      }
    }
  }
  my $r = 0;
  for(my $i=0; $i<$n; ++$i) {
    $r = ($r*31+$a[$i])%65521;
  }
  return $r;
}

sub e_quick_sort { my ($n)=@_;
  my @a = (0) x ($n);
  my $x = 1;
  for(my $i=0; $i<$n; ++$i) {
    $x = ($x*251+17)%65521;
    $a[$i] = $x%257;
  }
  my @ls = (0) x ($n);
  my @hs = (0) x ($n);
  my $top = 1;
  $ls[0] = 0;
  $hs[0] = $n-1;
  while ($top > 0) {
    $top = $top-1;
    my $lo = $ls[$top];
    my $hi = $hs[$top];
    my $pivot = $a[$hi];
    my $p = $lo;
    for(my $i=$lo; $i<$hi; ++$i) {
      if ($a[$i] < $pivot) {
        my $t = $a[$i];
        $a[$i] = $a[$p];
        $a[$p] = $t;
        $p = $p+1;
      }
    }
    my $t = $a[$p];
    $a[$p] = $a[$hi];
    $a[$hi] = $t;
    if ($lo < $p-1) {
      $ls[$top] = $lo;
      $hs[$top] = $p-1;
      $top = $top+1;
    }
    if ($p+1 < $hi) {
      $ls[$top] = $p+1;
      $hs[$top] = $hi;
      $top = $top+1;
    }
  }
  my $r = 0;
  for(my $i=0; $i<$n; ++$i) {
    $r = ($r*31+$a[$i])%65521;
  }
  return $r;
}

sub e_matrix_mul { my ($n)=@_;
  my @a = (0) x ($n*$n);
  my @b = (0) x ($n*$n);
  my @c = (0) x ($n*$n);
  for(my $i=0; $i<$n*$n; ++$i) {
    $a[$i] = ($i*73+1)%31;
    $b[$i] = ($i*97+3)%31;
  }
  for(my $i=0; $i<$n; ++$i) {
    for(my $j=0; $j<$n; ++$j) {
      my $t = 0;
      for(my $k=0; $k<$n; ++$k) {
        $t = $t+$a[$i*$n+$k]*$b[$k*$n+$j];
      }
      $c[$i*$n+$j] = $t;
    }
  }
  my $r = 0;
  for(my $i=0; $i<$n*$n; ++$i) {
    $r = ($r*31+$c[$i])%65521;
  }
  return $r;
}

sub e_transpose { my ($n)=@_;
  my @a = (0) x ($n*$n);
  my @b = (0) x ($n*$n);
  for(my $i=0; $i<$n*$n; ++$i) {
    $a[$i] = ($i*73+1)%257;
  }
  for(my $i=0; $i<$n; ++$i) {
    for(my $j=0; $j<$n; ++$j) {
      $b[$j*$n+$i] = $a[$i*$n+$j];
    }
  }
  my $r = 0;
  for(my $i=0; $i<$n*$n; ++$i) {
    $r = ($r*31+$b[$i])%65521;
  }
  return $r;
}

sub e_dot_product { my ($n)=@_;
  my @a = (0) x ($n);
  my $x = 1;
  for(my $i=0; $i<$n; ++$i) {
    $x = ($x*251+17)%65521;
    $a[$i] = $x%257;
  }
  my $r = 0;
  for(my $i=0; $i<$n; ++$i) {
    $r = ($r+$a[$i]*(($i*97+3)%257))%65521;
  }
  return $r;
}

sub e_convolution { my ($n)=@_;
  my @a = (0) x ($n);
  my $x = 1;
  for(my $i=0; $i<$n; ++$i) {
    $x = ($x*251+17)%65521;
    $a[$i] = $x%257;
  }
  my @b = (0) x ($n);
  for(my $i=0; $i<$n; ++$i) {
    $b[$i] = ($i*97+3)%31;
  }
  my $r = 0;
  for(my $k=0; $k<$n; ++$k) {
    my $t = 0;
    for(my $i=0; $i<$k+1; ++$i) {
      $t = $t+$a[$i]*$b[$k-$i];
    }
    $r = ($r*31+$t)%65521;
  }
  return $r;
}

sub e_polynomial { my ($n)=@_;
  my @a = (0) x ($n);
  my $x = 1;
  for(my $i=0; $i<$n; ++$i) {
    $x = ($x*251+17)%65521;
    $a[$i] = $x%257;
  }
  my $r = 0;
  for(my $k=1; $k<17; ++$k) {
    my $t = 0;
    for(my $i=0; $i<$n; ++$i) {
      $t = ($t*$k+$a[$i])%65521;
    }
    $r = ($r*31+$t)%65521;
  }
  return $r;
}

sub e_rolling_hash { my ($n)=@_;
  my @a = (0) x ($n);
  my $x = 1;
  for(my $i=0; $i<$n; ++$i) {
    $x = ($x*251+17)%65521;
    $a[$i] = $x%257;
  }
  my $p = 1;
  for(my $i=0; $i<7; ++$i) {
    $p = $p*31%65521;
  }
  my $h = 0;
  for(my $i=0; $i<8; ++$i) {
    $h = ($h*31+$a[$i])%65521;
  }
  my $r = $h;
  for(my $i=8; $i<$n; ++$i) {
    $h = (($h-$a[$i-8]*$p)%65521+65521)%65521;
    $h = ($h*31+$a[$i])%65521;
    $r = ($r+$h)%65521;
  }
  return $r;
}

sub e_substring_naive { my ($n)=@_;
  my @a = (0) x ($n);
  for(my $i=0; $i<$n; ++$i) {
    $a[$i] = ($i*73)%17;
  }
  my @b = (0) x (8);
  for(my $i=0; $i<8; ++$i) {
    $b[$i] = ($i*73)%17;
  }
  my $r = 0;
  for(my $i=0; $i<$n-7; ++$i) {
    my $j = 0;
    while ($j < 8 && $a[$i+$j] == $b[$j]) {
      $j = $j+1;
    }
    if ($j == 8) {
      $r = $r+1;
    }
  }
  return $r;
}

sub e_kmp { my ($n)=@_;
  my @a = (0) x ($n);
  my @b = (0) x (8);
  my @pi = (0) x (8);
  for(my $i=0; $i<$n; ++$i) {
    $a[$i] = ($i*73)%17;
  }
  for(my $i=0; $i<8; ++$i) {
    $b[$i] = ($i*73)%17;
  }
  my $j = 0;
  for(my $i=1; $i<8; ++$i) {
    while ($j > 0 && $b[$i] != $b[$j]) {
      $j = $pi[$j-1];
    }
    if ($b[$i] == $b[$j]) {
      $j = $j+1;
    }
    $pi[$i] = $j;
  }
  $j = 0;
  my $r = 0;
  for(my $i=0; $i<$n; ++$i) {
    while ($j > 0 && $a[$i] != $b[$j]) {
      $j = $pi[$j-1];
    }
    if ($a[$i] == $b[$j]) {
      $j = $j+1;
    }
    if ($j == 8) {
      $r = $r+1;
      $j = $pi[$j-1];
    }
  }
  return $r;
}

sub e_edit_distance { my ($n)=@_;
  my @a = (0) x ($n);
  my @b = (0) x ($n);
  my @d = (0) x (($n+1)*($n+1));
  for(my $i=0; $i<$n; ++$i) {
    $a[$i] = ($i*73+1)%17;
    $b[$i] = ($i*97+3)%17;
  }
  for(my $i=0; $i<$n+1; ++$i) {
    $d[$i*($n+1)] = $i;
    $d[$i] = $i;
  }
  for(my $i=1; $i<$n+1; ++$i) {
    for(my $j=1; $j<$n+1; ++$j) {
      my $t = $d[($i-1)*($n+1)+$j-1];
      if ($a[$i-1] != $b[$j-1]) {
        $t = $t+1;
      }
      my $u = $d[($i-1)*($n+1)+$j]+1;
      if ($u < $t) {
        $t = $u;
      }
      $u = $d[$i*($n+1)+$j-1]+1;
      if ($u < $t) {
        $t = $u;
      }
      $d[$i*($n+1)+$j] = $t;
    }
  }
  return $d[($n+1)*($n+1)-1];
}

sub e_lcs { my ($n)=@_;
  my @a = (0) x ($n);
  my @b = (0) x ($n);
  my @d = (0) x (($n+1)*($n+1));
  for(my $i=0; $i<$n; ++$i) {
    $a[$i] = ($i*73+1)%17;
    $b[$i] = ($i*97+3)%17;
  }
  for(my $i=1; $i<$n+1; ++$i) {
    for(my $j=1; $j<$n+1; ++$j) {
      my $t = $d[($i-1)*($n+1)+$j];
      my $u = $d[$i*($n+1)+$j-1];
      if ($u > $t) {
        $t = $u;
      }
      if ($a[$i-1] == $b[$j-1]) {
        $t = $d[($i-1)*($n+1)+$j-1]+1;
      }
      $d[$i*($n+1)+$j] = $t;
    }
  }
  return $d[($n+1)*($n+1)-1];
}

sub e_bfs { my ($n)=@_;
  my @seen = (0) x ($n);
  my @q = (0) x ($n);
  my $head = 0;
  my $tail = 1;
  $q[0] = 0;
  $seen[0] = 1;
  my $r = 0;
  while ($head < $tail) {
    my $u = $q[$head];
    $head = $head+1;
    $r = ($r*31+$u)%65521;
    for(my $k=0; $k<3; ++$k) {
      my $v = ($u*3+$k+1)%$n;
      if ($seen[$v] == 0) {
        $seen[$v] = 1;
        $q[$tail] = $v;
        $tail = $tail+1;
      }
    }
  }
  return $r;
}

sub e_dfs { my ($n)=@_;
  my @seen = (0) x ($n);
  my @q = (0) x ($n);
  my $tail = 1;
  $q[0] = 0;
  $seen[0] = 1;
  my $r = 0;
  while ($tail > 0) {
    $tail = $tail-1;
    my $u = $q[$tail];
    $r = ($r*31+$u)%65521;
    for(my $k=0; $k<3; ++$k) {
      my $v = ($u*3+$k+1)%$n;
      if ($seen[$v] == 0) {
        $seen[$v] = 1;
        $q[$tail] = $v;
        $tail = $tail+1;
      }
    }
  }
  return $r;
}

sub e_union_find { my ($n)=@_;
  my @p = (0) x ($n);
  for(my $i=0; $i<$n; ++$i) {
    $p[$i] = $i;
  }
  my $r = $n;
  for(my $i=0; $i<$n; ++$i) {
    my $a = $i;
    my $b = ($i*73+19)%$n;
    while ($p[$a] != $a) {
      $p[$a] = $p[$p[$a]];
      $a = $p[$a];
    }
    while ($p[$b] != $b) {
      $p[$b] = $p[$p[$b]];
      $b = $p[$b];
    }
    if ($a != $b) {
      $p[$b] = $a;
      $r = $r-1;
    }
  }
  return $r;
}

sub e_dijkstra { my ($n)=@_;
  my @d = (0) x ($n);
  my @seen = (0) x ($n);
  for(my $i=0; $i<$n; ++$i) {
    $d[$i] = 1000000;
  }
  $d[0] = 0;
  for(my $i=0; $i<$n; ++$i) {
    my $u = 0;
    my $best = 1000001;
    for(my $j=0; $j<$n; ++$j) {
      if ($seen[$j] == 0 && $d[$j] < $best) {
        $best = $d[$j];
        $u = $j;
      }
    }
    $seen[$u] = 1;
    for(my $v=0; $v<$n; ++$v) {
      my $t = $d[$u]+($u*73+$v*97)%31+1;
      if ($t < $d[$v]) {
        $d[$v] = $t;
      }
    }
  }
  my $r = 0;
  for(my $i=0; $i<$n; ++$i) {
    $r = ($r*31+$d[$i])%65521;
  }
  return $r;
}

sub e_floyd_warshall { my ($n)=@_;
  my @d = (0) x ($n*$n);
  for(my $i=0; $i<$n; ++$i) {
    for(my $j=0; $j<$n; ++$j) {
      if ($i != $j) {
        $d[$i*$n+$j] = ($i*73+$j*97)%31+1;
      }
    }
  }
  for(my $k=0; $k<$n; ++$k) {
    for(my $i=0; $i<$n; ++$i) {
      for(my $j=0; $j<$n; ++$j) {
        my $t = $d[$i*$n+$k]+$d[$k*$n+$j];
        if ($t < $d[$i*$n+$j]) {
          $d[$i*$n+$j] = $t;
        }
      }
    }
  }
  my $r = 0;
  for(my $i=0; $i<$n*$n; ++$i) {
    $r = ($r*31+$d[$i])%65521;
  }
  return $r;
}

sub e_knapsack { my ($n)=@_;
  my @d = (0) x ($n+1);
  for(my $i=1; $i<$n+1; ++$i) {
    my $w = $i%31+1;
    my $v = ($i*73)%101+1;
    my $j = $n;
    while ($j >= $w) {
      my $t = $d[$j-$w]+$v;
      if ($t > $d[$j]) {
        $d[$j] = $t;
      }
      $j = $j-1;
    }
  }
  return $d[$n];
}

sub e_coin_change { my ($n)=@_;
  my @d = (0) x ($n+1);
  $d[0] = 1;
  for(my $k=1; $k<6; ++$k) {
    my $c = $k*$k;
    for(my $i=$c; $i<$n+1; ++$i) {
      $d[$i] = ($d[$i]+$d[$i-$c])%65521;
    }
  }
  return $d[$n];
}

sub e_grid_paths { my ($n)=@_;
  my @d = (0) x ($n);
  $d[0] = 1;
  for(my $i=0; $i<$n; ++$i) {
    for(my $j=1; $j<$n; ++$j) {
      $d[$j] = ($d[$j]+$d[$j-1])%65521;
    }
  }
  return $d[$n-1];
}

sub e_stack { my ($n)=@_;
  my @a = (0) x ($n);
  my $top = 0;
  for(my $i=0; $i<$n; ++$i) {
    $a[$top] = ($i*73+19)%257;
    $top = $top+1;
  }
  my $r = 0;
  while ($top > 0) {
    $top = $top-1;
    $r = ($r*31+$a[$top])%65521;
  }
  return $r;
}

sub e_queue { my ($n)=@_;
  my @a = (0) x ($n);
  my $head = 0;
  my $tail = 0;
  my $r = 0;
  for(my $i=0; $i<$n; ++$i) {
    $a[$tail] = ($i*73+19)%257;
    $tail = $tail+1;
    if ($i%2 == 1) {
      $r = ($r*31+$a[$head])%65521;
      $head = $head+1;
    }
  }
  while ($head < $tail) {
    $r = ($r*31+$a[$head])%65521;
    $head = $head+1;
  }
  return $r;
}

sub e_bitset { my ($n)=@_;
  my @a = (0) x (divi($n+7,8));
  for(my $i=0; $i<$n; ++$i) {
    my $j = ($i*73+19)%$n;
    my $p = 1;
    for(my $k=0; $k<$j%8; ++$k) {
      $p = $p*2;
    }
    my $b = divi($j,8);
    if (divi($a[$b],$p)%2 == 0) {
      $a[$b] = $a[$b]+$p;
    }
  }
  my $r = 0;
  for(my $i=0; $i<$n; ++$i) {
    my $p = 1;
    for(my $k=0; $k<$i%8; ++$k) {
      $p = $p*2;
    }
    $r = $r+divi($a[divi($i,8)],$p)%2;
  }
  return $r;
}

sub e_rle { my ($n)=@_;
  my @a = (0) x ($n);
  for(my $i=0; $i<$n; ++$i) {
    $a[$i] = divi($i,7)%13;
  }
  my $r = 0;
  my $i = 0;
  while ($i < $n) {
    my $j = $i+1;
    while ($j < $n && $a[$i] == $a[$j]) {
      $j = $j+1;
    }
    $r = ($r*31+$a[$i])%65521;
    $r = ($r*31+$j-$i)%65521;
    $i = $j;
  }
  return $r;
}

sub e_adler32 { my ($n)=@_;
  my $a = 1;
  my $b = 0;
  for(my $i=0; $i<$n; ++$i) {
    $a = ($a+($i*73+19)%256)%65521;
    $b = ($b+$a)%65521;
  }
  return ($a*31+$b)%65521;
}

sub e_max_subarray { my ($n)=@_;
  my $best = 0;
  my $cur = 0;
  for(my $i=0; $i<$n; ++$i) {
    my $x = ($i*73+19)%257-128;
    $cur = $cur+$x;
    if ($cur < 0) {
      $cur = 0;
    }
    if ($cur > $best) {
      $best = $cur;
    }
  }
  return $best;
}

sub e_sliding_window { my ($n)=@_;
  my @a = (0) x ($n);
  my $x = 1;
  for(my $i=0; $i<$n; ++$i) {
    $x = ($x*251+17)%65521;
    $a[$i] = $x%257;
  }
  my $t = 0;
  for(my $i=0; $i<16; ++$i) {
    $t = $t+$a[$i];
  }
  my $best = $t;
  for(my $i=16; $i<$n; ++$i) {
    $t = $t+$a[$i]-$a[$i-16];
    if ($t > $best) {
      $best = $t;
    }
  }
  return $best;
}

my %events = (
"startup" => \&e_startup,
"integer" => \&e_integer,
"gcd" => \&e_gcd,
"sieve" => \&e_sieve,
"fibonacci" => \&e_fibonacci,
"modpow" => \&e_modpow,
"collatz" => \&e_collatz,
"popcount" => \&e_popcount,
"digit_sum" => \&e_digit_sum,
"reverse_digits" => \&e_reverse_digits,
"trial_primes" => \&e_trial_primes,
"divisor_count" => \&e_divisor_count,
"prefix_sum" => \&e_prefix_sum,
"histogram" => \&e_histogram,
"linear_search" => \&e_linear_search,
"binary_search" => \&e_binary_search,
"lower_bound" => \&e_lower_bound,
"bubble_sort" => \&e_bubble_sort,
"insertion_sort" => \&e_insertion_sort,
"selection_sort" => \&e_selection_sort,
"shell_sort" => \&e_shell_sort,
"counting_sort" => \&e_counting_sort,
"radix_sort" => \&e_radix_sort,
"merge_sort" => \&e_merge_sort,
"heap_sort" => \&e_heap_sort,
"quick_sort" => \&e_quick_sort,
"matrix_mul" => \&e_matrix_mul,
"transpose" => \&e_transpose,
"dot_product" => \&e_dot_product,
"convolution" => \&e_convolution,
"polynomial" => \&e_polynomial,
"rolling_hash" => \&e_rolling_hash,
"substring_naive" => \&e_substring_naive,
"kmp" => \&e_kmp,
"edit_distance" => \&e_edit_distance,
"lcs" => \&e_lcs,
"bfs" => \&e_bfs,
"dfs" => \&e_dfs,
"union_find" => \&e_union_find,
"dijkstra" => \&e_dijkstra,
"floyd_warshall" => \&e_floyd_warshall,
"knapsack" => \&e_knapsack,
"coin_change" => \&e_coin_change,
"grid_paths" => \&e_grid_paths,
"stack" => \&e_stack,
"queue" => \&e_queue,
"bitset" => \&e_bitset,
"rle" => \&e_rle,
"adler32" => \&e_adler32,
"max_subarray" => \&e_max_subarray,
"sliding_window" => \&e_sliding_window,
); die "event" unless exists $events{$ARGV[0]}; print $events{$ARGV[0]}->(int($ARGV[1])), "\n";
