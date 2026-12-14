# Relatório — Trabalho Prático T2: Caminhos de Custo Mínimo com o Algoritmo de Dijkstra

**Estruturas de Dados e Introdução à Projeto e Análise de Algoritmos — 2026/2**
**Aluno:** Gabriel Falcone da Silva — **Matrícula:** 2025130748

> Versão em Markdown do relatório. A versão entregue é o PDF `Relatório_T2_GabrielFalcone.pdf`, nesta mesma pasta.

## 1. Introdução

O trabalho trata do problema do caminho de custo mínimo a partir de uma única origem (*single-source shortest
paths*). Em uma rede de postos de transporte modelada como um grafo direcionado G(V, E, ω), com pesos positivos
ω(a, b) (o "tempo" de levar um item de a até b), queremos, a partir de um posto de origem, o custo mínimo δ(origem, v)
até cada posto v e o caminho que o realiza. É o problema de um *marketplace* que precisa escolher por quais postos
um pedido deve passar até chegar ao posto mais próximo do destino.

**Soluções na literatura.**

- **Dijkstra (1959).** Para pesos não negativos, fecha os nós em ordem crescente de distância, de modo guloso. O
  custo depende da fila de prioridade: O(V²) com um vetor varrido a cada passo, O((V + E) log V) com um heap
  binário e O(E + V log V) com um heap de Fibonacci.
- **Bellman-Ford.** Aceita pesos negativos, mas custa O(V·E), o que dá O(V³) em um grafo denso.
- **Floyd-Warshall.** Calcula todos os pares em O(V³).
- **A\*.** Usa uma heurística para chegar mais cedo a um único destino. Não se aplica aqui, porque queremos todos os
  destinos.

Como todos os pesos são positivos, o Dijkstra é a escolha natural.

**Dificuldades práticas.** Os casos de teste são grafos **quase completos**: cerca de 95% dos V² − V pares possíveis
têm aresta. Os arquivos chegam a centenas de MB nos casos médios, e os casos grandes e muito grandes, ocultos, devem
chegar a vários GB, com limite de 5 minutos e 16 GB de RAM. Em Python, guardar o grafo inteiro como objetos esgota a
memória bem antes disso. O desafio principal deixa de ser o algoritmo em si e passa a ser **como representar e ler o
grafo**.

O trabalho tem duas partes:

- **Parte 1 (p1):** implementação base, análise do seu comportamento e uma melhoria prática.
- **Parte 2 (p2):** três questões independentes, cada uma em uma pasta derivada da p1.
  - 2.1: caminho mínimo determinístico, com o menor número de nós.
  - 2.2: ordenação da saída por custo e por nome do destino.
  - 2.3: Dijkstra com uma *max-heap*.

## 2. Descrição dos dados de entrada

```
node_0                      <- nó de origem
node_0, 10, 0, 5, 0         <- nome do nó e V - 1 pesos
node_1, 0, 1, 2, 0
...
```

- A primeira linha é o nó de origem. Cada linha seguinte descreve um nó: o nome e os pesos das arestas que **saem**
  dele para todos os outros nós, na ordem canônica.
- A diagonal é omitida, então cada linha tem V − 1 pesos. Na prática, a entrada é uma **matriz de adjacências** sem a
  diagonal.
- Peso `0` (casos muito pequenos) ou a palavra `bomba` (cerca de 5% dos pesos nos casos pequenos e médios) indica
  que a aresta não existe. O enunciado não menciona `bomba`, e ela foi tratada como aresta inexistente.
- Os pesos são positivos, com 2 casas decimais, entre 0,10 e cerca de 10000.

| Caso | V | Tamanho | Arestas existentes |
|---|---:|---:|---:|
| muito_pequeno_1 / 2 | 5 / 9 | 103 / 292 B | 45% / 39% |
| pequeno_1 / 2 | 100 | 86 KB | 95% |
| pequeno_3 / 4 | 1000 | 8 MB | 95% |
| medio_1 a 3 | 5000 | 210 MB | 95% |
| medio_4 | 6000 | 302 MB | 95% |

**Como os dados foram importados.** O TAD `ArquivoGrafo` é o único módulo que acessa o arquivo. Ele o abre em modo
binário e o percorre uma vez, guardando de cada linha **apenas o nome e o offset em bytes** em que ela começa.
Depois disso, `leLinha(i)` posiciona o arquivo (`seek`) no início da linha i e converte só essa linha.

**Impacto da estrutura no desempenho.** Foram comparadas três representações do grafo (TAD `Grafo`):

| Representação | Versão | Memória | Medido (medio_1) |
|---|---|---|---:|
| Lista de adjacências com tuplas `(v, w)` | v1 | ≈ 109 bytes por aresta | 3,06 GB |
| Matriz compacta, uma `array('d')` por nó | v2 | 8 bytes por posição | 255 MB |
| Sob demanda: só os offsets das linhas | v3 | O(V) | 20 MB |

Na lista de adjacências, cada aresta vira uma tupla de 2 itens (56 bytes), um `float` (24), um `int` (28) e uma
posição na lista (8). Com E ≈ 0,95·V², isso dá cerca de 6,6 GB para 8000 nós, e os 16 GB da máquina de correção se
esgotam por volta de 12500 nós. Na representação sob demanda, nunca há mais de uma linha de pesos em memória.

## 3. Pré-processamento dos dados de entrada

1. **Ordem canônica dos nós.** O enunciado define a ordem `<string>_<número>` e avisa que, nos casos ocultos, as
   linhas podem vir fora dela. Os nomes são ordenados pela chave `(prefixo, int(sufixo))` (`node_9 < node_10`), e
   o índice de cada nó passa a ser a sua posição nessa ordem. As colunas de cada linha seguem a mesma ordem. Custo:
   O(V log V), desprezível.
2. **`bomba` → infinito.** Antes da conversão, ainda nos bytes, `bomba` é trocado por `inf`. Assim a linha inteira é
   convertida com `map(float, ...)`, que roda em C, sem nenhum teste em Python por peso. Uma aresta de peso
   infinito nunca é relaxada.
3. **Peso 0.** Fica como está e é tratado na relaxação: o teste `w > 0` só é avaliado quando a distância melhora, o
   que é raro.
4. **Diagonal.** `INF` é inserido na posição do próprio nó, e a linha fica indexada diretamente pelo destino.
5. **Robustez.** Linhas em branco, espaços nas pontas e finais de linha `\r\n` são ignorados.

O efeito do pré-processamento é que nenhuma estrutura proporcional a V² é criada. Cerca de 60% do tempo total da v3
é a própria conversão de texto para `float` (1,40 s de 2,33 s no medio_1). Esse custo é Θ(V²) e não pode ser
evitado, porque todo peso precisa ser lido ao menos uma vez.

## 4. Implementação do algoritmo de Dijkstra

### 4.1 Modelagem (TADs opacos)

| TAD | Arquivo | Responsabilidade |
|---|---|---|
| `ArquivoGrafo` | `arquivoGrafo.py` | Acesso ao arquivo, índice de offsets e conversão de uma linha |
| `Grafo` | `grafo.py` | As três representações do grafo |
| `FilaPrioridadeIndexada` | `filaPrioridade.py` | Min-heap binário indexado com *decrease-key* (p1, 2.1 e 2.2) |
| `FilaPrioridadeMax` | `filaPrioridadeMax.py` | Max-heap binário indexado com *increase-key* (2.3) |
| `CaminhosMinimos` | `caminhosMinimos.py` | Distâncias, predecessores, Dijkstra, caminhos, ordenação e saída |

Todos têm campos privados (`__slots__`, `_campo`) e são usados só pelas funções públicas. Não há variáveis globais.

### 4.2 Parte 1: versões e melhoria

| Versão | Grafo | Escolha do próximo nó | Tempo | Memória |
|---|---|---|---|---|
| v1 (base) | lista de adjacências | min-heap indexada | O(E log V) = O(V² log V) | O(V + E) objetos |
| v2 | matriz compacta | varredura de vetor | O(V²) | 8·V² bytes |
| **v3 (melhoria)** | **linhas sob demanda** | varredura de vetor | O(V²) | **O(V)** |

**v1** é a implementação clássica (Sedgewick, `DijkstraSP`), com lista de adjacências e fila de prioridade indexada.

**Dijkstra denso (v2 e v3):**

```python
pendentes = list(range(n))                     # em ordem de índice
while pendentes:
    u = min(pendentes, key=dist.__getitem__)   # varredura em C; empate -> menor índice
    if dist[u] == INF: break                   # o resto é inalcançável
    pendentes.remove(u)
    for v, w in enumerate(pesosGrafo(G, u)):   # na v3, a linha de u é lida aqui
        nd = dist[u] + w
        if nd < dist[v] and w > 0:
            dist[v] = nd; pred[v] = u
```

- Com pesos positivos, um nó fechado nunca melhora, então não é preciso marcá-lo.
- Com E ≈ V², a varredura O(V²) é a escolha ótima para grafos densos.

**Melhoria (v3):** leitura sob demanda com índice de offsets. A análise da v1 mostrou que o gargalo é a
representação, e não a fila de prioridade: 85% do tempo da v1 vai para criar cerca de 24 milhões de tuplas, e a
memória cresce a 109 bytes por aresta. A v3 elimina as duas coisas.

### 4.3 Questão 2.1: caminho mínimo com o menor número de nós

Entre os caminhos de custo mínimo até v, fica o de **menor número de nós** e, se ainda houver empate, o de **menor
predecessor** na ordem canônica. Isso equivale ao caminho impresso lexicograficamente menor. Esse segundo empate
ocorre em cerca de 106 nós por caso médio, e o enunciado não diz como desfazê-lo.

- `CaminhosMinimos` ganha `_nos[v]`, o número de nós do caminho escolhido.
- A função `_relaxa(C, u, v, nd)` aplica a regra:
  - custo estritamente menor: atualiza o custo, o predecessor e o número de nós;
  - mesmo custo: troca só o predecessor e o número de nós, se `(nós, predecessor)` ficar menor.
- **Custos iguais** são os que diferem em até `TOLERANCIA = 1e-6`. Os pesos têm 2 casas, então custos diferentes
  diferem em pelo menos 0,01, e o erro das somas em `float` é da ordem de 1e-12 ou menos.
- O laço continua com um único teste por aresta, `nd < limite[v]`, em que `limite[v] = dist[v] + TOLERANCIA`.
- **Correção:** o menor peso (0,1) é muito maior que a tolerância. Então todo predecessor de um caminho mínimo até v
  tem custo estritamente menor e é fechado antes de v, já com o número de nós definitivo.
- **Complexidade:** inalterada, O(V²). `_relaxa` é O(1) e só roda em cerca de 0,2% das arestas.

### 4.4 Questão 2.2: ordenação por custo e por nome

- "Mesmo custo" passa a ser o **mesmo valor impresso**: a chave é o custo em centavos inteiros, `round(d·100)`. Na p1,
  732.8 e 732.8000000000001, que imprimem `732.80`, eram ordenados pelo `float`.
- Dentro do mesmo custo, a ordem é a canônica do nome do destino.
- A entrada da ordenação é a **ordem de fechamento** do Dijkstra, já não decrescente em custo. Só os nós de mesmo
  custo podem estar fora de ordem: são as I inversões, cerca de 21 mil nos casos médios, porque os custos se
  concentram em poucas centenas de valores.
- **Timsort** (`list.sort`, o padrão): aproveita os trechos já ordenados. Custa O(V + I log V) no pior caso e fica
  perto de O(V) aqui.
- **Insertion sort** do Laboratório 04: O(V + I), mantido para comparação. Roda em Python, e por isso é mais lento.
- A p1 usava `sorted()` por `(float, índice)`, em O(V log V).

### 4.5 Questão 2.3: Dijkstra com max-heap

- **Novo TAD `FilaPrioridadeMax`:** heap binário máximo indexado, com `_pq` (heap de índices), `_qp` (posição de cada
  item) e `_prioridades`.
  - **Invariante:** todo pai vem antes dos filhos, com maior prioridade ou, na mesma prioridade, menor índice.
  - `insere` e `aumentaPrioridade` sobem o item; `removeMax` leva o último item à raiz e o desce. Cada operação é
    O(log V).
  - `aumentaPrioridade` recusa uma prioridade menor, que quebraria o invariante.
- **Transformação** (permitida pelo enunciado): prioridade = −distância. O nó de maior prioridade é o de menor
  distância, e relaxar uma aresta, ou seja, diminuir uma distância, é aumentar uma prioridade.
- **v4:** grafo sob demanda (a melhoria da p1) com o próximo nó tirado da max-heap. O desempate pelo menor índice
  reproduz a ordem de fechamento da p1, e a saída é **idêntica** à da p1.
- **Complexidade:** O(V² + (V + K) log V), em que K é o número de relaxações que melhoram uma distância.
  - Como K ≤ E, o pior caso é O(V² log V).
  - Com pesos aleatórios, K/V cresce como ln V: K = 38 550 para 23,8 milhões de arestas no medio_1 (0,16%).
  - O termo dominante continua sendo o Θ(V²) da leitura e da relaxação das linhas.

## 5. Avaliação do desempenho do algoritmo

Ambiente: Apple M4, 16 GB de RAM, macOS, Python 3.12.3 (só a biblioteca padrão). Cada valor vem de uma execução em
processo separado. O tempo de cada fase (leitura, Dijkstra, ordenação dos caminhos e escrita) é medido com
`time.perf_counter`, e o pico de memória com `resource.getrusage`.

**Casos executados com sucesso.** Todos os 10 casos fornecidos passam em todas as versões e questões. Como não há
saídas esperadas, exceto o exemplo do enunciado, que é reproduzido byte a byte, a corretude foi verificada por um
**certificado de otimalidade**, com um leitor independente do código do trabalho:

- cada caminho termina na origem, usa só arestas existentes e soma exatamente o custo impresso;
- para toda aresta, dist(v) ≤ dist(u) + ω(u, v), que é a condição de parada do Bellman-Ford.

Na 2.1, a verificação também recalculou o menor número de nós e o menor predecessor por programação dinâmica sobre as
arestas justas. Na 2.2, conferiu a ordem exata, e na 2.3, a igualdade byte a byte com a p1.

### 5.1 Parte 1: versões v1, v2 e v3

| Caso | v1 tempo | v1 memória | v2 tempo | v2 memória | v3 tempo | v3 memória |
|---|---:|---:|---:|---:|---:|---:|
| pequeno_3 (1000) | 144 ms | 133 MB | 104 ms | 24 MB | 96 ms | 16 MB |
| medio_1 (5000) | 4,02 s | 3,06 GB | 2,61 s | 255 MB | 2,35 s | 20 MB |
| medio_4 (6000) | 5,52 s | 4,43 GB | 3,76 s | 396 MB | 3,36 s | 21 MB |
| sintético 8000 | 12,62 s | 3,62 GB* | 6,79 s | 632 MB | 5,92 s | 23 MB |
| sintético 10000 | — | — | 10,42 s | 963 MB | 9,17 s | 25 MB |
| sintético 20000 (3,3 GB) | — | — | 41,83 s | 3,08 GB | 36,98 s | 36 MB |

\* Valor subestimado: o macOS comprime páginas de memória quando a RAM aperta, e a v1 aloca de fato cerca de 6,6 GB
nesse caso. Os casos sintéticos (`geraCaso.py`) imitam os médios, porque os grandes são ocultos.

Fases no medio_1:

| Versão | Leitura | Dijkstra | Ordenação | Escrita |
|---|---:|---:|---:|---:|
| v1 | 3,17 s | 0,52 s | ≈ 1 ms | 7 ms |
| v2 | 1,73 s | 0,88 s | ≈ 1 ms | 7 ms |
| v3 | 0,11 s | 2,22 s | 1,08 ms | 6 ms |

Na v3, a "leitura" é só a montagem do índice; a conversão dos pesos acontece dentro do Dijkstra.

- A melhoria reduz a memória cerca de 150 vezes (3,06 GB → 20 MB) e o tempo em 42% (4,02 s → 2,35 s).
- O tempo da v3 quadruplica quando V dobra (9,2 s → 37 s de 10000 para 20000 nós), como esperado para Θ(V²).
- Nesse ritmo, a v3 só chegaria ao limite de 5 minutos com cerca de 57000 nós, um arquivo de cerca de 27 GB.

### 5.2 Parte 2: questões 2.1, 2.2 e 2.3

| Caso | Configuração | Leitura | Dijkstra | Ordenação | Total | Memória |
|---|---|---:|---:|---:|---:|---:|
| medio_1 | p1 (v3) | 115 ms | 2,24 s | 1,08 ms | 2,36 s | 20 MB |
| medio_1 | 2.1 | 106 ms | 2,24 s | 1,06 ms | 2,35 s | 21 MB |
| medio_1 | 2.2 (Timsort) | 106 ms | 2,22 s | 0,93 ms | 2,33 s | 20 MB |
| medio_1 | 2.2 (insertion sort) | 106 ms | 2,21 s | 11,40 ms | 2,33 s | 20 MB |
| medio_1 | 2.3 (v4, max-heap) | 107 ms | 2,09 s | 1,05 ms | 2,20 s | 21 MB |
| medio_4 | p1 (v3) | 181 ms | 3,21 s | 1,34 ms | 3,40 s | 23 MB |
| medio_4 | 2.1 | 153 ms | 3,20 s | 1,39 ms | 3,36 s | 22 MB |
| medio_4 | 2.2 (Timsort) | 152 ms | 3,19 s | 1,25 ms | 3,35 s | 21 MB |
| medio_4 | 2.2 (insertion sort) | 154 ms | 3,17 s | 16,76 ms | 3,35 s | 21 MB |
| medio_4 | 2.3 (v4, max-heap) | 151 ms | 2,98 s | 1,30 ms | 3,14 s | 22 MB |

Questão 2.3 nos casos sintéticos, comparando a varredura de vetor (v3) com a max-heap (v4):

| Caso | v3: Dijkstra | v4: Dijkstra | Diferença |
|---|---:|---:|---:|
| medio_1 (5000) | 2,23 s | 2,08 s | −7% |
| sintético 10000 | 8,74 s | 8,15 s | −7% |
| sintético 20000 | 44,03 s | 38,87 s | −12% |

- **2.1** não tem custo mensurável. Muda de 10 a 435 caminhos por caso, e nenhum nos casos de até 100 nós.
- **2.2** deixa a ordenação um pouco mais rápida que a da p1 (0,93 ms contra 1,08 ms). O insertion sort, embora
  O(V + I), fica 12 vezes mais lento por rodar em Python. Em todos os casos, a ordenação é menos de 0,1% do tempo.
- **2.3** deixa o Dijkstra de 7 a 12% mais rápido, e o ganho cresce com V: a varredura `min()` custa O(V²) no total,
  enquanto as operações da heap custam O((V + K) log V). A memória fica em O(V).

## 6. Considerações finais

- Nos grafos quase completos deste trabalho, **o gargalo é a representação do grafo, e não a fila de prioridade**.
  A implementação clássica (lista de adjacências + heap) gasta 85% do tempo criando objetos e esgota 16 GB por volta
  de 12500 nós.
- A melhoria da parte 1, ler cada linha **sob demanda** a partir de um índice de offsets, reduz a memória para O(V),
  de 20 a 36 MB em todos os casos, e o tempo em cerca de 40%. Um grafo de 20000 nós (3,3 GB) roda em menos de 1
  minuto.
- Na parte 2:
  - a regra do menor número de nós (2.1) e a ordenação por custo e nome (2.2) foram incorporadas sem mudar a ordem de
    crescimento e sem custo mensurável;
  - os empates de ponto flutuante foram tratados com tolerância na 2.1 e com centavos inteiros na 2.2;
  - a max-heap (2.3) preserva os invariantes, reproduz exatamente a saída da p1 e é de 7 a 12% mais rápida que a
    varredura de vetor, porque, com pesos aleatórios, poucas relaxações (cerca de ln V por nó) chegam à fila.
- **Limitação:** o tempo restante é dominado pela conversão de texto para `float`, Θ(V²), inevitável em Python puro
  sem bibliotecas externas. Ganhar mais exigiria evitar essa conversão (por exemplo, com um formato binário de
  entrada), o que foge do formato definido no enunciado.
