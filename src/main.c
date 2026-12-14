#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
int main(int argc, char **argv) {
    if (argc != 3) return 2;
    int n = atoi(argv[2]); uint64_t r = 0;
    if (!strcmp(argv[1], "startup")) r = 42;
    else if (!strcmp(argv[1], "integer")) {
        r = 1; for (int i = 0; i < n; i++) r = (r * 251 + 17) % 65521;
    } else if (!strcmp(argv[1], "gcd")) {
        for (int i = 1; i <= n; i++) {
            int a = (i * 73) % 65521 + 1, b = (i * 97) % 65521 + 1;
            while (b) { int t = a % b; a = b; b = t; } r += a;
        }
    } else if (!strcmp(argv[1], "sieve")) {
        unsigned char *m = calloc((size_t)n + 1, 1); if (!m) return 3;
        for (int p = 2; p*p <= n; p++) if (!m[p])
            for (int j = p*p; j <= n; j += p) m[j] = 1;
        for (int i = 2; i <= n; i++) if (!m[i]) r++;
        free(m);
    } else return 2;
    printf("%llu\n", (unsigned long long)r); return 0;
}
