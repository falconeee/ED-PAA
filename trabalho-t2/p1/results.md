## Dijkstra: time and memory of versions v1, v2 and v3

Environment: Apple M4, 16 GB of RAM (the same as the grading machine in the statement), macOS, Python 3.12.3.
Each value comes from one run of `executa.py` in its own process. Time is measured with `time.perf_counter`
and peak memory with `resource.getrusage` (`ru_maxrss`). Repeated runs vary by about ±5% in time.

To reproduce (everything takes ≈ 5 min, plus ≈ 4 min to generate the synthetic cases the first time):

```
python3 experimentos.py                      # every section below
python3 experimentos.py fornecidos memoria   # only some sections (fornecidos, grandes, memoria)
python3 executa.py v3 ../enunciado/casos_teste_v3/caso_teste_medio_1.txt saida.txt
```

| Version | Graph in memory | Dijkstra |
|---|---|---|
| v1 | adjacency list of `(v, w)` tuples | indexed binary heap, O(E log V) |
| v2 | compact matrix, one `array('d')` per node | dense vector scan, O(V²) |
| v3 | only the byte offset of each line; a line is parsed when its node is closed | dense vector scan, O(V²) |

`trab2.py` uses v3.

### Provided cases (`casos_teste_v3`)

All 10 cases pass the optimality certificate (see `EXPLANATION.md`), and the three versions write byte-identical files.

| Case | V | File | v1 time | v1 memory | v2 time | v2 memory | v3 time | v3 memory |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| muito_pequeno_1 | 5 | 103 B | 0.20 ms | 16 MB | 0.20 ms | 16 MB | 0.20 ms | 15 MB |
| muito_pequeno_2 | 9 | 292 B | 0.22 ms | 15 MB | 0.22 ms | 15 MB | 0.21 ms | 15 MB |
| pequeno_1 | 100 | 86 KB | 2.10 ms | 16 MB | 1.49 ms | 15 MB | 1.51 ms | 15 MB |
| pequeno_2 | 100 | 86 KB | 1.98 ms | 16 MB | 1.62 ms | 15 MB | 1.40 ms | 15 MB |
| pequeno_3 | 1000 | 8 MB | 144 ms | 133 MB | 104 ms | 24 MB | 96 ms | 16 MB |
| pequeno_4 | 1000 | 8 MB | 143 ms | 133 MB | 103 ms | 24 MB | 95 ms | 16 MB |
| medio_1 | 5000 | 210 MB | 4.02 s | 3.06 GB | 2.61 s | 255 MB | 2.35 s | 20 MB |
| medio_2 | 5000 | 210 MB | 3.68 s | 3.06 GB | 2.62 s | 255 MB | 2.33 s | 20 MB |
| medio_3 | 5000 | 210 MB | 3.70 s | 3.06 GB | 2.63 s | 255 MB | 2.33 s | 20 MB |
| medio_4 | 6000 | 302 MB | 5.52 s | 4.43 GB | 3.76 s | 396 MB | 3.36 s | 21 MB |

About 15 MB is the interpreter itself, so for the small cases all versions are equivalent.

Time per phase for the medium cases. In v3, "reading" is only the scan that builds the line index; the weights
are parsed inside Dijkstra, one line per closed node. Sorting the output (`ordemPorCusto`, measured as its own
phase since part 2) takes about 1 ms in every version and is included in "Writing" below; see
[`../p2/results.md`](../p2/results.md) for the four-phase tables.

| Case | Version | Reading | Dijkstra | Writing |
|---|---|---:|---:|---:|
| medio_1 | v1 | 3.17 s | 0.52 s | 6.7 ms |
| medio_1 | v2 | 1.73 s | 0.88 s | 7.3 ms |
| medio_1 | v3 | 0.11 s | 2.22 s | 6.7 ms |
| medio_4 | v1 | 4.74 s | 0.78 s | 8.2 ms |
| medio_4 | v2 | 2.48 s | 1.27 s | 7.8 ms |
| medio_4 | v3 | 0.15 s | 3.20 s | 7.9 ms |

### Synthetic large cases (`geraCaso.py`, seed 2026)

The large and very large cases are hidden, so `geraCaso.py` builds cases like the medium ones: a complete graph,
4.8% of the weights `bomba`, the rest between 0.10 and 10000.00. v1 only runs up to V = 8000: beyond that it
would need more than 10 GB (see the next section).

| Case | V | File | v1 time | v1 memory | v2 time | v2 memory | v3 time | v3 memory |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| sintetico_8000 | 8000 | 537 MB | 12.62 s | 3.62 GB* | 6.79 s | 632 MB | 5.92 s | 23 MB |
| sintetico_10000 | 10000 | 839 MB | — | — | 10.42 s | 963 MB | 9.17 s | 25 MB |
| sintetico_15000 | 15000 | 1.84 GB | — | — | 23.46 s | 1.92 GB | 20.78 s | 30 MB |
| sintetico_20000 | 20000 | 3.28 GB | — | — | 41.83 s | 3.08 GB | 36.98 s | 36 MB |

\* Underestimated: see the next section. All outputs were identical across versions, and the 8000 and 10000
cases also pass the optimality certificate.

| Case | Version | Reading | Dijkstra | Writing |
|---|---|---:|---:|---:|
| sintetico_8000 | v1 | 9.82 s | 2.78 s | 13 ms |
| sintetico_8000 | v2 | 4.38 s | 2.40 s | 12 ms |
| sintetico_8000 | v3 | 0.27 s | 5.64 s | 13 ms |
| sintetico_10000 | v2 | 6.82 s | 3.59 s | 15 ms |
| sintetico_10000 | v3 | 0.42 s | 8.74 s | 15 ms |
| sintetico_15000 | v2 | 15.28 s | 8.16 s | 24 ms |
| sintetico_15000 | v3 | 0.94 s | 19.82 s | 23 ms |
| sintetico_20000 | v2 | 27.33 s | 14.46 s | 36 ms |
| sintetico_20000 | v3 | 1.84 s | 35.11 s | 31 ms |

Time grows by ≈ 4× when V doubles (v3: 9.17 s at 10000, 36.98 s at 20000), as expected for Θ(V²). At that
rate v3 reaches the 5-minute limit only at about V ≈ 57000, a file of about 27 GB.

### Memory allocated per representation (`tracemalloc`, pequeno_3)

| Representation | Graph memory | Bytes per entry |
|---|---:|---:|
| list (v1) | 99.00 MB | 109.2 per existing edge |
| matrix (v2) | 7.86 MB | 8.2 per matrix position |
| on demand (v3) | 0.14 MB | — |

v1 costs about 109 bytes per edge: a 2-item tuple (56), a `float` (24), an `int` above 256 (28) and the list
slot (8), minus the shared small ints. With E ≈ 0.952·V², that is about 2.6 GB at V = 5000, 6.6 GB at V = 8000,
10 GB at V = 10000 and 16 GB (the grading machine's limit) at V ≈ 12500.

**Why `ru_maxrss` disagrees for v1.** macOS compresses memory pages when RAM is tight, and compressed pages do not
count as resident. For the 8000-node case, v1 allocates about 6.6 GB but its peak RSS was 3.62 GB. medio_4 gave
3.60 GB in one run and 4.43 GB in another. The `tracemalloc` numbers above are the reliable ones for v1. The
compression also slows v1 down: v1's reading time grows 3.1× from medio_1 to sintetico_8000, while v2's grows
2.5×. The v2 and v3 measurements are not affected.

### Takeaways

- v1's bottleneck is representation, not the algorithm. 85% of its time is spent building 24 million tuples
  (medio_1: 3.17 s reading, 0.52 s Dijkstra), and its memory grows at 109 B per edge.
- With random weights, few relaxations improve a distance, so the heap does few decrease-keys and v1's Dijkstra
  phase is fast. v1 → v2 does not win because of O(V²) against O(V² log V): it wins because the reading is
  cheaper (no tuples) and the memory drops 12×.
- v2 → v3 removes the matrix: memory goes from 8·V² bytes to O(V) (36 MB at V = 20000, and it barely grows),
  and the total time still drops about 10%, because the `array('d')` copy is gone.
- In v3, about 60% of the time is `float()` parsing of the text (1.40 s of 2.33 s in medio_1, measured by calling
  `leLinha` on every line), which is Θ(V²) and unavoidable, since every weight has to be read.
