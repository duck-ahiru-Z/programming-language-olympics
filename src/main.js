const event = process.argv[2], n = Number(process.argv[3]);
let r = 0;
if (event === 'startup') r = 42;
else if (event === 'integer') {
    r = 1; for (let i = 0; i < n; i++) r = (r * 251 + 17) % 65521;
} else if (event === 'gcd') {
    for (let i = 1; i <= n; i++) {
        let a = (i*73)%65521+1, b = (i*97)%65521+1;
        while (b) { let t = a%b; a = b; b = t; } r += a;
    }
} else if (event === 'sieve') {
    const m = new Uint8Array(n+1);
    for (let p = 2; p*p <= n; p++) if (!m[p])
        for (let j = p*p; j <= n; j += p) m[j] = 1;
    for (let i = 2; i <= n; i++) if (!m[i]) r++;
} else process.exit(2);
console.log(r);
