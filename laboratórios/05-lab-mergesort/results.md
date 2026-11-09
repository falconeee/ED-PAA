## Merge sort: sorting times

Environment: Apple M4, Python 3.12.3. Each time is the **median of 5 runs** of
`cliente.py` and measures only the sort (`time.perf_counter` around `sort(a, 0, N-1)`),
without reading the input. The 10M inputs mentioned in the lab handout are not in
`input/`, so I only measured 100K and 1M.

To reproduce:

```
python3 cliente.py 1000000 v4 < input/unif_rand/1000000.txt > /dev/null
python3 experimentos.py cutoff v2 unif_rand   # cut-off sweep
python3 experimentos.py versoes               # tables below
```

| Version | Description |
|---|---|
| v1 | recursive top-down, no optimizations |
| v2 | top-down + cut-off to insertion sort |
| v3 | top-down + merge skip |
| v4 | top-down + cut-off + merge skip |
| v5 | bottom-up, no optimizations |
| v6 | bottom-up + cut-off (blocks of `CUTOFF` items sorted with insertion sort before the merge passes) |
| v7 | bottom-up + cut-off + merge skip |

### Choosing the cut-off (`unif_rand`)

| cut-off | v2, 100K | v2, 1M | v6, 100K | v6, 1M |
|---:|---:|---:|---:|---:|
| 1 | 145.7 ms | 1.85 s | 148.3 ms | 1.81 s |
| 2 | 137.0 ms | 1.67 s | 132.0 ms | 1.62 s |
| 3 | 124.3 ms | 1.58 s | 130.0 ms | 1.62 s |
| 4 | 123.3 ms | 1.51 s | 123.3 ms | 1.54 s |
| 5 | 122.9 ms | 1.51 s | 121.6 ms | 1.56 s |
| 6 | 119.7 ms | 1.51 s | 124.2 ms | 1.56 s |
| 7 | 119.7 ms | 1.50 s | 117.7 ms | 1.59 s |
| **8** | **118.9 ms** | **1.49 s** | **118.7 ms** | **1.50 s** |
| 10 | 118.8 ms | 1.49 s | 118.2 ms | 1.53 s |
| 12 | 117.9 ms | 1.49 s | 123.2 ms | 1.55 s |
| 14 | 119.2 ms | 1.54 s | 117.9 ms | 1.59 s |
| 16 | 120.5 ms | 1.56 s | 121.4 ms | 1.53 s |
| 20 | 120.1 ms | 1.59 s | 122.9 ms | 1.57 s |
| 24 | 131.9 ms | 1.50 s | 128.9 ms | 1.61 s |
| 32 | 125.3 ms | 1.59 s | 132.7 ms | 1.64 s |
| 48 | 127.9 ms | 1.62 s | 151.2 ms | 1.85 s |
| 64 | 147.6 ms | 1.91 s | 163.1 ms | 1.95 s |

The time drops quickly up to cut-off ≈ 6, stays on a plateau between **8 and 12** (the differences
there are smaller than the measurement noise) and rises again from ≈ 24 on, when the
quadratic cost of insertion sort starts to dominate. I chose **`CUTOFF = 8`**
(a constant in `sorts.py`, overridden by `--cutoff`): it is the best value shared by the
top-down and bottom-up versions at 1M, and it is close to the ≈ 10 suggested on slide 15.

Note: cut-off = 1 is *slower* than v1 (1.85 s vs 1.62 s), even though it sorts the
same way. With cut-off 1, each leaf of the recursion calls `insertion_sort` for nothing, which
adds N extra function calls.

### Times, N = 1M

| Version | `unif_rand` | `sorted` | `reverse_sorted` | `nearly_sorted` |
|---|---:|---:|---:|---:|
| v1 | 1.62 s | 1.23 s | 1.26 s | 1.25 s |
| v2 | **1.48 s** | 1.03 s | **1.20 s** | 1.03 s |
| v3 | 1.59 s | **103.8 ms** | 1.29 s | **197.8 ms** |
| v4 | **1.48 s** | 131.3 ms | **1.20 s** | 215.7 ms |
| v5 | 1.65 s | 1.25 s | 1.26 s | 1.25 s |
| v6 | 1.51 s | 1.04 s | 1.21 s | 1.05 s |
| v7 | 1.50 s | 134.4 ms | 1.22 s | 214.7 ms |

### Times, N = 100K

| Version | `unif_rand` | `sorted` | `reverse_sorted` | `nearly_sorted` |
|---|---:|---:|---:|---:|
| v1 | 132.6 ms | 106.7 ms | 107.9 ms | 107.2 ms |
| v2 | **118.0 ms** | 87.6 ms | **101.0 ms** | 89.2 ms |
| v3 | 128.1 ms | **10.3 ms** | 110.9 ms | **17.6 ms** |
| v4 | 119.1 ms | 13.4 ms | 101.5 ms | 20.0 ms |
| v5 | 133.8 ms | 108.2 ms | 109.4 ms | 108.4 ms |
| v6 | 119.9 ms | 89.6 ms | 104.9 ms | 87.9 ms |
| v7 | 119.4 ms | 12.8 ms | 104.2 ms | 19.4 ms |

### Comparisons per item (calls to `less` / N, N = 1M, cut-off 8)

For reference, lg(10⁶) ≈ 19.9.

| Version | `unif_rand` | `sorted` | `reverse_sorted` | `nearly_sorted` |
|---|---:|---:|---:|---:|
| v1 | 18.67 | 10.07 | 9.89 | 10.13 |
| v2 | 19.38 | 10.15 | 12.53 | 10.23 |
| v3 | 19.32 | 1.00 | 10.88 | 1.88 |
| v4 | 19.51 | 1.74 | 12.66 | 2.53 |
| v5 | 18.72 | 10.10 | 9.89 | 10.17 |
| v6 | 19.47 | 10.22 | 12.63 | 10.30 |
| v7 | 19.59 | 1.75 | 12.76 | 2.55 |

## Analysis

**Cut-off (v1 → v2).** Reduces the time on every input: about 9% on the
random one, 5% on the reversed one and 16 to 18% on the sorted and nearly sorted ones. The gain does *not* come
from doing fewer comparisons. v2 does even more (19.38 versus 18.67 per item on
random, 12.5 versus 9.9 on reversed, where each block is insertion sort's worst
case). The gain comes from removing the bottom layers of the recursion: they are many
function calls and many copies to `aux` to move very few items, and insertion
sort's inner loop is cheaper per item than merge.

**Merge skip (v1 → v3).** This is the optimization that stands out most, but only on inputs with
existing order. On the **sorted** input, v3 does exactly N − 1 comparisons (1.00 per item):
every merge is skipped and the algorithm becomes **linear**, 12× faster than v1 (1.23 s →
104 ms). On the **nearly sorted** input, it is 6× faster (1.25 s → 198 ms). On random input the
test almost never fires and the gain is negligible (≈ 2%). On the **reversed** input it never
fires: it costs one extra comparison per merge (9.89 → 10.88 per item) and v3 is ≈ 2%
*slower* than v1. In other words, the worst-case cost is small and the best-case gain
is large.

**Cut-off + merge skip (v4).** Combines both gains where they do not compete:
it ties with v2 on random and reversed input (the best times) and inherits v3's
near-linear behavior on sorted inputs. There is a curious effect: on sorted and
nearly sorted input, v4 is **slower than v3** (131 ms vs 104 ms). With merge skip,
the bottom layers of the recursion already cost only one comparison per node. The cut-off replaces them
with an insertion sort that, because of the sentinel pass (`compexch` from `hi` down to
`lo`), does ≈ 1.6 comparisons per item even on already sorted blocks (1.74 vs 1.00 per
item in total). Here the cut-off adds work instead of removing it.

**Top-down vs bottom-up (v1–v4 vs v5–v7).** In practice, they tie: the differences
between v1/v5, v2/v6 and v4/v7 are up to ≈ 2%, within the noise, with a slight
edge for top-down on random input (1.62 s vs 1.65 s without optimizations). The comparison
counts are also practically identical. In CPython, the dominant cost is in the
per-item operations inside `merge`, which are the same in both versions. The recursion
overhead (≈ 2N calls) is small next to merge's ≈ N lg N operations. That is why
the bottom-up disadvantage mentioned on slide 19 does not show up here. The same
optimizations work equally well bottom-up: v6's cut-off has the same optimal
plateau, and v7 behaves like v4.

**Stability.** All 7 versions are stable with any cut-off (verified with
tests with repeated keys): merge takes from the left half on ties, and the
insertion sort from the previous lab only swaps on a strict `less`.

### Did any stand out? Which one would I choose?

The versions with **merge skip (v3, v4, v7)** stand out a lot on sorted
and nearly sorted inputs: they are 6 to 12× faster, and the cost drops from ~N lg N to ~N. On
inputs without existing order, the **cut-off** stands out, with a modest but
consistent gain of 5 to 9%.

I would choose **Version 4** (top-down + cut-off + merge skip):

- it has the best time (tied) on the random and reversed inputs, where merge skip
  does not help and the cut-off makes a difference;
- on sorted and nearly sorted inputs it is within ≈ 20–30 ms of v3 at 1M, but still
  6 to 9× faster than v1. v3, on the other hand, loses ≈ 7% to v4 on the random and
  reversed cases, which are the most common;
- the worst case is still O(N lg N), and merge skip costs at most one comparison per
  merge;
- v7 performs the same, but v4 has simpler code and matches the
  classic implementation on slide 16. The recursion depth (lg N ≈ 20) is not a
  problem, so there is no reason to prefer bottom-up.

If the application knew that the inputs are almost always sorted, v3 would be better. The
idea of exploiting the order already present in the input leads to natural merge sort and Timsort
(slides 21–22).
