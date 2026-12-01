# ED-PAA — Data Structures and Algorithm Design and Analysis

Material for the Data Structures and Algorithm Design and Analysis course:
lecture slides, lab solutions and assignments 1 and 2, all in Python.

## Repository structure

```
ED-PAA/
├── aulas/            # lecture slides (PDF)
├── laboratórios/     # one folder per lab: handout (PDF) + solution
│   ├── 01-lab-recursividade/
│   ├── 02-lab-pilhas/
│   ├── 03-lab-abb/
│   ├── 04-lab-ordenacao/
│   ├── 05-lab-mergesort/
│   └── 06-lab-quicksort/
├── trabalho-t1/      # assignment 1: B-tree stored in a binary file (see EXPLANATION.md)
└── trabalho-t2/      # assignment 2: shortest paths with Dijkstra
    ├── enunciado/    # handouts (PDF) and report guidelines; the test cases are not versioned
    ├── p1/           # part 1 (see p1/EXPLANATION.md and p1/results.md)
    ├── p2/           # part 2: one folder per question, 2.1, 2.2 and 2.3 (see p2/EXPLANATION.md)
    ├── relatorio_rascunho.md, relatorio.tex   # report (Portuguese)
    └── empacota.py   # builds the delivery package T2-<id>-EDPAA-2026-2.tar.gz
```

### Lectures

| Lecture | Topic |
|---:|---|
| 01 | Review of memory management, data types (abstract, opaque, generic structures) |
| 02 | Abstract Data Types |
| 03 | Recursion |
| 05 | Stacks |
| 06 | Queues |
| 08 | Linked Lists |
| 09 | Trees and Hash Tables |
| 11 | Introduction to Algorithm Analysis (parts 1 and 2) |
| 12 | Search Algorithms |
| 14 | Elementary sorting methods |
| 15 | Merge Sort |
| 16 | Quick Sort |
| 19 | Introduction to Algorithm Design Paradigms |

### Labs

| Lab | Topic | Main files |
|---|---|---|
| [01](laboratórios/01-lab-recursividade) | Recursion: backtracking Sudoku solver | `solucaoUnicaSudoku.py` (solution), `templateSudoku.py` (provided template) |
| [02](laboratórios/02-lab-pilhas) | Stacks: converting infix expressions to postfix and evaluating them | `pilha.py` (stack ADT), `Lab02.py` (solution), `templateLab02.py` (provided template) |
| [03](laboratórios/03-lab-abb) | Binary Search Tree: insertion, search, height and recursive and iterative traversals | `ABB.py` (ADT), `cliente.py`, `pilhaListaEncadeada.py`, `filaListaEncadeada.py` |
| [04](laboratórios/04-lab-ordenacao) | Elementary sorting: selection, insertion, bubble and shaker sort | `sorts.py`, `item.py`, `cliente.py`, `results.md` |
| [05](laboratórios/05-lab-mergesort) | Merge sort: 7 versions (top-down, bottom-up, cut-off, merge skip) | `sorts.py`, `cliente.py`, `experimentos.py`, `results.md` |
| [06](laboratórios/06-lab-quicksort) | Quick sort: 8 versions (cut-off, median of 3, non-recursive, shuffle, 3-way) | `sorts.py`, `cliente.py`, `experimentos.py`, `results.md`, `answers.md` |

Each lab includes its handout as a PDF. In the sorting labs, `results.md` has the
measured timing tables and `answers.md` (lab 06) answers the handout's questions.

## How to run

Requirement: Python 3.12 (there are no external dependencies). Run the scripts from inside the
lab's folder, since the modules import each other by file name:

```bash
cd laboratórios/03-lab-abb
python3 cliente.py 20                # inserts 20 random keys into the BST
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

### Input files

The input files (`*.txt`) are **not versioned**: they are large (lab 06's alone
add up to ~500 MB) and are provided with each handout. To run the clients and the
experiments, put them in `input/` inside the lab, organized
by input type:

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

Assignment 2 reads the test cases from `trabalho-t2/enunciado/casos_teste_v3/` (provided with
the handout):

```bash
cd trabalho-t2/p1
python3 trab2.py ../enunciado/casos_teste_v3/caso_teste_medio_1.txt saida.txt
python3 experimentos.py              # timing and memory of versions v1, v2 and v3

cd ../p2
python3 experimentos.py              # timing per phase of each question
```
