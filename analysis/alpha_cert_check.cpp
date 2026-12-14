// Independent check of alpha_edge --cert files. Shares no code with alpha_edge.
// g++ -O3 -std=c++17 alpha_cert_check.cpp -o alpha_cert_check
// ./alpha_cert_check N < cert.bin
// Each record: uint64 preorder key (1 opens a vertex, 0 closes it, bit 2N-1 first) then N
// label bytes in preorder. For each record, rebuild the tree from the key and confirm:
//   alpha     labels are 0..N-1 once each, the class holding 0 uses exactly 0..lam,
//             and edge differences are 1..N-1 once each
//   odd       lower 2f, upper 2f-1 gives distinct labels in 0..2N-3 and differences 1,3,..,2N-3
//   SEM       lower lam-f+1, upper f+1 gives labels 1..N and N-1 consecutive edge sums
// Prints the record count; exits 1 at the first failure.
#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <vector>

int main(int argc, char** argv) {
    if (argc != 2) return 2;
    const int n = std::atoi(argv[1]), m = n - 1;
    if (n < 3 || n > 31) return 2;
    std::vector<unsigned char> rec(8 + n);
    unsigned long long count = 0;
    while (std::fread(rec.data(), 1, rec.size(), stdin) == rec.size()) {
        uint64_t key = 0;
        for (int i = 7; i >= 0; i--) key = key << 8 | rec[i];
        std::vector<int> parent(n, -1), depth(n, 0), stack;
        int v = 0;
        for (int i = 2 * n - 1; i >= 0; i--) {
            if (key >> i & 1) {
                if (v >= n) goto fail;
                if (!stack.empty()) { parent[v] = stack.back(); depth[v] = depth[stack.back()] + 1; }
                stack.push_back(v++);
            } else {
                if (stack.empty()) goto fail;
                stack.pop_back();
            }
        }
        if (v != n || !stack.empty() || key >> (2 * n)) goto fail;
        {
            std::vector<int> f(n), seen(n, 0);
            for (int i = 0; i < n; i++) {
                f[i] = rec[8 + i];
                if (f[i] >= n || seen[f[i]]++) goto fail;
            }
            int zero = 0;
            while (f[zero]) zero++;
            const int low_parity = depth[zero] % 2;
            int lam = -1, low_count = 0;
            for (int i = 0; i < n; i++)
                if (depth[i] % 2 == low_parity) { lam = std::max(lam, f[i]); low_count++; }
            if (lam != low_count - 1) goto fail;
            std::vector<int> odd(n), sem(n), used_d(n, 0), used_o(2 * n, 0), used_s(3 * n, 0), lab_o(2 * n, 0);
            for (int i = 0; i < n; i++) {
                bool low = depth[i] % 2 == low_parity;
                odd[i] = low ? 2 * f[i] : 2 * f[i] - 1;
                sem[i] = low ? lam - f[i] + 1 : f[i] + 1;
                if (odd[i] < 0 || odd[i] > 2 * m - 1 || lab_o[odd[i]]++) goto fail;
                if (sem[i] < 1 || sem[i] > n) goto fail;
            }
            int smin = 3 * n;
            for (int i = 1; i < n; i++) {
                int p = parent[i];
                int d = std::abs(f[i] - f[p]), o = std::abs(odd[i] - odd[p]), s = sem[i] + sem[p];
                if (d < 1 || d > m || used_d[d]++) goto fail;
                if (o % 2 == 0 || o > 2 * m - 1 || used_o[o]++) goto fail;
                if (used_s[s]++) goto fail;
                smin = std::min(smin, s);
            }
            for (int s = smin; s < smin + m; s++) if (!used_s[s]) goto fail;
        }
        count++;
        continue;
    fail:
        std::fprintf(stderr, "FAIL at record %llu, key %llu\n", count, (unsigned long long)key);
        return 1;
    }
    std::printf("%llu records verified\n", count);
    return 0;
}
