# Nome: Gabriel Falcone da Silva
# Matrícula: 2025130748
#
# Trabalho Prático T2 (Parte 2) - Questão 2.2: ordenação por custo e por nome
#
# Uso: python trab2.py <arquivo_de_entrada> <arquivo_de_saida>
#
# Igual à p1 (grafo lido do arquivo sob demanda e Dijkstra denso, versão v3),
# exceto pela ordem das linhas na saída. Nada é impresso na tela.
#
# ---------------------------------------------------------------------------
# Alterações da questão 2.2
# ---------------------------------------------------------------------------
#
# Regra: a saída é ordenada pelo custo e, dentro do mesmo custo, pelo nome do
# nó destino, na ordem canônica <string>_<número> (node_9 < node_10), que é a
# ordem lexicográfica definida no enunciado. "Mesmo custo" é o mesmo valor
# impresso: a chave usa o custo em centavos inteiros, e não o float (na p1,
# 732.8 e 732.8000000000001 eram custos diferentes, embora os dois imprimam
# 732.80).
#
# Onde foi implementado (caminhosMinimos.py):
#   linha  43  TAD CaminhosMinimos ganha _fechados, a ordem em que o Dijkstra
#              fecha os nós (linha 50: inicialização)
#   linha  71  dijkstraHeap (v1) registra cada nó fechado
#   linha 104  dijkstraDenso (v2, v3, usado aqui) registra cada nó fechado
#   linha 144  centavos(C, v): custo em centavos inteiros
#   linha 169  ordemPorCusto: chave (centavos, índice) sobre a ordem de
#              fechamento; Timsort (list.sort, linha 175) ou insertion sort
# e em ordenacao.py, linha 31: insertion sort do Laboratório 04, usado na
# comparação de desempenho descrita no relatório.
#
# Análise de desempenho da nova ordenação, com V nós e I inversões (pares de
# mesmo custo fora da ordem dos nomes):
#   - a p1 ordenava todos os nós do zero com sorted() por (float, índice):
#     O(V log V) comparações de tuplas com float;
#   - aqui, a entrada da ordenação é a ordem de fechamento do Dijkstra, que já
#     está em ordem não decrescente de custo. Só os nós de mesmo custo podem
#     estar fora de ordem, e as chaves são pares de inteiros;
#   - o Timsort (list.sort) detecta os trechos já ordenados: custa
#     O(V + I log V) no pior caso e fica perto de O(V) aqui;
#   - o insertion sort do Laboratório 04 custa O(V + I), mas roda em Python.
#     Nos casos médios há cerca de 21 mil inversões, porque os custos se
#     concentram em poucas centenas de valores distintos.
# Medido no medio_1: chaves 0.6 ms + Timsort 0.2 ms (fase de ordenação inteira
# 0.9 ms) contra 1.0 ms da p1, e 10 ms com o insertion sort. A ordenação é
# menos de 0.1% do tempo total (2.3 s). O resto do programa não muda.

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
