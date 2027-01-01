// Keep a fixed pseudo-random 1-in-K sample of input lines, chosen by hash, so it can be repeated.
// g++ -O3 -std=c++17 hash_sample.cpp -o hash_sample;  ./hash_sample K SEED < lines > sample
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
int main(int argc, char** argv) {
    if (argc != 3) return 2;
    const uint64_t k = strtoull(argv[1], 0, 10), seed = strtoull(argv[2], 0, 10);
    static char buf[1 << 16];
    uint64_t seen = 0, kept = 0;
    while (fgets(buf, sizeof buf, stdin)) {
        const size_t len = strlen(buf);
        if (!len || buf[len - 1] != '\n') return 3;
        uint64_t h = 1469598103934665603ull ^ seed * 0x9E3779B97F4A7C15ull;
        for (size_t i = 0; i + 1 < len; ++i) h = (h ^ (unsigned char)buf[i]) * 1099511628211ull;
        h ^= h >> 30; h *= 0xBF58476D1CE4E5B9ull;
        h ^= h >> 27; h *= 0x94D049BB133111EBull;
        h ^= h >> 31;
        ++seen;
        if (h % k == 0) { ++kept; fwrite(buf, 1, len, stdout); }
    }
    fprintf(stderr, "seen=%llu kept=%llu\n", (unsigned long long)seen, (unsigned long long)kept);
    return ferror(stdin) ? 4 : 0;
}
