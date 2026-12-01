# Nome: Gabriel Falcone da Silva
# Matrícula: 2025130748
#
# Trabalho Prático T2 (Parte 2) - Questão 2.3: Dijkstra com max-heap
#
# Uso: python trab2.py <arquivo_de_entrada> <arquivo_de_saida>
#
# Igual à p1 (grafo lido do arquivo sob demanda, uma linha por vez), mas o
# próximo nó a ser fechado pelo Dijkstra sai de uma max-heap indexada (versão
# v4). A saída é idêntica à da p1. Nada é impresso na tela.
#
# ---------------------------------------------------------------------------
# Alterações da questão 2.3
# ---------------------------------------------------------------------------
#
# Estrutura: novo TAD FilaPrioridadeMax (filaPrioridadeMax.py), um heap
# binário máximo indexado. Invariante: todo pai vem antes dos filhos (maior
# prioridade ou, na mesma prioridade, menor índice); inserção e aumento de
# prioridade sobem o item, e a remoção do máximo desce o último item da raiz.
# A min-heap da p1 (filaPrioridade.py) foi removida desta pasta.
#
# Transformação (permitida pelo enunciado): prioridade = -distância. O nó de
# maior prioridade é o de menor distância, e diminuir a distância de um nó
# (relaxação) é aumentar a sua prioridade. O desempate pelo menor índice
# reproduz a ordem de fechamento da p1, então os caminhos são os mesmos.
#
# Onde foi implementado:
#   filaPrioridadeMax.py, linha  36  classe FilaPrioridadeMax
#                         linha  63  insere          (sobe, O(log V))
#                         linha  72  aumentaPrioridade (sobe, O(log V))
#                         linha  81  removeMax       (desce, O(log V))
#                         linha  99  _maior: comparação do invariante
#                         linha 132  _verificaInvariante (teste do TAD)
#   caminhosMinimos.py,   linha  66  dijkstraHeap (v1): lista + max-heap
#                         linha  95  dijkstraHeapDenso (v4, usada aqui):
#                                    insere(s, -0.0) na linha 102,
#                                    removeMax na linha 104,
#                                    aumentaPrioridade/insere(v, -nd) nas
#                                    linhas 115 e 117
#   trab2.py,             linha  73  chamada de dijkstraHeapDenso
#
# Impacto no desempenho (V nós, E arestas, K relaxações que melhoram uma
# distância):
#   - p1 (v3, vetor): V escolhas do mínimo por varredura dos pendentes,
#     O(V) cada (min() em C), mais a leitura e relaxação das linhas, O(V^2):
#     total O(V^2);
#   - aqui (v4, max-heap): V removeMax e K insere/aumentaPrioridade, O(log V)
#     cada, mais as mesmas linhas O(V^2): total O(V^2 + (V + K) log V).
#     Como K <= E, o pior caso é O(V^2 log V); com pesos aleatórios, K é
#     pequeno: cerca de 7.7 por nó no medio_1 (38.5 mil para 23.8 milhões de
#     arestas, 0.16%), e o termo dominante continua sendo O(V^2);
#   - a max-heap troca a varredura O(V) por nó por O(log V) operações em
#     Python. Medido no medio_1: Dijkstra 2.09 s, contra 2.24 s da p1 (-7%);
#     o ganho cresce com V, porque a varredura é O(V^2) no total e as
#     operações da heap são O((V + K) log V);
#   - memória: três vetores de V posições (_pq, _qp, _prioridades), O(V), o
#     mesmo da varredura. A leitura das linhas (cerca de 60% do tempo)
#     não muda.

import sys

from grafo import criaGrafo, liberaGrafo, SOB_DEMANDA
from caminhosMinimos import dijkstraHeapDenso, ordemPorCusto, escreveCaminhos


def main():
    if len(sys.argv) != 3:
        sys.stderr.write("Uso: python trab2.py <arquivo_de_entrada> <arquivo_de_saida>\n")
        sys.exit(1)

    G = criaGrafo(sys.argv[1], SOB_DEMANDA)
    try:
        C = dijkstraHeapDenso(G)
        ordem = ordemPorCusto(C)
        with open(sys.argv[2], "w") as saida:
            escreveCaminhos(C, G, saida, ordem)
    finally:
        liberaGrafo(G)


main()
