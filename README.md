# ED-PAA — Data Structures and Algorithm Design and Analysis

Material for the Data Structures and Algorithm Design and Analysis course (2026/2):
lecture slides split by exam, lab solutions and assignments 1 and 2, all in Python.

## Repository structure

```
ED-PAA/
├── aulas/                       # lecture slides (PDF), split by exam
│   ├── p1/                      # lectures 01–16 (first exam)
│   └── p2/                      # lectures 19–27 (second exam) + "Resumo - Prova P2.pdf" (study summary)
├── laboratórios/                # one folder per lab: handout "Laboratório NN - Roteiro.pdf" + solution
│   ├── 01-lab-recursividade/
│   ├── 02-lab-pilhas/
│   ├── 03-lab-abb/
│   ├── 04-lab-ordenacao/
│   ├── 05-lab-mergesort/
│   ├── 06-lab-quicksort/
│   └── 07-lab-div-conquista/
├── trabalho-t1/                 # assignment 1: B-tree stored in a binary file
│   ├── enunciado/               # handout (PDF); the test cases are not versioned
│   └── EXPLANATION.md
└── trabalho-t2/                 # assignment 2: shortest paths with Dijkstra
    ├── enunciado/               # handouts (PDF) and report guidelines; the test cases are not versioned
    ├── p1/                      # part 1 (see p1/EXPLANATION.md and p1/results.md)
    ├── p2/                      # part 2: one folder per question, 2.1, 2.2 and 2.3 (see p2/EXPLANATION.md)
    ├── relatorio/               # report (Portuguese): Markdown version and the submitted PDF
    └── empacota.py              # builds the delivery package T2-<id>-EDPAA-2026-2.tar.gz
```

## Lectures

### First exam (`aulas/p1`)

| Lecture | Topic |
|---:|---|
| 01 | Review of memory management, data types (abstract, opaque, generic structures) |
| 02 | Abstract Data Types |
| 03 | Recursion |
| 05 | Stacks |
| 06 | Queues |
| 08 | Linked Lists |
| 09 | Trees and Hash Tables |
| 11 | Introduction to Algorithm Analysis (full deck, plus parts 1 and 2) |
| 12 | Search Algorithms |
| 14 | Elementary sorting methods |
| 15 | Merge Sort |
| 16 | Quick Sort |

### Second exam (`aulas/p2`)

| Lecture | Topic |
|---:|---|
| 19 | Introduction to Algorithm Design Paradigms |
| 20 | Divide and Conquer (recurrences, master theorem) |
| 22 | Greedy Algorithms |
| 23 | Dynamic Programming (plus the matrix-chain multiplication handout) |
| 25 | NP-Completeness: complexity classes P, NP, NPC and NP-hard |
| 26 | NP-Completeness: polynomial reductions (SAT, 3SAT, CLIQUE, vertex cover) |
| 27 | NP-Completeness: coping with hard problems and approximation algorithms |

`Resumo - Prova P2.pdf` is a study summary (in Portuguese) of lectures 19–27.

## Labs

| Lab | Topic | Main files |
|---|---|---|
| [01](laboratórios/01-lab-recursividade) | Recursion: backtracking Sudoku solver | `solucaoUnicaSudoku.py` (solution), `templateSudoku.py` (provided template) |
| [02](laboratórios/02-lab-pilhas) | Stacks: converting infix expressions to postfix and evaluating them | `pilha.py` (stack ADT), `Lab02.py` (solution), `templateLab02.py` (provided template) |
| [03](laboratórios/03-lab-abb) | Binary Search Tree: insertion, search, height and recursive and iterative traversals | `ABB.py` (ADT), `cliente.py`, `pilhaListaEncadeada.py`, `filaListaEncadeada.py` |
| [04](laboratórios/04-lab-ordenacao) | Elementary sorting: selection, insertion, bubble and shaker sort | `sorts.py`, `item.py`, `cliente.py`, `results.md` |
| [05](laboratórios/05-lab-mergesort) | Merge sort: 7 versions (top-down, bottom-up, cut-off, merge skip) | `sorts.py`, `cliente.py`, `experimentos.py`, `results.md` |
| [06](laboratórios/06-lab-quicksort) | Quick sort: 8 versions (cut-off, median of 3, non-recursive, shuffle, 3-way) | `sorts.py`, `cliente.py`, `experimentos.py`, `results.md`, `answers.md` |
| [07](laboratórios/07-lab-div-conquista) | Divide and conquer: array sum, maximum, Kendall tau distance (inversion count) and closest pair of points | `template_somaDeC.py`, `template_maiorDeC.py`, `template_kendall.py`, `template_closestParOfPoints.py` (provided templates, completed) |

Each lab includes its handout as a PDF. In the sorting labs, `results.md` has the
measured timing tables and `answers.md` (lab 06) answers the handout's questions.

## Assignments

| Assignment | Topic | Entry point | Docs |
|---|---|---|---|
| [T1](trabalho-t1) | B-tree with its nodes stored in a binary file (insertion, removal, search) | `trab1.py` | [`EXPLANATION.md`](trabalho-t1/EXPLANATION.md) |
| [T2, part 1](trabalho-t2/p1) | Single-source shortest paths with Dijkstra on dense graphs read on demand | `trab2.py` | [`EXPLANATION.md`](trabalho-t2/p1/EXPLANATION.md), [`results.md`](trabalho-t2/p1/results.md) |
| [T2, part 2](trabalho-t2/p2) | 2.1 fewest nodes among minimum-cost paths; 2.2 output sorted by cost and node name; 2.3 Dijkstra with a max-heap | `questao_2_X/trab2.py` | [`EXPLANATION.md`](trabalho-t2/p2/EXPLANATION.md), [`results.md`](trabalho-t2/p2/results.md) |

The T2 report (Portuguese) is in [`trabalho-t2/relatorio`](trabalho-t2/relatorio/relatorio.md).

## How to run

Requirement: Python 3.12 (there are no external dependencies). Run the lab scripts from inside the
lab's folder, since the modules import each other by file name:

```bash
cd laboratórios/03-lab-abb
python3 cliente.py 20                # inserts 20 random keys into the BST

cd ../07-lab-div-conquista
python3 template_kendall.py          # each lab 07 script runs its own example
```

The clients in the sorting labs read `N` integers from standard input, write the sorted
array to standard output and the sorting time to standard error:

```bash
cd laboratórios/04-lab-ordenacao
python3 cliente.py 1000 insertion < input/in/unif_rand/1Kunif_rand.txt > /dev/null

cd laboratórios/06-lab-quicksort
python3 cliente.py 100000 v4 --cutoff 8 < input/unif_rand/100000.txt > /dev/null
python3 cliente.py --help            # lists the available versions
python3 experimentos.py              # runs every experiment in results.md
```

The assignments take an input file and an output file, and can be run from any folder:

```bash
python3 trabalho-t1/trab1.py trabalho-t1/enunciado/caso_teste_v6/caso_teste_1.txt saida.txt

cd trabalho-t2/p1
python3 trab2.py ../enunciado/casos_teste_v3/caso_teste_medio_1.txt saida.txt
python3 experimentos.py              # timing and memory of versions v1, v2 and v3

cd ../p2
python3 questao_2_3/trab2.py ../enunciado/casos_teste_v3/caso_teste_medio_1.txt saida.txt
python3 experimentos.py              # timing per phase of each question

cd ..
python3 empacota.py                  # builds the delivery package (only .py files and readme.txt)
```

T1 creates its binary file `arvoreB.bin` next to `trab1.py` (git-ignored).

### Input files

The input files (`*.txt`) are **not versioned**: they are large (lab 06's alone
add up to ~500 MB and T2's test cases ~950 MB) and are provided with each handout.
To run the clients and the experiments, put them in `input/` inside the lab,
organized by input type:

```
input/
├── unif_rand/        # random keys
├── sorted/           # sorted keys
├── reverse_sorted/   # keys in descending order
├── nearly_sorted/    # nearly sorted keys
└── few_uniq/         # few distinct keys (lab 06)
```

In lab 04 the files go in `input/in/<type>/` and are named `1K<type>.txt`,
`10K<type>.txt` and `100K<type>.txt`; in labs 05 and 06, in `input/<type>/<N>.txt`.

The assignments read their test cases from `trabalho-t1/enunciado/caso_teste_v6/` and
`trabalho-t2/enunciado/casos_teste_v3/` (provided with each handout).
