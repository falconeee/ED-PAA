# Nome: Gabriel Falcone da Silva
# Matrícula: 2025130748
#
# Trabalho Prático T2 (Parte 2) - Questão 2.1: caminho mínimo determinístico
#
# Uso: python trab2.py <arquivo_de_entrada> <arquivo_de_saida>
#
# Igual à p1 (grafo lido do arquivo sob demanda e Dijkstra denso, versão v3),
# exceto pela escolha do caminho quando há vários de custo mínimo. Nada é
# impresso na tela.
#
# ---------------------------------------------------------------------------
# Alterações da questão 2.1
# ---------------------------------------------------------------------------
#
# Regra: entre os caminhos de custo mínimo até v, fica o de MENOR NÚMERO DE
# NÓS; se ainda houver empate, o de MENOR PREDECESSOR na ordem canônica dos
# nomes (node_9 < node_10), o que equivale ao caminho impresso
# ("v <- pred <- ...") lexicograficamente menor. Custos são iguais quando
# diferem em até TOLERANCIA = 1e-6: os pesos têm 2 casas decimais, e o erro das
# somas em float (732.8 contra 732.8000000000001) é muito menor que 0.01.
#
# Onde foi implementado (caminhosMinimos.py):
#   linha  50  constante TOLERANCIA
#   linha  57  TAD CaminhosMinimos ganha _nos[v], o número de nós do caminho
#              escolhido (linha 64: inicialização, 1 na origem)
#   linha  81  _relaxa: custo menor -> atualiza tudo; mesmo custo -> troca o
#              predecessor se (nós, predecessor) for menor
#   linha  96  dijkstraHeap (v1): chama _relaxa (linha 108)
#   linha 121  dijkstraDenso (v2, v3, usado aqui): vetor limite[v] =
#              dist[v] + TOLERANCIA (linha 126) e chamada de _relaxa (linha 142)
#   linha 161  numNos(C, v)
#
# Correção: o menor peso é 0.1, muito maior que TOLERANCIA, então todo
# predecessor de um caminho mínimo até v tem custo estritamente menor e é
# fechado antes de v, com _nos já definitivo. O par (custo, nós, predecessor)
# cresce ao longo de qualquer caminho, então o Dijkstra continua correto.
#
# Desempenho: a ordem de crescimento não muda, O(V^2) no Dijkstra denso. O
# laço de relaxação continua com um único teste por aresta (nd < limite[v]);
# _relaxa só roda quando o custo melhora ou empata (cerca de 0.2% das arestas
# nos casos médios), com custo O(1). A memória cresce dois vetores de V
# posições (_nos e limite). Medido no medio_1: Dijkstra 2.24 s, o mesmo da p1
# (2.24 s).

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
