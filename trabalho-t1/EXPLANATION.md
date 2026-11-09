# Assignment T1: B-tree in a binary file

**Student:** Gabriel Falcone da Silva | **Student ID:** 2025130748 | **Due:** by 08:00 on 2026-11-10

This document gathers what you need to know to understand, explain and submit the assignment.

## 1. Overview

The program implements a B-tree in Python with its nodes stored in a binary file, which simulates a disk.
It reads a file with the tree order and a list of operations, runs the operations and writes to another file the
search results and the final tree.

```bash
python trab1.py entrada.txt saida.txt
```

Nothing is printed on screen. The nodes live in `arvoreB.bin`, created in the folder of `trab1.py`, and that file stays
on disk at the end of the run, as the statement requires.

Why a B-tree? Reading from disk is much slower than reading from RAM. With many keys per node, the tree stays shallow and
each search needs few reads. With a branching factor of 1000 and a million records, about 3 accesses are enough.

## 2. Modules and ADTs

The statement requires at least 2 opaque ADTs. This assignment has 5, and no module accesses another's private fields.

| File | ADT | Responsibility |
|---|---|---|
| `trab1.py` | (client) | Reads the input, calls the operations and writes the output |
| `arvoreB.py` | `ArvoreB` | Search, insertion, removal and printing algorithms |
| `no.py` | `No` | A node's content and its conversion to and from bytes |
| `arquivoBinario.py` | `ArquivoBinario` | All file access: `seek`, `read`, `write` and free-slot management |
| `pilhaListaEncadeada.py` | `PilhaListaEncadeada` | Stores the descent path and the free slots (from lab 03) |
| `filaListaEncadeada.py` | `FilaListaEncadeada` | Does the breadth-first traversal for printing (from lab 03) |

Dependencies go in one direction only:

```
trab1 -> arvoreB -> arquivoBinario -> no
             |              `-> pilha
             |-> no, pilha, fila
```

`arvoreB.py` knows nothing about bytes and `arquivoBinario.py` knows nothing about the tree's rules. Swapping the
disk for memory, for example, would only change `arquivoBinario.py`.

Attributes required by the statement:

- **Tree:** order (`_ordem`), root (`_raiz`), number of nodes (`_numNos`).
- **Node:** number of keys, leaf flag (`_folha`), keys (`_chaves`), records (`_registros`), children (`_filhos`).
  In memory, the number of keys is the length of the `_chaves` list; in the file, it is written as its own field.

## 3. B-tree properties

With order `d` (maximum number of children):

| | Minimum | Maximum |
|---|---|---|
| Keys in a regular node | `ceil(d/2) - 1` | `d - 1` |
| Keys in the root | 1 | `d - 1` |
| Children of an internal node | number of keys + 1 | `d` |

| Order | Min. keys | Max. keys |
|---:|---:|---:|
| 3 | 1 | 2 |
| 4 | 1 | 3 |
| 5 | 2 | 4 |
| 6 | 2 | 5 |

Other rules: all leaves are on the same level, a node's keys are sorted and each key separates the ranges
of the neighboring subtrees. In the classic B-tree, records sit next to the keys in every node. In a B+ tree,
they would be only in the leaves.

In the code, the minimum is computed as `(ordem + 1) // 2 - 1`, which gives the same value as `ceil(d/2) - 1` using integers only.

## 4. How a node is written as bytes

Python objects do not have a fixed size. So the node is converted with `struct.pack` into a fixed-size sequence,
which plays the role of a C `struct`. `struct.calcsize` plays the role of `sizeof`.

The format is `"<i?{d-1}q{d-1}q{d}i"`:

| Field | Type | Bytes |
|---|---|---:|
| Number of keys | `i` | 4 |
| Leaf flag | `?` | 1 |
| Keys | `(d-1)` × `q` | 8(d-1) |
| Records | `(d-1)` × `q` | 8(d-1) |
| Children | `d` × `i` | 4d |

- `<` disables automatic alignment, so the size is exactly the sum of the fields.
- Unused slots are padded (0 in keys and records, -1 in children), so that every node has the same size.
- `-1` means "no node", like `NULL` in C. The children are **indices into the file**, not pointers.
- Keys and records use 8 bytes (`q`) to accept large values.

**Example with d = 4:** 4 + 1 + 24 + 24 + 16 = **69 bytes** per node. Accessing a node is:

```python
arquivo.seek(indice * 69)   # offset = index * node size
arquivo.read(69)
```

Actual file content at the end of test case 1:

| Index | Offset | Content | Children |
|---:|---:|---|---|
| 0 | 0 | `20, 40, 45` | leaf |
| 1 | 69 | `77` | leaf |
| 2 | 138 | `51, 75` (**root**) | 0, 3, 1 |
| 3 | 207 | `55, 60, 62` | leaf |

The root is at index 2, not 0. The statement's example shows the root at position 0, but it describes a growing
tree and also defines a "pointer to the root". Here that pointer is the `_raiz` field: when the old root
splits, the new root goes to a new position and `_raiz` is updated. That index lives only in memory, because the file
has no header. The program never reopens an old file, so this does not affect how it works.

### File access rules

- There is no cache: each visit to a node is a read, and each change is a write, as section 5 of the statement requires.
- The file is created when the first node is allocated, with mode `w+b`. That mode erases the content of previous runs.
- A merge frees a node's slot. That slot goes onto a stack of free slots and is reused.
- During an operation, the descent path keeps the nodes already read in memory. This avoids rereading the parent on the way back up.

## 5. The operations

### Search (`buscaArvoreB`)

Starts at the root. In each node, `localiza(k)` does a binary search and returns the position of the first key `>= k`. If it
equals `k`, the key was found. If the node is a leaf, the key does not exist. Otherwise, the search goes down through the child
at that position.

### Insertion (`insereArvoreB`)

1. Goes down to the leaf, pushing the path onto a stack. Nodes do not keep a reference to their parent, and the stack solves that.
2. If it finds the key on the way, it updates the record and stops, without changing the structure.
3. Inserts the key into the leaf. The node may end up with `d` keys, but only in memory.
4. While there is an overflow, `_corrigeEstouro` splits the node at position `(d-1)//2`. The median moves up to the parent, and the new node
   goes to the right of the split node. The parent may overflow too.
5. If the root splits, a new root is created. This is the only way the tree grows in height.

### Removal (`removeArvoreB`)

1. Goes down to the key, pushing the path. If the key does not exist, nothing happens.
2. If the key is in a leaf, removes it directly.
3. If it is in an internal node, swaps it with the **predecessor**: the largest key in the left subtree, which is always in a
   leaf. This way, the key that is physically removed always comes out of a leaf.
4. If the leaf dropped below the minimum, `_corrigeFaltaDeChaves` tries, in this order:
   - **Borrow from the left sibling**, if it has more than the minimum. The separator comes down from the parent into the node and the
     sibling's largest key moves up to the parent. In an internal node, the sibling's rightmost child moves to the node.
   - **Borrow from the right sibling**, symmetrically.
   - **Merge**, with the right sibling if the node is the first child, otherwise with the left one. The separator comes down from the parent, the
     two nodes become one and the right node's slot is freed.
5. A merge removes a key from the parent, which may drop below the minimum. That is why the fix repeats on the level above.
6. If the root has no keys left, `_reduzRaiz` kicks in. If it has a child, that child becomes the root and the height decreases. If it is a
   leaf, the tree becomes empty.

### Printing (`imprimeArvoreB`)

Breadth-first traversal with the queue. At the start of each loop iteration, the queue size is exactly the number of nodes on that
level, which allows printing one level per line.

### Full example: test case 1 (d = 4, at most 3 keys)

| Operation | What happens | Tree |
|---|---|---|
| I 20, 75, 77 | Direct insertion into the root | `[20 75 77]` |
| I 78 | Overflow in `[20 75 77 78]`; position 1 (75) moves up | `[75]` / `[20] [77 78]` |
| I 55, 62 | Direct insertion | `[75]` / `[20 55 62] [77 78]` |
| I 51 | Overflow in `[20 51 55 62]`; position 1 (51) moves up | `[51 75]` / `[20] [55 62] [77 78]` |
| I 40, 60, 45 | Direct insertion | `[51 75]` / `[20 40 45] [55 60 62] [77 78]` |
| R 78 | Removal from a leaf; `[77]` stays at the minimum | `[51 75]` / `[20 40 45] [55 60 62] [77]` |
| B 15, 40, 25, 78 | No, yes, no, no | No change |

## 6. Where the implementation differs from the slides, and why

**This is the most important point for an interview.** The slides' pseudocode uses the preventive approach: it splits
full nodes on the way down and, on removal, reinforces nodes at the minimum before descending. The implementation does the opposite:
it changes first and fixes afterwards, bottom-up, like the USFCA simulator recommended by the statement.

Reasons, tested on the provided cases:

1. **The statement's output is only reproduced this way.** In case 1, the preventive split divides `[20 55 62]` before inserting 51
   and the final root would be `[40 55 75]`. The statement shows `[51 75]`. The text of section 3.2 also describes the split
   after the node fills up, propagating "bottom-up".
2. **The median is position `(d-1)//2`.** With an even order, the overflowing node has an even number of keys and there is no single middle.
   Using position `d//2` in case 1 would give the root `[51 62]`, also different from the statement.
3. **The preventive approach does not work directly with an odd order.** With order 5, two nodes with 2 keys plus the separator
   give 5 keys, above the maximum of 4. The same goes for order 3 (1 + 1 + 1 = 3, above the maximum of 2). The preventive
   split also breaks with order 3, because a full node has only 2 keys, and the right node would be empty.

**That is the "special handling" of order 3 mentioned in the statement.** Bottom-up, it needs no
separate code. The node asking for a merge has already lost a key, so the result has `(min-1) + min + 1 = 2*min` keys. That value
never exceeds `d - 1`. And the keyless root is handled by `_reduzRaiz`, which prevents an empty root with a child.

The slides' concepts still apply: redistribution is case 3A, concatenation is case 3B, and swapping with the
predecessor is case 2A. The difference is that the slides choose between predecessor and successor (2A, 2B) or merge (2C). The
implementation always uses the predecessor, like the simulator, and lets the leaf fix-up handle the rest.

## 7. Complexity

With `n` keys and order `d`, the height is `h = O(log_d n)`.

| Operation | Disk reads | In-memory cost |
|---|---|---|
| Search | `O(h)`, one per level | `O(log d)` per node, with binary search |
| Insertion | `O(h)` | `O(d)` per level, to shift and split |
| Removal | `O(h)`, with up to 2 siblings read per level | `O(d)` per level, to shift and merge |
| Printing | `O(number of nodes)` | `O(n)` in total |

The real cost is dominated by disk accesses, which is why the height matters most. The slides cite `O(m log_m n)`
because they assume a linear search inside the node. Binary search reduces the search part, but shifting keys is still `O(d)`.

## 8. Input and output

```
4            <- order d
15           <- number of operations n
I 20, 20     <- inserts key 20 with record 20
R 78         <- removes key 78
B 15         <- searches for key 15
```

Reading ignores blank lines and trailing spaces, since the provided cases have those quirks.

```
O REGISTRO NAO ESTA NA ARVORE!
O REGISTRO ESTA NA ARVORE!
O REGISTRO NAO ESTA NA ARVORE!
O REGISTRO NAO ESTA NA ARVORE!

-- ARVORE B
[key: 51, key: 75, ]
[key: 20, key: 40, key: 45, ][key: 55, key: 60, key: 62, ][key: 77, ]
```

The blank line before `-- ARVORE B` does not show up when copying the text from the PDF, but it is in the layout: the spacing at that
point is twice that of the other lines.

| Situation | Behavior |
|---|---|
| Repeated key | Updates the record; the structure does not change |
| Removing a non-existent key | Nothing happens |
| Removing the last key | Empty tree; prints only `-- ARVORE B` |
| Inserting after emptying | The tree grows again normally |
| Input without insertions | The binary file is not created |

## 9. Tests performed

| Test | Result |
|---|---|
| Case 1 against the statement's output | Byte-for-byte identical |
| Cases 2, 3 and 4 against an independent in-memory prototype | Identical |
| 144,000 random operations, orders 3 to 10, with invariants read from the file after each operation | No failures |
| Emptying the tree completely and reinserting | No failures |
| Extracting the `.tar.gz` and running it; repeating over an old `.bin`; running from another folder | No failures and no on-screen output |
| Input with 200,000 operations (order 5) | About 4.5 s |

Invariants checked: key limits, key order, subtree ranges, children = keys + 1, leaves on the
same level, number of nodes and content equal to a `dict`'s.

### Limits of these tests

- **Only case 1 has an official output.** Cases 2 to 4 were compared with a prototype written with the same rules, which
  shows consistency but does not prove they are the professor's outputs. It is worth checking them on the USFCA simulator, with the
  max degree equal to the case's order: <https://www.cs.usfca.edu/~galles/visualization/BTree.html>
- **Without searches, the output starts with a blank line** (cases 2 and 4). The statement only shows an example with searches, so
  this is an assumption. Worth confirming with the professor.
- **The removal policy follows the simulator.** Variants tested gave the same result on the 4 provided cases, but
  hidden cases may tell one policy from another.
- **Tested with Python 3.12.** The LabGrad version is unknown, and the code avoids recent features. Worth running
  it there once, if possible.

## 10. How to submit

Inside the `trabalho-t1` folder:

```bash
COPYFILE_DISABLE=1 tar -czf T1-2025130748-EDPAA-2026-2.tar.gz \
  trab1.py arvoreB.py no.py arquivoBinario.py filaListaEncadeada.py pilhaListaEncadeada.py
```

The files sit at the root of the package, because the professor runs `python trab1.py` right after extracting. The
`COPYFILE_DISABLE=1` prevents macOS from including hidden files. To check the content: `tar -tzf <file>`.

## 11. Likely interview questions

**Why can the root have only 1 key?** When the root splits, the new root is born with only the median. Requiring the minimum
there would prevent the tree from growing.

**Why are all leaves on the same level?** The height only changes at the root: it goes up with a new root and down when the
root disappears. These changes affect every path equally.

**Why use a stack for insertion and removal?** The fix-up goes up the tree, but the node has no reference to its parent.
Storing the parent in each node would require updating several nodes on disk at every split or merge.

**What does `w+b` do?** Creates the file or erases the existing content, and allows binary reading and writing.

**Why do all nodes have the same size?** So that `index * size` leads straight to the node. With variable sizes, you would
have to scan the file or keep a separate index.

**How does a node get `d` keys if the layout only stores `d-1`?** It is never written that way. The overflow exists only in memory,
because the split happens before the write.

**What happens to the slot of a merged node?** The old content stays in the file, but nothing points to it. The
slot goes onto the free stack and is overwritten at the next allocation.

**Why does `localiza` use binary search?** The node's keys are sorted, so the cost per node drops from `O(d)` to
`O(log d)`. The slides cite linear search and mention that it can be improved.

**Why swap with the predecessor when removing from an internal node?** Removing the key directly would leave two children without a separator. The
predecessor keeps the order, because it is larger than everything in the left subtree and smaller than everything in the right one.

**Why try borrowing before merging?** Borrowing solves the problem without taking keys from the parent, so it does not
propagate. A merge may keep going up to the root.

**How is order 3 handled?** See section 6: the bottom-up approach keeps the merge within the limit, and
`_reduzRaiz` handles the empty root.
