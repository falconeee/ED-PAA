## Version 2: what is the ideal cut-off value?

8. Varying the cut-off from 1 to 64 on the random input (100K and 1M), the time drops until
≈ 6, stays on a plateau between 8 and 20 (differences within the noise) and rises again from
≈ 32 on, when insertion sort's quadratic cost starts to weigh in. 8 was v4's best value
at 1M (1.18 s, versus 1.40 s with cut-off 1) and sits on the plateau of versions v2, v4 and v6.

## Section 3: did any version stand out?

Yes, in both directions.

- Negatively: v1, v2 and v5, the versions without median of 3. They are quadratic on the
  sorted, reversed and nearly sorted inputs: the time quadruples every time N doubles.
  With 10K sorted items, v1 already takes 2.24 s. Extrapolating, it would be ≈ 6 h at 1M and
  ≈ 26 days at 10M. The pivot `a[lo]` is always an extreme on these inputs, so each
  partition separates a single item and the recursion reaches depth N. The cut-off
  (v2) does not help, because the problem is in the top partitions, not in the small
  sub-arrays.
- Positively: median of 3 (v3, v4, v6). It turns the worst case into the best
  case: on inputs with existing order, the median of `lo`, middle and `hi` is the exact median
  of the sub-array, and those inputs become faster than the random one (8.4 s versus
  16–18 s at 10M). On random input, median of 3 cuts comparisons by 13% (25.7 → 22.4
  per item, close to slide 24's 14%).

## Section 3: which version would you choose and why?

Version 4 (top-down + cut-off + median of 3):

- it has the best time on every input and size, tied with v6 (differences
  below 3% at 10M, within the noise);
- it is O(N lg N) on all four input types, and on inputs with existing order it is even
  faster;
- the two optimizations complement each other. Median of 3 guarantees good pivots, but costs 3
  `compexch` calls per partition. The cut-off removes exactly the thousands of small
  sub-arrays where that cost weighs the most (v3 → v4: 1.32 s → 1.17 s at 1M);
- it is in-place and deterministic. Of the two tied versions, it is the simpler one: with median of
  3, the recursion is already shallow (≈ 2 lg N), and v6's explicit stack brings no gain. v6
  would be the choice if an O(lg N) stack had to be guaranteed.

## Section 3: why is Version 7 not used in practice?

- It is expensive and gains nothing on common inputs. The shuffle alone takes ≈ 4 s at 10M
  (N calls to `random.randint` plus N swaps). On random input v7 is 10–30%
  slower than v4 with no benefit at all, because the input was already random.
- It destroys the order that already exists. Real data often arrives sorted or nearly
  sorted. With median of 3, that is the best case, and the shuffle turns it into the average
  case: on the 10M sorted input, 12.4 s versus 8.4 s (+47%).
- Median of 3 already protects against the patterns that defeat naive quick sort
  (sorted, reversed, nearly sorted). The inputs that still defeat median of 3 are
  built on purpose and rare here.
- Non-determinism. The time changes from one run to another on the same input, which
  gets in the way of testing and debugging.

## Section 4: quick sort vs. merge sort with 10M. Can a best one be chosen?

| Input | quick sort v4 | merge sort v4 (lab 05) | faster |
|---|---:|---:|---|
| `unif_rand` | 15.97 s | 21.58 s | quick, −26% |
| `sorted` | 8.33 s | 1.39 s | merge, 6.0× |
| `reverse_sorted` | 8.53 s | 13.73 s | quick, −38% |
| `nearly_sorted` | 8.63 s | 2.37 s | merge, 3.6× |

No absolute best can be chosen. The winner depends on the input and on the
application's requirements:

- Without existing order (random, reversed): quick sort wins. It does more comparisons
  (21.6 versus ≈ 19.5 per item), but moves much less data: ≈ 4.3 swaps per item, versus
  copying the whole array to `aux` and back at each level of merge sort.
- With existing order (sorted, nearly sorted): merge sort wins by 4–6×. With merge
  skip, it becomes almost linear (≈ N comparisons). Quick sort still does ~N lg N
  comparisons to partition, even while swapping almost nothing.
- Beyond time: merge sort is stable, has a guaranteed N lg N worst case and uses
  N extra memory. Quick sort is in-place, is not stable and has a quadratic
  worst case (rare with median of 3, but possible).

The choice depends on the requirements.

## Section 5: Version 8 vs. the best version on the 10M random input

| Input | v8 (Dijkstra 3-way) | v4 |
|---|---:|---:|
| `unif_rand/10000000.txt` | 30.72 s | 15.95 s |

v4 was better, ≈ 1.9× faster. With practically all keys distinct, the range
of keys equal to the pivot has a single item, and 3-way has nothing to group. All that is left is the
loop's extra cost:

- 38 comparisons per item versus v4's 21.6. Every item larger than the pivot costs two
  `less` calls (`a[i] < v` and then `v < a[i]`), and v8 has no median of 3 to pick a
  better pivot.
- 24 swaps per item versus 4.3. Dijkstra's scheme swaps *every* item different from the
  pivot, while v4's partitioning only swaps the pairs that are on the wrong side. This is the
  flaw that Bentley-McIlroy 3-way fixes (slide 39).
- v8 also has no cut-off for the small sub-arrays.

## Section 5: and on the `few_uniq/10M_const_keys_unif_rand.txt` input? What changed?

| Input | v8 (Dijkstra 3-way) | v4 |
|---|---:|---:|
| `few_uniq/10M_const_keys_unif_rand.txt` | 5.77 s | 11.23 s |

The situation flipped: v8 was ≈ 1.9× faster. What changed was the number of
distinct keys, only 100 (0 to 99), each repeated ≈ 100K times:

- Each 3-way partition puts all ≈ 100K copies of the pivot in their final position at
  once, and they are not touched again. The recursion only continues on the smaller and
  larger keys and ends in ≈ lg 100 ≈ 7 levels, instead of lg N ≈ 23.
- Comparisons drop from 38 to 12.2 per item. The cost becomes proportional to
  N · lg(number of distinct keys), not to N lg N.
- v4 does not become quadratic, because the scans stop on equal keys and a
  sub-array of equal keys is split in half. It is even faster than on the
  random input. But it keeps partitioning, and swapping among themselves, whole sub-arrays of equal keys down to the cut-off,
  which is why it takes twice v8's time.

3-way only pays off with many duplicate keys.
