// Forward RUP proof checker, written from scratch; shares no code with any SAT solver.
// g++ -O3 -std=c++17 rup_check.cpp -o rup_check;   ./rup_check FORMULA.cnf PROOF
// PROOF lines are DRUP: "l1 l2 ... 0" adds a clause, "d l1 l2 ... 0" deletes one.
// Each added clause must follow by unit propagation: assume its negation, propagate, reach a
// conflict. Exit 0 and "VERIFIED" only when the empty clause is derived this way. Deleting a clause
// that is the reason for a root unit is ignored, which only keeps more implied clauses around.
#include <algorithm>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <unordered_map>
#include <vector>
using Lits = std::vector<int>;
static std::vector<Lits> cls;
static std::vector<std::vector<int>> watch;  // literal index -> clauses watching it
static std::vector<signed char> val;         // literal index -> 1 true, -1 false, 0 unset
static std::vector<int> trail, reason;       // trail of true literal indices; reason per variable
static size_t head = 0;
static std::unordered_multimap<uint64_t, int> where;
static int ix(int l) { return l > 0 ? 2 * l : -2 * l + 1; }
static uint64_t code(const Lits& c) {  // order-free
    uint64_t s = c.size(), x = 0;
    for (int l : c) { uint64_t h = (uint64_t)l * 0x9E3779B97F4A7C15ull; h ^= h >> 29; h *= 0xBF58476D1CE4E5B9ull; s += h; x ^= h >> 7; }
    return s ^ (x << 1);
}
static void grow(int l) { const size_t n = 2 * (size_t)abs(l) + 2; if (val.size() < n) { val.resize(n); watch.resize(n); reason.resize(n / 2 + 1, -1); } }
static void put(int i, int why) { val[i] = 1; val[i ^ 1] = -1; reason[i / 2] = why; trail.push_back(i); }
static bool conflict() {  // propagate; true on conflict
    while (head < trail.size()) {
        const int f = trail[head++] ^ 1;  // now false
        auto& w = watch[f];
        size_t k = 0;
        for (size_t j = 0; j < w.size(); ++j) {
            const int id = w[j];
            Lits& c = cls[id];
            if (c.empty()) continue;  // deleted
            if (c[0] == f) std::swap(c[0], c[1]);
            if (val[c[0]] == 1) { w[k++] = id; continue; }
            bool moved = false;
            for (size_t t = 2; t < c.size(); ++t)
                if (val[c[t]] != -1) { std::swap(c[1], c[t]); watch[c[1]].push_back(id); moved = true; break; }
            if (moved) continue;
            w[k++] = id;
            if (val[c[0]] == -1) { for (++j; j < w.size(); ++j) w[k++] = w[j]; w.resize(k); return true; }
            put(c[0], id);
        }
        w.resize(k);
    }
    return false;
}
// Add a clause at root level; true if the formula is now refuted.
static bool add(Lits c) {
    std::sort(c.begin(), c.end());
    c.erase(std::unique(c.begin(), c.end()), c.end());
    for (size_t i = 1; i < c.size(); ++i) if (c[i] == (c[i - 1] ^ 1)) return false;  // tautology
    const uint64_t h = code(c);
    std::stable_partition(c.begin(), c.end(), [](int l) { return val[l] != -1; });
    size_t live = 0;
    while (live < c.size() && val[c[live]] != -1) ++live;
    if (!live) return true;
    const int id = (int)cls.size();
    cls.push_back(c);
    where.emplace(h, id);
    if (c.size() > 1) { watch[c[0]].push_back(id); watch[c[1]].push_back(id); }
    if (live == 1 && !val[c[0]]) { put(c[0], id); return conflict(); }
    return false;
}
static void drop(Lits c) {
    std::sort(c.begin(), c.end());
    c.erase(std::unique(c.begin(), c.end()), c.end());
    auto r = where.equal_range(code(c));
    for (auto it = r.first; it != r.second; ++it) {
        Lits d = cls[it->second];
        std::sort(d.begin(), d.end());
        if (d != c) continue;
        if (c.size() < 2) return;
        for (int l : c) if (val[l] == 1 && reason[l / 2] == it->second) return;
        cls[it->second].clear();
        where.erase(it);
        return;
    }
}
int main(int argc, char** argv) {
    if (argc != 3) return 2;
    FILE* f = fopen(argv[1], "r");
    int nv, nc, l;
    if (!f || fscanf(f, "p cnf %d %d", &nv, &nc) != 2) return 2;
    grow(nv);
    bool done = false;
    for (int i = 0; i < nc; ++i) {
        Lits c;
        while (true) { if (fscanf(f, "%d", &l) != 1) return 2; if (!l) break; if (abs(l) > nv) return 2; c.push_back(ix(l)); }
        if (!done && add(c)) done = true;
    }
    fclose(f);
    f = fopen(argv[2], "r");
    if (!f) return 2;
    long steps = 0;
    char ch;
    while (!done && fscanf(f, " %c", &ch) == 1) {
        const bool del = ch == 'd';
        if (!del) ungetc(ch, f);
        Lits c;
        while (true) { if (fscanf(f, "%d", &l) != 1) { puts("FAIL: bad proof file"); return 1; } if (!l) break; grow(l); c.push_back(ix(l)); }
        if (del) { drop(c); continue; }
        ++steps;
        const size_t mark = trail.size();
        bool ok = false;
        for (int x : c) { if (val[x] == 1) { ok = true; break; } if (!val[x]) put(x ^ 1, -1); }
        if (!ok) ok = conflict();
        while (trail.size() > mark) { const int x = trail.back(); val[x] = val[x ^ 1] = 0; reason[x / 2] = -1; trail.pop_back(); }
        head = mark;
        if (!ok) { printf("FAIL: step %ld is not implied\n", steps); return 1; }
        if (c.empty() || add(c)) done = true;
    }
    if (!done) { puts("FAIL: no empty clause"); return 1; }
    printf("VERIFIED %ld\n", steps);
    return 0;
}
