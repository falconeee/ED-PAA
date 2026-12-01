# Assignment T2, part 2: deterministic paths, output order and a max-heap

**Student:** Gabriel Falcone da Silva | **Student ID:** 2025130748 | **Due:** by 23:59 on 2026-12-06

Part 2 (`../enunciado/EDPAA_TP2_2a_Etapa.pdf`) has three questions. The statement says they are **independent and not
cumulative**, and each one must have its own folder that descends from part 1. So each folder below is a copy of
[`../p1`](../p1/EXPLANATION.md) (version v3: lines read on demand + dense Dijkstra) with only that question's change.
The measurements are in [`results.md`](results.md). Each folder also has a `readme.txt` in Portuguese for the professor,
with the same content as the analysis block at the top of its `trab2.py`, including file and line references.

```bash
cd questao_2_3
python trab2.py entrada.txt saida.txt      # same command line as part 1, prints nothing
```

| Folder | Question | What changes compared with part 1 |
|---|---|---|
| `questao_2_1/` | 2.1 deterministic minimum path | which path is kept when several have the minimum cost |
| `questao_2_2/` | 2.2 output order | lines sorted by cost, then by destination name |
| `questao_2_3/` | 2.3 max-heap (4 points) | Dijkstra's priority queue is an indexed max-heap |
| `experimentos.py` | — | time per phase (reading, Dijkstra, sorting, writing) and memory |

## 2.1: minimum cost, then fewest nodes, then smallest predecessor

Among the minimum-cost paths to `v`, the program keeps the one with the **fewest nodes**. If there is still a tie, it
keeps the one whose **predecessor comes first in canonical order** (`node_9 < node_10`). That is the same as picking the
printed path (`v <- pred <- ...`) that is lexicographically smallest. The statement does not say how to break this second
tie, which happens for about 106 nodes in each medium case.

- Costs are equal when they differ by at most `TOLERANCIA = 1e-6`. Weights have 2 decimals, so different costs differ
  by at least 0.01, while the `float` error of the sums (732.8 against 732.8000000000001) is around 1e-12 or less.
- `CaminhosMinimos` gains `_nos[v]`, the number of nodes on the chosen path. `_relaxa(C, u, v, nd)` replaces `v`'s
  data when the cost is strictly lower, or only the predecessor when the cost ties and `(nodes, predecessor)` is smaller.
- The dense loop keeps one test per edge, `nd < limite[v]`, with `limite[v] = dist[v] + TOLERANCIA`, so `_relaxa` only
  runs when the cost improves or ties (about 0.2% of the edges).
- **Why Dijkstra stays correct:** the smallest weight (0.1) is far above the tolerance, so every predecessor on a
  minimum path to `v` has a strictly smaller cost and is closed before `v`, with its node count already final.
- Growth order unchanged (O(V²)); medio_1 Dijkstra 2.24 s, the same as part 1. Up to 435 paths change (medio_4);
  none in the cases of up to 100 nodes.

## 2.2: sort by cost, then by destination name

- "Same cost" means the same printed value: the key is the cost in integer cents, `round(d * 100)`, not the `float`.
  Part 1 sorted by the `float`, so 732.8 and 732.8000000000001 (both `732.80`) could come out of name order.
- Name order is the canonical order defined in the statement (`<string>_<number>`), that is, the node index.
- The input of the sort is Dijkstra's **closing order** (`_fechados`), which is already non-decreasing in cost. Only
  nodes with the same cost can be out of order. The medium cases have about 21 000 such inversions, because costs fall
  into a few hundred distinct values.
- Default: `list.sort()` (Timsort), which detects the sorted runs: O(V + I log V), close to O(V) here, in C.
  Alternative: the **insertion sort from lab 04** (`ordenacao.py`), O(V + I) but run in Python, kept for the comparison
  (`python3 executa.py v3 entrada saida --ordenacao insercao`).
- medio_1: sorting phase 0.93 ms (Timsort) against 1.08 ms in part 1 (`sorted()` by `float`, O(V log V)) and 11.4 ms
  with insertion sort. Either way, sorting is under 0.1% of the total time.

## 2.3: Dijkstra with a max-heap

- **New ADT `FilaPrioridadeMax`** (`filaPrioridadeMax.py`): an indexed binary max-heap (Sedgewick's `IndexMinPQ`, turned
  around), with `insere`, `aumentaPrioridade`, `removeMax`, `contem`. Invariant: every parent comes before its children
  (higher priority, or the same priority and a smaller index). `aumentaPrioridade` refuses a lower priority, which would
  silently break the invariant. `_verificaInvariante()` is checked by `python3 filaPrioridadeMax.py`.
- **Transformation** (allowed by the statement): priority = −distance. The node with the highest priority is the one
  with the smallest distance, and relaxing an edge (lowering a distance) raises a priority.
- **v4** (`dijkstraHeapDenso`, used by `trab2.py`): lines read on demand (the part 1 improvement), next node taken
  from the max-heap. v1 also switched to the max-heap. v2 and v3 (vector scan) stay for comparison. The min-heap of
  part 1 was removed from this folder.
- The tie rule (smaller index first) reproduces part 1's closing order, so the output is **byte-identical to part 1**.
- **Cost:** O(V² + (V + K) log V), with K the relaxations that lower a distance. K ≤ E, so the worst case is
  O(V² log V). With random weights K is small: about 7.7 per node in medio_1 (38 550 for 23.8 million edges, 0.16%),
  so the O(V²) of reading and relaxing the lines still dominates.
- Measured: Dijkstra 2.09 s against 2.24 s for the vector scan in medio_1 (−7%), and 2.98 s against 3.21 s in
  medio_4 (−7%). The `min()` scan is O(V) per closed node, O(V²) in total, while the heap work is only O((V + K) log V).

## Checking correctness

During development, each question's `trab2.py` was run on every given case, with part 1's output as the reference,
and checked by a separate parser (no module from the assignment), comparing costs in integer cents:

- all questions: format, one line per node, every path ends at the source and uses existing edges whose weights add
  up to the printed cost, `dist(v) <= dist(u) + w(u, v)` for every edge (optimality), the statement's example byte by
  byte, nothing printed, same output with shuffled lines and `\r\n`;
- **2.1:** with the tight edges (`dist(u) + w = dist(v)`), dynamic programming in cost order gives the fewest nodes and
  the smallest predecessor for each node; every printed path must match both, and continue through its predecessor's
  printed path. Costs equal to part 1;
- **2.2:** exact order by (cents, canonical name) and the same lines as part 1;
- **2.3:** byte-identical to part 1.

```bash
python3 questao_2_3/filaPrioridadeMax.py   # max-heap ADT tests
python3 experimentos.py                    # results.md tables
```
