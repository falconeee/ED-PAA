## Part 2: time per phase and memory of each question

Environment: Apple M4, 16 GB of RAM, macOS, Python 3.12.3. Each row is one run of the folder's `executa.py` in its own
process (`time.perf_counter` per phase, peak memory from `ru_maxrss`). Repeated runs vary by about ±5%; the 20000-node
case varied more between sessions (v3 took 37 s in part 1's run and 44 s here).

To reproduce (≈ 10 min, including generating and deleting ≈ 4 GB of synthetic cases):

```
python3 experimentos.py                  # every section below
python3 experimentos.py questoes heap    # only some sections (questoes, maxheap, heap)
```

Phases: **reading** (in v3/v4 only the scan that builds the line index; weights are parsed inside Dijkstra),
**Dijkstra**, **sorting** (`ordemPorCusto`) and **writing** the output.

### Provided cases: part 1 and the version each question's `trab2.py` runs

| Case | Configuration | Reading | Dijkstra | Sorting | Writing | Total | Memory |
|---|---|---:|---:|---:|---:|---:|---:|
| medio_1 | p1 v3 | 115.27 ms | 2.24 s | 1.08 ms | 5.79 ms | 2.36 s | 20 MB |
| medio_1 | 2.1 v3 | 106.29 ms | 2.24 s | 1.06 ms | 5.54 ms | 2.35 s | 21 MB |
| medio_1 | 2.2 v3 Timsort | 106.24 ms | 2.22 s | 0.93 ms | 5.53 ms | 2.33 s | 20 MB |
| medio_1 | 2.2 v3 insertion | 106.49 ms | 2.21 s | 11.40 ms | 5.67 ms | 2.33 s | 20 MB |
| medio_1 | 2.3 v4 | 106.72 ms | 2.09 s | 1.05 ms | 5.59 ms | 2.20 s | 21 MB |
| medio_2 | p1 v3 | 118.12 ms | 2.26 s | 1.10 ms | 5.43 ms | 2.38 s | 20 MB |
| medio_2 | 2.1 v3 | 106.62 ms | 2.24 s | 1.07 ms | 5.30 ms | 2.36 s | 20 MB |
| medio_2 | 2.2 v3 Timsort | 105.77 ms | 2.22 s | 0.94 ms | 5.33 ms | 2.33 s | 20 MB |
| medio_2 | 2.2 v3 insertion | 104.78 ms | 2.21 s | 10.42 ms | 5.37 ms | 2.33 s | 20 MB |
| medio_2 | 2.3 v4 | 105.25 ms | 2.09 s | 1.09 ms | 5.49 ms | 2.20 s | 21 MB |
| medio_3 | p1 v3 | 118.20 ms | 2.26 s | 1.07 ms | 5.36 ms | 2.39 s | 20 MB |
| medio_3 | 2.1 v3 | 106.62 ms | 2.23 s | 1.07 ms | 5.27 ms | 2.35 s | 20 MB |
| medio_3 | 2.2 v3 Timsort | 106.80 ms | 2.22 s | 0.92 ms | 5.15 ms | 2.33 s | 20 MB |
| medio_3 | 2.2 v3 insertion | 105.43 ms | 2.23 s | 12.97 ms | 5.21 ms | 2.36 s | 21 MB |
| medio_3 | 2.3 v4 | 105.78 ms | 2.10 s | 1.04 ms | 5.22 ms | 2.21 s | 21 MB |
| medio_4 | p1 v3 | 181.28 ms | 3.21 s | 1.34 ms | 6.72 ms | 3.40 s | 23 MB |
| medio_4 | 2.1 v3 | 153.33 ms | 3.20 s | 1.39 ms | 6.88 ms | 3.36 s | 22 MB |
| medio_4 | 2.2 v3 Timsort | 152.47 ms | 3.19 s | 1.25 ms | 6.69 ms | 3.35 s | 21 MB |
| medio_4 | 2.2 v3 insertion | 153.53 ms | 3.17 s | 16.76 ms | 6.73 ms | 3.35 s | 21 MB |
| medio_4 | 2.3 v4 | 151.44 ms | 2.98 s | 1.30 ms | 6.51 ms | 3.14 s | 22 MB |
| pequeno_3 | p1 v3 | 7.24 ms | 89.08 ms | 0.17 ms | 1.20 ms | 97.69 ms | 16 MB |
| pequeno_3 | 2.1 v3 | 4.28 ms | 91.18 ms | 0.17 ms | 1.25 ms | 96.89 ms | 16 MB |
| pequeno_3 | 2.2 v3 Timsort | 4.28 ms | 90.23 ms | 0.18 ms | 1.26 ms | 95.95 ms | 16 MB |
| pequeno_3 | 2.2 v3 insertion | 4.26 ms | 89.90 ms | 0.42 ms | 1.24 ms | 95.83 ms | 16 MB |
| pequeno_3 | 2.3 v4 | 4.42 ms | 90.69 ms | 0.20 ms | 1.31 ms | 96.63 ms | 16 MB |
| pequeno_4 | p1 v3 | 6.78 ms | 89.67 ms | 0.17 ms | 1.08 ms | 97.70 ms | 16 MB |
| pequeno_4 | 2.1 v3 | 4.25 ms | 90.36 ms | 0.17 ms | 1.08 ms | 95.85 ms | 16 MB |
| pequeno_4 | 2.2 v3 Timsort | 4.47 ms | 91.67 ms | 0.19 ms | 1.13 ms | 97.46 ms | 16 MB |
| pequeno_4 | 2.2 v3 insertion | 4.38 ms | 88.49 ms | 0.49 ms | 1.09 ms | 94.45 ms | 16 MB |
| pequeno_4 | 2.3 v4 | 4.27 ms | 86.74 ms | 0.17 ms | 1.09 ms | 92.27 ms | 16 MB |

The cases with up to 100 nodes run in about 2 ms in every configuration.

- **2.1** costs nothing measurable: `_relaxa` only runs on the ~0.2% of edges where the cost improves or ties.
- **2.2:** the sorting phase goes from 1.08 ms (part 1, `sorted()` by `float`, O(V log V)) to 0.93 ms (Timsort over
  Dijkstra's closing order with integer keys). The lab 04 insertion sort is O(V + I) but runs in Python: 10–17 ms with
  I ≈ 21 000 inversions. Sorting is under 0.1% of the total in every case.
- **2.3:** the max-heap makes Dijkstra 6–7% faster than the vector scan on the medium cases.

### Question 2.3: adjacency list + max-heap (v1), vector scan (v3) and max-heap (v4)

| Case | Configuration | Reading | Dijkstra | Sorting | Writing | Total | Memory |
|---|---|---:|---:|---:|---:|---:|---:|
| medio_1 | 2.3 v1 | 3.54 s | 852.70 ms | 1.15 ms | 5.92 ms | 4.40 s | 2.75 GB |
| medio_1 | 2.3 v3 | 105.54 ms | 2.23 s | 1.02 ms | 5.56 ms | 2.34 s | 20 MB |
| medio_1 | 2.3 v4 | 105.59 ms | 2.08 s | 1.03 ms | 5.57 ms | 2.19 s | 21 MB |
| medio_2 | 2.3 v1 | 3.30 s | 886.84 ms | 1.15 ms | 5.86 ms | 4.19 s | 2.67 GB |
| medio_2 | 2.3 v3 | 105.78 ms | 2.23 s | 1.05 ms | 5.41 ms | 2.34 s | 20 MB |
| medio_2 | 2.3 v4 | 104.89 ms | 2.08 s | 1.06 ms | 5.39 ms | 2.20 s | 21 MB |
| medio_3 | 2.3 v1 | 3.32 s | 904.89 ms | 1.12 ms | 5.44 ms | 4.23 s | 2.57 GB |
| medio_3 | 2.3 v3 | 105.57 ms | 2.24 s | 1.02 ms | 5.13 ms | 2.35 s | 21 MB |
| medio_3 | 2.3 v4 | 104.65 ms | 2.09 s | 1.02 ms | 5.15 ms | 2.21 s | 21 MB |
| medio_4 | 2.3 v1 | 5.20 s | 1.45 s | 1.42 ms | 6.68 ms | 6.66 s | 3.09 GB |
| medio_4 | 2.3 v3 | 151.82 ms | 3.21 s | 1.30 ms | 6.45 ms | 3.37 s | 22 MB |
| medio_4 | 2.3 v4 | 150.18 ms | 2.98 s | 1.35 ms | 6.65 ms | 3.13 s | 22 MB |
| sintetico_10000 | 2.3 v3 | 418.10 ms | 8.74 s | 2.32 ms | 12.27 ms | 9.18 s | 25 MB |
| sintetico_10000 | 2.3 v4 | 416.03 ms | 8.15 s | 2.40 ms | 12.50 ms | 8.58 s | 26 MB |
| sintetico_20000 | 2.3 v3 | 2.17 s | 44.03 s | 5.17 ms | 27.04 ms | 46.23 s | 37 MB |
| sintetico_20000 | 2.3 v4 | 2.16 s | 38.87 s | 5.14 ms | 26.29 ms | 41.06 s | 33 MB |

The synthetic cases come from `../p1/geraCaso.py` (seed 2026), like the medium ones. v1 does not run on them, because
it needs about 110 bytes per edge (part 1). The v1 memory figures are underestimated by macOS memory compression
(see `../p1/results.md`).

The gain of v4 over v3 grows with V: −7% (5000), −7% (10000), −12% (20000). The `min()` scan costs O(V) per closed node,
O(V²) in total, while the heap work is O((V + K) log V). Reading and relaxing the lines, Θ(V²), is the same in both
and dominates.

### Question 2.3: operations Dijkstra performs on the max-heap (v4)

| Case | V | E (edges) | insere | aumentaPrioridade | removeMax | K / E |
|---|---:|---:|---:|---:|---:|---:|
| medio_1 | 5000 | 23795458 | 5000 | 33550 | 5000 | 0.0016 |
| medio_2 | 5000 | 23796772 | 5000 | 33661 | 5000 | 0.0016 |
| medio_3 | 5000 | 23796502 | 5000 | 32997 | 5000 | 0.0016 |
| medio_4 | 6000 | 34273941 | 6000 | 40885 | 6000 | 0.0014 |
| pequeno_1 | 100 | 9396 | 100 | 299 | 100 | 0.0425 |
| pequeno_2 | 100 | 9464 | 100 | 303 | 100 | 0.0426 |
| pequeno_3 | 1000 | 950594 | 1000 | 5370 | 1000 | 0.0067 |
| pequeno_4 | 1000 | 950992 | 1000 | 5287 | 1000 | 0.0066 |

K = `insere` + `aumentaPrioridade` = relaxations that lower a distance. K/V is 4.0 for 100 nodes, 6.3 for 1000 and 7.7 for
5000, close to ln V (4.6, 6.9 and 8.5), which is what random weights predict. So the O(K log V) term stays far below the V² of reading the
lines, and the worst case O(V² log V) (K = E) does not happen on these inputs.
