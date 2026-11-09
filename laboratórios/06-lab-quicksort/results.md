## Quick sort: sorting times

Environment: Apple M4, Python 3.12.3. Each time is one run of `cliente.py` and measures
only the sort (`time.perf_counter` around `sort(a, 0, N-1)`), without reading the
input. Repeating measurements, the noise is around ±5% (v4 on the 10M `unif_rand`
gave 18.74 s, 15.97 s and 15.95 s in three runs of the same script).

To reproduce (everything takes ≈ 12 min):

```
python3 experimentos.py                      # every section below
python3 experimentos.py versoes 3way         # only some sections (cutoff, versoes, merge, 3way)
python3 cliente.py 1000000 v4 < input/unif_rand/1000000.txt > /dev/null
```

| Version | Description |
|---|---|
| v1 | recursive top-down, no optimizations (pivot `a[lo]`) |
| v2 | top-down + cut-off to insertion sort |
| v3 | top-down + median of 3 |
| v4 | top-down + cut-off + median of 3 |
| v5 | non-recursive (explicit stack in a `list`, slide 25), no optimizations |
| v6 | non-recursive + cut-off + median of 3 |
| v7 | v4 + shuffling the input |
| v8 | top-down with Dijkstra's 3-way partitioning |

No version shuffles the input, except v7.

Two implementation details:

- The `partition` on slide 10 does not advance `i` and `j` after the swap. With keys equal to the
  pivot (`[5, 5, 5]`), both scans stop at the same place forever. I fixed it by
  advancing the indices before each scan, as in Sedgewick.
- `median_of_3` uses positions `lo`, middle and `hi` (without a shuffle there are no "3 random
  keys") and sorts those 3 keys in place before returning the median's index.
  The first version I wrote only returned the index, without touching the keys, and was
  quadratic on the reversed input (v3 with 100K: 59 s, ≈ N/8 comparisons per item).
  After the 1st partition, the left sub-array becomes `[max, 1, 2, …, max-1]` and the
  sample (max, middle, 2nd max) always picks the 2nd largest as the pivot. With the 3 keys
  sorted in place, that pattern disappears.

### Choosing the cut-off (`unif_rand`)

| cut-off | v2, 100K | v2, 1M | v4, 100K | v4, 1M | v6, 100K | v6, 1M |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 107.5 ms | 1.34 s | 116.1 ms | 1.40 s | 116.6 ms | 1.44 s |
| 2 | 104.9 ms | 1.30 s | 106.2 ms | 1.29 s | 107.0 ms | 1.31 s |
| 4 | 103.2 ms | 1.29 s | 100.6 ms | 1.24 s | 100.9 ms | 1.25 s |
| 6 | 100.9 ms | 1.26 s | 97.6 ms | 1.21 s | 98.0 ms | 1.22 s |
| 8 | 97.0 ms | 1.27 s | 95.4 ms | 1.18 s | 97.0 ms | 1.20 s |
| 10 | 100.5 ms | 1.25 s | 96.1 ms | 1.19 s | 96.3 ms | 1.21 s |
| 12 | 105.7 ms | 1.33 s | 94.9 ms | 1.21 s | 96.3 ms | 1.43 s |
| 16 | 101.3 ms | 1.28 s | 95.6 ms | 1.19 s | 95.9 ms | 1.19 s |
| 20 | 100.5 ms | 1.25 s | 96.9 ms | 1.19 s | 97.3 ms | 1.22 s |
| 24 | 101.7 ms | 1.29 s | 98.0 ms | 1.21 s | 98.7 ms | 1.29 s |
| 32 | 106.8 ms | 1.30 s | 102.0 ms | 1.25 s | 102.3 ms | 1.26 s |
| 48 | 116.3 ms | 1.41 s | 110.3 ms | 1.35 s | 135.2 ms | 1.50 s |
| 64 | 128.0 ms | 1.54 s | 121.5 ms | 1.49 s | 126.0 ms | 1.48 s |

The time drops until cut-off ≈ 6, stays on a plateau between 8 and 20 (the differences there are
within the noise) and rises from ≈ 32 on, when insertion sort's quadratic cost
starts to weigh in. v6's 1.43 s with cut-off 12 at 1M is off the curve and is noise: at
100K, the same cut-off gave 96.3 ms. I chose `CUTOFF = 8` (a constant in `sorts.py`, overridden by
`--cutoff`): it is v4's best value at 1M and sits on the plateau of all three versions. It is the same
value as for merge sort and is close to the ≈ 10 on slide 23.

As with merge sort, cut-off = 1 is slower than having no cut-off (v2 with cut-off 1:
1.34 s, v1: 1.24 s). Each leaf of the recursion calls `insertion_sort` for nothing.

### Times

"quadratic" = went over the 20 s limit already at 100K. In those cases the script measures
N = 2500, 5000 and 10000 (the start of the 100K file), and the time quadruples every time
N doubles (ratios between 3.8 and 4.2).

N = 10M

| Version | `unif_rand` | `sorted` | `reverse_sorted` | `nearly_sorted` |
|---|---:|---:|---:|---:|
| v1 | 16.65 s | quadratic | quadratic | quadratic |
| v2 | 16.44 s | quadratic | quadratic | quadratic |
| v3 | 17.46 s | 9.78 s | 10.40 s | 10.35 s |
| v4 | 16.0 – 18.7 s | 8.42 s | 8.76 s | 8.63 s |
| v5 | 18.65 s | quadratic | quadratic | quadratic |
| v6 | 15.96 s | 8.38 s | 8.56 s | 8.69 s |
| v7 | 20.79 s | 12.39 s | 12.67 s | 13.16 s |

At 10M, v4 and v6 are within 3% of each other on every input, that is, within the
noise. On `unif_rand`, v1, v2, v4 and v6 all fall between 16 and 19 s, and a single run
is not enough to rank them.

N = 1M

| Version | `unif_rand` | `sorted` | `reverse_sorted` | `nearly_sorted` |
|---|---:|---:|---:|---:|
| v1 | 1.24 s | quadratic | quadratic | quadratic |
| v2 | 1.34 s | quadratic | quadratic | quadratic |
| v3 | 1.32 s | 865.4 ms | 856.2 ms | 859.8 ms |
| v4 | 1.17 s | 708.1 ms | 796.3 ms | 736.7 ms |
| v5 | 1.33 s | quadratic | quadratic | quadratic |
| v6 | 1.25 s | 711.6 ms | 741.9 ms | 743.8 ms |
| v7 | 1.51 s | 1.05 s | 1.04 s | 1.03 s |

N = 100K

| Version | `unif_rand` | `sorted` | `reverse_sorted` | `nearly_sorted` |
|---|---:|---:|---:|---:|
| v1 | 98.9 ms | quadratic | quadratic | quadratic |
| v2 | 98.2 ms | quadratic | quadratic | quadratic |
| v3 | 106.9 ms | 81.7 ms | 84.6 ms | 81.6 ms |
| v4 | 95.5 ms | 62.3 ms | 67.4 ms | 65.4 ms |
| v5 | 106.9 ms | quadratic | quadratic | quadratic |
| v6 | 96.2 ms | 62.8 ms | 64.6 ms | 65.5 ms |
| v7 | 123.1 ms | 92.4 ms | 92.5 ms | 90.6 ms |

Quadratic cases measured at small N (`sorted`):

| Version | N = 2500 | N = 5000 | N = 10000 |
|---|---:|---:|---:|
| v1 | 139.0 ms | 567.6 ms (×4.1) | 2.24 s (×3.9) |
| v2 | 144.6 ms | 575.1 ms (×4.0) | 2.24 s (×3.9) |
| v5 | 94.7 ms | 378.7 ms (×4.0) | 1.53 s (×4.0) |

Extrapolating v1 (×100 for every ×10 in N): ≈ 3.7 min at 100K, ≈ 6 h at 1M and
≈ 26 days at 10M. Versus 8.4 s for v4.

### Comparisons and swaps per item (N = 1M)

Calls to `less` and `exch` made in `sorts.py`. The comparisons inside `compexch`
(insertion sort's sentinel pass and median of 3) are not counted. For reference,
lg(10⁶) ≈ 19.9 and 1.39 lg N ≈ 27.7.

| Version | `unif_rand` less | `unif_rand` exch | `sorted` less | `sorted` exch | `few_uniq` less | `few_uniq` exch |
|---|---:|---:|---:|---:|---:|---:|
| v1 | 25.73 | 4.68 | — | — | 21.18 | 7.59 |
| v3 | 22.43 | 5.18 | 19.00 | 1.05 | 19.90 | 8.25 |
| v4 | 21.56 | 4.30 | 17.61 | 0.26 | 18.76 | 6.97 |
| v7 | 21.56 | 5.30 | 17.61 | 1.26 | 18.76 | 7.97 |
| v8 | 37.99 | 24.24 | — | — | 12.20 | 6.95 |

(`few_uniq` here = the first 1M items of `10M_const_keys_unif_rand.txt`, keys from 0 to 99.
v7's swaps include the shuffle's N swaps.)

## Analysis of the 7 versions

v1 (no optimizations). On random input it does well: 1.24 s at 1M, with 25.7
comparisons per item, a bit below 1.39 N lg N. On the other three inputs it is
quadratic. With pivot `a[lo]`, the sorted input (and the reversed one, after the first
step) always puts the pivot at an extreme. Each partition removes a single item, the
recursion reaches depth N (the client needs to raise Python's `recursionlimit`)
and the cost goes to ~½N². The nearly sorted input falls into this too, because the first item of each
sub-array is almost always one of the smallest. It is exactly the case slide 11's shuffle
exists to avoid.

Cut-off (v1 → v2). On its own, the gain is small: on random input v2 ties with v1
(1.24–1.34 s at 1M, within the noise). Compared with the same version with cut-off = 1, the
gain is ≈ 6%. As with merge sort, what improves is removing the bottom layers of the recursion,
not doing fewer comparisons. The cut-off does not fix the quadratic case: the problem is
in the top partitions, not in the small sub-arrays.

Median of 3 (v1 → v3). This is the optimization that changes the result the most. On the sorted,
reversed and nearly sorted inputs, the median of `lo`, middle and `hi` is the *exact* median of the
sub-array, and quick sort hits its best case: partitions in half and almost no
swaps (1.05 per item on sorted). These inputs become faster than the random one
(9.8 s vs 17.5 s at 10M). On random input, v3 does 13% fewer comparisons than v1
(22.4 vs 25.7 per item, close to slide 24's 14%) and 11% more swaps. Even so it is
≈ 6% *slower* than v1 (1.32 s vs 1.24 s at 1M): in Python, the 3 `compexch` calls
per partition cost more than the comparisons saved, especially in the
thousands of small sub-arrays.

Cut-off + median of 3 (v4). The two optimizations complement each other. The cut-off removes
exactly the small sub-arrays, where median of 3 weighs the most (v3 → v4: 1.32 s →
1.17 s at 1M, −11%). Median of 3 guarantees good partitions on inputs with existing order.
v4 and v6 (both with cut-off and median of 3) share the best times on every
input and size, with differences within the noise.

Recursive vs non-recursive (v1–v4 vs v5–v6). With the stack in a Python `list`, the
non-recursive version costs a bit more than the recursive one: v5 vs v1 at 1M = 1.33 s vs 1.24 s
(+7%), and v6 ties with v4. The stack's advantage is structural: by pushing the
larger sub-array and processing the smaller one first, it never exceeds lg N pairs, while
v1 reaches depth N in the bad cases and only works because the client raises the recursion
limit. But this does not change the complexity: v5 is still quadratic on the same
inputs as v1. With median of 3, the recursion is already shallow (≈ 2 lg N), and the stack
brings no gain, though it does not hurt either.

Shuffle (v4 → v7). The shuffle alone costs ≈ 4.1 s at 10M (one call to
`random.randint` and one swap per item). On random input, v7 is 10–30% slower than
v4 with no gain at all, since the input was already random. On the sorted inputs, it loses
≈ 47% (12.4 s vs 8.4 s at 10M): the shuffle destroys exactly the order that put
median of 3 in its best case and turns the best case into the average case.

### Did any stand out? Which one would I choose?

The versions without median of 3 (v1, v2, v5) stand out negatively: they become unusable
(quadratic) on 3 of the 4 input types, even with only 100K items. Median of 3 is
the optimization that matters most: it turns the worst case into the best case.

I would choose Version 4 (top-down + cut-off + median of 3):

- it has the best time, tied with v6, on every input and size;
- it is O(N lg N) on all 4 inputs, and on the ones that already have order it is even faster than on
  random input;
- it is in-place and does not depend on a random generator;
- of the two tied versions, v4 is the simpler one, and the recursion depth stays at
  ≈ 2 lg N on the tested inputs. v6 would be the choice if an O(lg N) stack had to be *guaranteed*
  even on adversarial inputs, since it costs the same.

### Why is Version 7 not used in practice?

- It is expensive and brings no gain on common inputs. Generating N random numbers and doing
  N swaps is an entire extra pass over the array (≈ 4 s out of 16–20 s at 10M). On
  random input, that cost buys nothing.
- It throws away the order that already exists. Real data often comes already sorted or nearly
  sorted. With median of 3, that is the best case, and the shuffle turns it into the average
  case (+47% time).
- Median of 3 already protects against the common patterns (sorted, reversed, nearly
  sorted), which are exactly the ones that make naive quick sort quadratic. Inputs that
  defeat median of 3 do exist (like the `[max, 1, 2, …]` pattern seen above), but they are
  constructed and rare.
- Non-determinism. The time varies between runs on the same input, which makes
  testing and debugging harder.
- When a worst-case guarantee is wanted, there are cheaper solutions: choosing the pivot
  at random only within each partition (slide 14) or *introsort*, which switches to heap
  sort when the recursion gets too deep (used in C++'s `std::sort`).

## Quick sort vs. merge sort (N = 10M)

The best quick sort (v4, cut-off 8) against the best merge sort from the previous lab (v4: top-down
+ cut-off 8 + merge skip), run one after the other by the same script.

| Input | quick sort v4 | merge sort v4 | faster |
|---|---:|---:|---|
| `unif_rand` | 15.97 s | 21.58 s | quick, −26% |
| `sorted` | 8.33 s | 1.39 s | merge, 6.0× |
| `reverse_sorted` | 8.53 s | 13.73 s | quick, −38% |
| `nearly_sorted` | 8.63 s | 2.37 s | merge, 3.6× |

There is no absolute winner. It depends on the input and on what the application
needs:

- On inputs without existing order (random and reversed), quick sort wins comfortably,
  even doing more comparisons (21.6 vs ≈ 19.5 per item). It moves far less data: ≈ 4.3
  swaps per item, versus copying every item to `aux` and back at each level
  of merge sort. This is the advantage cited on slide 21.
- On sorted or nearly sorted inputs, merge sort with merge skip becomes almost
  linear (≈ N comparisons) and wins by 4–6×. Quick sort still does ~N lg N
  comparisons to partition, even while swapping almost nothing.
- Beyond time: merge sort is stable and has a guaranteed N lg N worst case, but uses
  N extra memory. Quick sort is in-place, but it is not stable and has a quadratic
  worst case (rare with median of 3, but possible).

In practice, the choice follows these criteria. That is why Java uses dual-pivot quick
sort for primitive types and Timsort (an adaptive merge sort variant) for objects
(slide 42). Python's own `sorted` is also Timsort.

## Dijkstra 3-way partitioning (Version 8, N = 10M)

| Input | v8 (3-way) | v4 | faster |
|---|---:|---:|---|
| `unif_rand/10000000.txt` | 30.72 s | 15.95 s | v4, 1.9× |
| `few_uniq/10M_const_keys_unif_rand.txt` | 5.77 s | 11.23 s | v8, 1.9× |

Random input: v4 wins. With (almost all) distinct keys, the range of keys
equal to the pivot has a single item, and 3-way becomes a plain quick sort with a more
expensive loop:

- 38 comparisons per item versus v4's 21.6. Each item larger than the pivot costs two
  `less` calls (`a[i] < v` and `v < a[i]`), and v8 has no median of 3 to improve the pivot.
- 24 swaps per item versus 4.3. Dijkstra's scheme swaps *every* item different from the
  pivot (the smaller ones with `lt`, the larger ones with `gt`). Sedgewick's partitioning only swaps
  pairs that are on the wrong side. This is the problem Bentley-McIlroy 3-way solves
  (slide 39).
- It has no cut-off either.

Input with few distinct keys (0 to 99): v8 wins. Each partition puts
all ≈ 100K copies of the pivot in their final position at once, and they are never
touched again. With only 100 distinct keys, the recursion ends in ≈ lg 100 ≈ 7 levels instead of
lg N ≈ 23. Comparisons drop from 37.99 to 12.20 per item, close to the lower bound
lg(N! / ∏ xᵢ!) ≈ N lg 100 ≈ 6.6 N on slide 37. The cost becomes proportional to
N · lg(number of distinct keys), not to N lg N.

v4 does not become quadratic on this input: since the scans stop on equal keys
(slide 31), a sub-array of equal keys is split in half. It is even faster
than on random input (11.2 s vs 16.0 s). But it still partitions whole sub-arrays of
equal keys, swapping them among themselves for no reason, down to the cut-off. That is why it needs
twice v8's time.

Summary: 3-way only pays off when there are many duplicate keys. That is why
system sorts use variants that cost little when the keys are distinct
(Bentley-McIlroy, dual-pivot with a fallback to Dijkstra when p1 = p2, slides 39–40),
to get the best of both cases.
