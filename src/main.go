package main

import (
	"fmt"
	"os"
	"strconv"
)

func main() {
	event := os.Args[1]
	n, err := strconv.Atoi(os.Args[2])
	if err != nil {
		os.Exit(2)
	}
	var r int64
	switch event {
	case "startup":
		r = 42
	case "integer":
		r = 1
		for i := 0; i < n; i++ {
			r = (r*251 + 17) % 65521
		}
	case "gcd":
		for i := 1; i <= n; i++ {
			a, b := (i*73)%65521+1, (i*97)%65521+1
			for b != 0 {
				a, b = b, a%b
			}
			r += int64(a)
		}
	case "sieve":
		m := make([]byte, n+1)
		for p := 2; p*p <= n; p++ {
			if m[p] == 0 {
				for j := p * p; j <= n; j += p {
					m[j] = 1
				}
			}
		}
		for i := 2; i <= n; i++ {
			if m[i] == 0 {
				r++
			}
		}
	default:
		os.Exit(2)
	}
	fmt.Println(r)
}
