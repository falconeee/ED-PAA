Trabalho Prático T2 - Parte 1: caminhos mínimos com o algoritmo de Dijkstra
Aluno: Gabriel Falcone da Silva - Matrícula: 2025130748

EXECUÇÃO
    python trab2.py <arquivo_de_entrada> <arquivo_de_saida>
O programa não lê nada do teclado e não imprime nada na tela. Só usa a
biblioteca padrão do Python.

ARQUIVOS E TADs (4 TADs opacos)
    trab2.py            cliente: lê os argumentos, roda o Dijkstra e grava a saída
    arquivoGrafo.py     TAD ArquivoGrafo: único acesso ao arquivo de entrada
                        (índice com o offset de cada linha, ordem canônica dos
                        nomes, conversão de uma linha)
    grafo.py            TAD Grafo: lista de adjacências (v1), matriz compacta
                        (v2) ou linhas lidas sob demanda (v3)
    filaPrioridade.py   TAD FilaPrioridadeIndexada: min-heap binário indexado
    caminhosMinimos.py  TAD CaminhosMinimos: Dijkstra com heap (v1), Dijkstra
                        denso (v2, v3), caminhos, ordenação e saída
    executa.py          roda qualquer versão e mede o tempo de cada fase e a
                        memória: python executa.py v1|v2|v3 entrada saida
    experimentos.py     tabelas de tempo e memória do relatório
    geraCaso.py         gera casos sintéticos grandes no formato do enunciado

ENTRADA
    - A linha do nó i tem os V - 1 pesos para os demais nós, na ordem canônica
      <string>_<número> (node_9 < node_10). Os nomes são ordenados depois da
      leitura, então as linhas podem vir fora de ordem.
    - Peso 0 ou "bomba" = aresta inexistente.

VERSÃO USADA PELO trab2.py (v3, a melhoria proposta)
    - Na abertura, o arquivo é percorrido uma vez guardando só o offset em
      bytes de cada linha (arquivoGrafo.py, classe ArquivoGrafo).
    - O Dijkstra denso (caminhosMinimos.py, dijkstraDenso) escolhe o próximo
      nó por varredura do vetor de pendentes e só então lê a linha desse nó
      (arquivoGrafo.py, leLinha). Cada linha é lida uma única vez.
    - Tempo O(V^2), que é ótimo para o grafo quase completo da entrada, e
      memória O(V): nunca há mais de uma linha de pesos em memória.
    - Comparada com a v1 (lista de adjacências + heap, a implementação base),
      a memória no caso médio de 5000 nós cai de 3.06 GB para 20 MB e o tempo
      de 4.0 s para 2.3 s. Um caso sintético de 20000 nós (arquivo de 3.3 GB)
      roda em 37 s com 36 MB.

SAÍDA
    SHORTEST PATH TO node_4: node_4  <- node_2  <- node_3  <- node_0 (Distance: 12.00)
    Dois espaços antes de "<-" e um depois, como no exemplo do enunciado.
    Linhas em ordem de custo; empates pela ordem canônica.
