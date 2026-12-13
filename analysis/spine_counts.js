// Four-vertex spine with 13 attached leaves. The end fans differ, so the
// only symmetries permute leaves on a single parent. Use 0..16 for both
// rules (shifting all labels by one adds two to every SEM sum).
// First search assigns free labels in increasing order to leaf parents.
function count(fans, sem) {
  let f = [],
    res = 0,
    inner = 0;
  function go(i, free, b) {
    if (i < 4) {
      for (let k = free; k; k &= k - 1) {
        let x = 31 - Math.clz32(k & -k);
        f[i] = x;
        let v = i
          ? 1n << BigInt(sem ? f[i - 1] + x : Math.abs(f[i - 1] - x))
          : 0n;
        if (v & b) continue;
        go(i + 1, free ^ (1 << x), b | v);
      }
      return;
    }
    let target = (1n << 17n) - 2n;
    if (sem) {
      let t =
        136 +
        f.reduce(
          (s, x, j) => s + x * (fans[j] + Number(j === 1 || j === 2)),
          0,
        );
      if (t % 16 !== 8) return;
      let lo = (t - 120) / 16;
      if (lo < 1 || lo > 16) return;
      target = 65535n << BigInt(lo);
      if ((b & target) !== b) return;
    }
    inner++;
    let masks = [];
    for (let k = free; k; k &= k - 1) {
      let x = 31 - Math.clz32(k & -k);
      masks.push(f.map((y) => 1 << (sem ? x + y : Math.abs(x - y))));
    }
    let rem = fans.slice();
    function rec(j, needed) {
      if (!needed) {
        res++;
        return;
      }
      for (let a = 0; a < 4; a++) {
        let v = masks[j][a];
        if (rem[a] && v & needed) {
          rem[a]--;
          rec(j + 1, needed ^ v);
          rem[a]++;
        }
      }
    }
    rec(0, Number(target ^ b));
  }
  go(0, 131071, 0n);
  return { res, inner };
}
// Second search assigns missing edge values in decreasing order.
function check(fans, sem) {
  let count = 0;
  for (let a = 0; a <= 16; a++)
    for (let b = 0; b <= 16; b++)
      if (b != a)
        for (let c = 0; c <= 16; c++)
          if (c != a && c != b)
            for (let d = 0; d <= 16; d++)
              if (a != d && b != d && c != d) {
                let hubs = [a, b, c, d],
                  f = fans.slice(),
                  used = (1 << a) | (1 << b) | (1 << c) | (1 << d);
                let t =
                  136 + b + c + hubs.reduce((s, x, i) => s + x * fans[i], 0);
                if (sem && (t - 120) % 16) continue;
                let W = sem ? (t - 120) / 16 : 1;
                let taken = 0;
                for (let h = 0; h < 3; h++) {
                  let x = hubs[h],
                    y = hubs[h + 1],
                    v = (sem ? x + y : Math.abs(x - y)) - W;
                  if (v < 0 || v >= 16 || taken & (1 << v)) {
                    taken = -1;
                    break;
                  }
                  taken |= 1 << v;
                }
                if (taken < 0) continue;
                function go(pos, u) {
                  while (pos >= 0 && (taken >> pos) & 1) pos--;
                  if (pos < 0) {
                    count++;
                    return;
                  }
                  let val = pos + W;
                  for (let h = 0; h < 4; h++)
                    if (f[h]) {
                      let x = sem ? val - hubs[h] : hubs[h] - val;
                      if (x >= 0 && x <= 16 && !((u >> x) & 1)) {
                        f[h]--;
                        go(pos - 1, u | (1 << x));
                        f[h]++;
                      }
                      if (!sem) {
                        x = hubs[h] + val;
                        if (x <= 16 && !((u >> x) & 1)) {
                          f[h]--;
                          go(pos - 1, u | (1 << x));
                          f[h]++;
                        }
                      }
                    }
                }
                go(15, used);
              }
  return count;
}

// With four spine vertices, fixing four middle leaves leaves nine for
// the two nonempty end fans. Order the ends to remove reflected duplicates.
const cases = [];
for (const a of process.argv.includes("--moves") ? [1, 2, 3, 4] : [2]) {
  for (const b of [2, 1, 3]) cases.push([a, b, 4 - b, 9 - a]);
}
for (const fans of cases) {
  const results = [false, true].map((sem) => {
    const first = count(fans, sem).res;
    if (first !== check(fans, sem)) throw Error("Counts disagree");
    return first;
  });
  console.log(fans.join(","), ...results);
}
