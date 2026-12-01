Trabalho Prático T2 - Parte 2, Questão 2.1: caminho de custo mínimo determinístico
Aluno: Gabriel Falcone da Silva - Matrícula: 2025130748

EXECUÇÃO
    python trab2.py <arquivo_de_entrada> <arquivo_de_saida>

A pasta é uma cópia da p1 (versão v3: grafo lido sob demanda e Dijkstra
denso) com uma única mudança: a escolha do caminho quando há vários de custo
mínimo. As questões são independentes, então a ordem da saída é a da p1.

REGRA
    Entre os caminhos de custo mínimo até v, fica o de MENOR NÚMERO DE NÓS. Se
    ainda houver empate, fica o de MENOR PREDECESSOR na ordem canônica dos nomes
    (node_9 < node_10), o que equivale a escolher o caminho impresso
    ("v <- pred <- ...") lexicograficamente menor.
    Custos são considerados iguais quando diferem em até TOLERANCIA = 1e-6: os
    pesos têm 2 casas decimais, e o erro das somas em float (732.8 contra
    732.8000000000001) é muito menor que 0.01.

ONDE FOI IMPLEMENTADO (caminhosMinimos.py)
    linha  50  constante TOLERANCIA
    linha  57  TAD CaminhosMinimos ganha _nos[v], o número de nós do caminho
               escolhido (linha 64: inicialização, 1 na origem)
    linha  81  _relaxa: custo menor -> atualiza custo, predecessor e número de
               nós; mesmo custo -> troca o predecessor se (nós, predecessor)
               ficar menor
    linha  96  dijkstraHeap (v1): chama _relaxa (linha 108)
    linha 121  dijkstraDenso (v2 e v3, usado pelo trab2.py): vetor
               limite[v] = dist[v] + TOLERANCIA (linha 126) e chamada de
               _relaxa (linha 142)
    linha 161  numNos(C, v)
    O mesmo texto está no cabeçalho do trab2.py.

POR QUE O DIJKSTRA CONTINUA CORRETO
    O menor peso é 0.1, muito maior que a tolerância. Então todo predecessor de
    um caminho mínimo até v tem custo estritamente menor que o de v e é fechado
    antes dele, já com o número de nós definitivo. Quando v é fechado, todos os
    candidatos já foram comparados, e um nó fechado nunca muda.

DESEMPENHO
    A ordem de crescimento não muda: O(V^2). O laço de relaxação continua com
    um único teste por aresta (nd < limite[v]), e _relaxa, que é O(1), só roda
    quando o custo melhora ou empata (cerca de 0.2% das arestas nos casos
    médios). A memória cresce dois vetores de V posições (_nos e limite).
    No caso medio_1 (5000 nós), o Dijkstra leva 2.24 s, o mesmo da p1.
    Nos casos médios, de 282 a 435 caminhos mudam em relação à p1.

VERIFICAÇÃO
    Em todos os casos fornecidos, o menor número de nós e o menor predecessor
    de cada nó foram recalculados de forma independente e comparados com cada
    caminho impresso.
