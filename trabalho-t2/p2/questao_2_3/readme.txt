Trabalho Prático T2 - Parte 2, Questão 2.3: Dijkstra com max-heap
Aluno: Gabriel Falcone da Silva - Matrícula: 2025130748

EXECUÇÃO
    python trab2.py <arquivo_de_entrada> <arquivo_de_saida>

A pasta é uma cópia da p1 em que a fila de prioridade do Dijkstra é uma
max-heap. O trab2.py usa a versão v4: grafo lido do arquivo sob demanda (a
melhoria da p1) e o próximo nó a ser fechado tirado da max-heap. A saída é
idêntica, byte a byte, à da p1.

ESTRUTURA: TAD FilaPrioridadeMax (filaPrioridadeMax.py)
    Heap binário máximo indexado (a IndexMinPQ de Sedgewick invertida).
    Campos: _pq (heap de índices, a partir da posição 1), _qp (posição de cada
    item no heap) e _prioridades.
    Invariante: todo pai vem antes dos filhos (maior prioridade ou, na mesma
    prioridade, menor índice). insere e aumentaPrioridade sobem o item;
    removeMax leva o último item para a raiz e o desce. Cada operação faz no
    máximo lg V trocas. aumentaPrioridade recusa uma prioridade menor, que
    quebraria o invariante. A min-heap da p1 foi removida desta pasta.

TRANSFORMAÇÃO (permitida pelo enunciado)
    prioridade = -distância. O nó de maior prioridade é o de menor distância,
    e diminuir a distância de um nó (relaxação) é aumentar a sua prioridade.
    O desempate pelo menor índice reproduz a ordem de fechamento da p1, por
    isso os caminhos são os mesmos.

ONDE FOI IMPLEMENTADO
    filaPrioridadeMax.py  linha  36  classe FilaPrioridadeMax
                          linha  63  insere
                          linha  72  aumentaPrioridade
                          linha  81  removeMax
                          linha  99  _maior (comparação do invariante)
                          linha 132  _verificaInvariante (usada no teste do TAD)
    caminhosMinimos.py    linha  66  dijkstraHeap (v1): lista de adjacências
                                     + max-heap
                          linha  95  dijkstraHeapDenso (v4, usada pelo
                                     trab2.py): insere(s, -0.0) na linha 102,
                                     removeMax na linha 104,
                                     aumentaPrioridade/insere(v, -nd) nas
                                     linhas 115 e 117
    trab2.py              linha  73  chamada de dijkstraHeapDenso
    executa.py            linha  28  versão v4 (python executa.py v4 entrada saida)
    O mesmo texto está no cabeçalho do trab2.py.

ORDEM DE CRESCIMENTO E IMPACTO NO DESEMPENHO (V nós, E arestas, K relaxações
que melhoram uma distância)
    - p1 (v3, vetor): V escolhas do mínimo por varredura dos pendentes, O(V)
      cada, mais a leitura e relaxação das linhas, O(V^2). Total O(V^2).
    - v4 (max-heap): V removeMax e K insere/aumentaPrioridade, O(log V) cada,
      mais as mesmas linhas O(V^2). Total O(V^2 + (V + K) log V).
    - K <= E, então o pior caso é O(V^2 log V). Com pesos aleatórios, K é
      pequeno: cerca de 7.7 por nó no medio_1 (38.5 mil para 23.8 milhões de
      arestas, 0.16%), e o termo dominante continua sendo O(V^2).
    - A max-heap troca a varredura O(V) por nó por O(log V) operações. No
      medio_1, o Dijkstra leva 2.09 s, contra 2.24 s da p1 (-7%).
    - Memória: três vetores de V posições, O(V), o mesmo da varredura. A
      leitura das linhas (cerca de 60% do tempo) não muda.

VERIFICAÇÃO
    python filaPrioridadeMax.py   testes do TAD (invariante e ordem de remoção)
    Em todos os casos fornecidos, a saída é idêntica, byte a byte, à da p1.
