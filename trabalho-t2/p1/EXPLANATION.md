# Assignment T2, part 1: shortest paths with Dijkstra

**Student:** Gabriel Falcone da Silva | **Student ID:** 2025130748 | **Due:** by 23:59 on 2026-12-08

This document gathers what you need to know to understand, explain and submit the assignment. The measurements
are in [`results.md`](results.md). The report (in Portuguese, for the professor), which covers both parts, is in
[`../relatorio/`](../relatorio/relatorio.md) (Markdown version and the submitted PDF), and part 2 is in
[`../p2`](../p2/EXPLANATION.md).

## 1. Overview

The program reads a network of transport stations (a weighted directed graph) and a source station, runs
Dijkstra's algorithm and writes the shortest path from the source to every station, sorted by cost.

```bash
python trab2.py entrada.txt saida.txt
```

Nothing is printed on screen and nothing is read from the keyboard. Only the standard library is used (no numpy),
because the grading machine's Python setup is unknown.

## 2. Input and output

```
node_0                      <- source station (Vsrc)
node_0, 10, 0, 5, 0         <- one line per station: its name and V - 1 weights
node_1, 0, 1, 2, 0
...
```

- The line of station `i` holds the weights of the edges `(i, k)` for every `k != i`, in canonical order. The
  diagonal is omitted, so each line has `V - 1` weights.
- A weight of `0` or the word `bomba` means the edge does not exist. The statement does not mention `bomba`, but
  about 5% of the weights in the small and medium cases are `bomba`.
- **Canonical order:** `<string>_<number>`, comparing the text as a string and the suffix as a number
  (`node_9 < node_10`). The statement warns that hidden cases may list the lines out of this order, so the names
  are sorted after reading, and that order is used for the columns.

Output, one line per station, sorted by distance:

```
SHORTEST PATH TO node_0: node_0  <- node_0 (Distance: 0.00)
SHORTEST PATH TO node_3: node_3  <- node_0 (Distance: 5.00)
SHORTEST PATH TO node_1: node_1  <- node_3  <- node_0 (Distance: 8.00)
SHORTEST PATH TO node_2: node_2  <- node_3  <- node_0 (Distance: 8.00)
SHORTEST PATH TO node_4: node_4  <- node_2  <- node_3  <- node_0 (Distance: 12.00)
```

- There are **two spaces before `<-` and one after**. That is what a layout-preserving extraction of the
  statement's PDF gives (copying the text collapses it to one space). The separator is the constant `SEPARADOR`
  in `caminhosMinimos.py`.
- Distances use 2 decimal places. The path to the source itself is `node_0  <- node_0`.
- Ties: equal distances are ordered by canonical order. An unreachable station (none in the given cases) would
  get `Distance: 0.00` and a path with only its own name, since the statement says the cost is 0 when no path
  exists.

### Floating-point ties

The weights have 2 decimals but are summed as `float`. Two distances that are equal in exact arithmetic can
differ in the last bit: `732.8` and `732.8000000000001` both print as `732.80`. The program sorts by the
actual `float` value, which is what a reference solution that uses plain `float` would also do. Such pairs
show up 75 to 115 times in each medium case.

## 3. Modules and ADTs

The statement requires at least 3 opaque ADTs. There are 4, and no module accesses another's private fields.

| File | ADT | Responsibility |
|---|---|---|
| `trab2.py` | (client) | Checks the arguments, runs version v3 and writes the output |
| `arquivoGrafo.py` | `ArquivoGrafo` | All access to the input file: the line index (byte offsets), the canonical order and parsing one line |
| `grafo.py` | `Grafo` | The graph in one of three representations (adjacency list, compact matrix, on demand) |
| `filaPrioridade.py` | `FilaPrioridadeIndexada` | Indexed binary min-heap with decrease-key (Sedgewick's `IndexMinPQ`) |
| `caminhosMinimos.py` | `CaminhosMinimos` | The two Dijkstra variants, path reconstruction and the output |
| `executa.py` | (client) | Runs any version and reports time per phase and peak memory |
| `experimentos.py`, `geraCaso.py` | — | Measurements, synthetic large cases |

Dependencies go in one direction only:

```
trab2 / executa -> caminhosMinimos -> grafo -> arquivoGrafo
                          `-> filaPrioridade
```

Like the T1, the main ADTs (`Grafo`, `CaminhosMinimos`) are used through module functions (`criaGrafo`,
`dijkstraDenso`, `escreveCaminhos`...), and the lower-level ones (`ArquivoGrafo`, `FilaPrioridadeIndexada`) through
methods. There are no global variables, only constants.

## 4. The three versions

| Version | Graph in memory | Dijkstra | Time | Memory |
|---|---|---|---|---|
| v1 (baseline) | adjacency list of `(v, w)` tuples | indexed binary heap | O(E log V) | O(V + E) Python objects |
| v2 | compact matrix, one `array('d')` per node | dense (vector scan) | O(V²) | 8·V² bytes |
| **v3 (improvement, used by `trab2.py`)** | only the byte offset of each line | dense (vector scan) | O(V²) | **O(V)** |

### Reading the file (all versions)

`ArquivoGrafo` opens the file in binary mode and scans it once, keeping only each line's name and byte offset.
`leLinha(i)` seeks to the offset of line `i` and parses only that line:

```python
linha.replace(b"bomba", b"inf").split(b",")   # "bomba" becomes infinity
list(map(float, campos[1:]))                  # the conversion runs in C
pesos.insert(i, INF)                          # puts back the omitted diagonal
```

Replacing `bomba` with `inf` while still in bytes keeps the whole conversion inside `map(float, ...)`, with no
Python test per weight.

### Dense Dijkstra (v2 and v3)

```python
pendentes = list(range(n))                     # in increasing index order
while pendentes:
    u = min(pendentes, key=dist.__getitem__)   # scan in C; first minimum = smallest index
    if dist[u] == INF: break                   # the rest is unreachable
    pendentes.remove(u)
    for v, w in enumerate(pesosGrafo(G, u)):   # in v3, this is where line u is read
        nd = du + w
        if nd < dist[v] and w > 0:
            dist[v] = nd; pred[v] = u
```

- Weights are positive, so a closed node is never improved again: there is no need to mark closed nodes.
- An `INF` weight (`bomba`) never improves a distance. The `w > 0` test (weight 0 = no edge) is only evaluated
  when the distance improves, which is rare.
- With E ≈ 0.95·V², the vector scan is the classic optimal choice: O(V²) against O(V² log V) for the heap.

### Why v3 is the improvement

The given cases are almost complete graphs. v1 allocates about 109 bytes per edge as Python objects (tuple,
`float`, `int` and list slot, measured with `tracemalloc`): about 3 GB for 5000 nodes, and the 16 GB of the grading
machine at around 12500 nodes. v3 never holds more than one line, so its
memory does not grow with the file, and it skips building millions of tuples. Each line is read exactly once,
when its node is closed, and the operating system keeps the file in its cache, so the seeks are cheap.
v2 sits in between and separates the two effects: v1 → v2 is the change of algorithm and representation,
v2 → v3 is the change of memory.

## 5. Checking correctness

There are no expected outputs except the statement's example, which is reproduced byte by byte. During development,
every given case was checked with an **optimality certificate**, using a separate parser and none of the
assignment's modules:

1. every line matches the output format and every station appears once;
2. every path ends at the source, uses only existing edges, and its weights add up to the printed distance;
3. for every edge `(u, v)`: `dist(v) <= dist(u) + w(u, v)`. Together with (2), this proves the distances are minimal;
4. printed distances never decrease.

It was also checked that nothing is printed on screen and that shuffled lines, `\r\n` and blank lines do not
change the output. `experimentos.py` checks that v1, v2 and v3 produce identical files.

```bash
python3 experimentos.py            # results.md tables (generates the synthetic cases)
python3 executa.py v1 entrada.txt saida.txt
```

## 6. Submission

- Name and student ID are in the header of every code file. They also go on the report cover.
- `readme.txt` (Portuguese) summarizes this folder for the professor. Only `.py` files and `readme.txt` are delivered.
- `../empacota.py` builds `T2-2025130748-EDPAA-2026-2.tar.gz`, with this folder as `p1/` and part 2 as `p2/`.
  It holds only the implementation `.py` files and `readme.txt`; the measurement scripts (`executa.py`,
  `experimentos.py`, `geraCaso.py`) stay in the repository but out of the package.
- Test-case files (`*.txt`, including `casos_gerados/`) are not versioned; `readme.txt` is the exception.
