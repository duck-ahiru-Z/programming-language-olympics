#include <iostream>
#include <vector>
#include <string>
#include <cstdint>
int main(int argc, char **argv) {
    if (argc != 3) return 2;
    std::string event = argv[1]; int n = std::stoi(argv[2]); std::uint64_t r = 0;
    if (event == "startup") r = 42;
    else if (event == "integer") {
        r = 1; for (int i = 0; i < n; i++) r = (r * 251 + 17) % 65521;
    } else if (event == "gcd") {
        for (int i = 1; i <= n; i++) {
            int a = (i * 73) % 65521 + 1, b = (i * 97) % 65521 + 1;
            while (b) { int t = a % b; a = b; b = t; } r += a;
        }
    } else if (event == "sieve") {
        std::vector<unsigned char> m(n+1, 0);
        for (int p = 2; p*p <= n; p++) if (!m[p])
            for (int j = p*p; j <= n; j += p) m[j] = 1;
        for (int i = 2; i <= n; i++) if (!m[i]) r++;
    } else return 2;
    std::cout << r << '\n';
}
