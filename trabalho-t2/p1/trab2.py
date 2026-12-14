# Nome: Gabriel Falcone da Silva
# Matrícula: 2025130748
#
# Trabalho Prático T2 (Parte 1) - Caminhos mínimos com o algoritmo de Dijkstra
#
# Uso: python trab2.py <arquivo_de_entrada> <arquivo_de_saida>
#
# O programa lê o nó de origem e a rede de postos (matriz de pesos sem a
# diagonal), calcula com o algoritmo de Dijkstra o caminho de custo mínimo da
# origem até cada posto e grava no arquivo de saída um caminho por linha, em
# ordem de custo. Nada é impresso na tela.
#
# Versão usada (v3, a melhoria proposta): grafo lido do arquivo sob demanda,
# uma linha por vez, e Dijkstra denso O(V^2). A memória ocupada é O(V) em vez
# de O(V^2). As outras versões (v1 e v2) continuam em grafo.py e
# caminhosMinimos.py e são comparadas no relatório.

import sys

from grafo import criaGrafo, liberaGrafo, SOB_DEMANDA
from caminhosMinimos import dijkstraDenso, ordemPorCusto, escreveCaminhos


def main():
    if len(sys.argv) != 3:
        sys.stderr.write("Uso: python trab2.py <arquivo_de_entrada> <arquivo_de_saida>\n")
        sys.exit(1)

    G = criaGrafo(sys.argv[1], SOB_DEMANDA)
    try:
        C = dijkstraDenso(G)
        ordem = ordemPorCusto(C)
        with open(sys.argv[2], "w") as saida:
            escreveCaminhos(C, G, saida, ordem)
    finally:
        liberaGrafo(G)


main()
