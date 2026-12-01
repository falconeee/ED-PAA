# Nome: Gabriel Falcone da Silva
# Matrícula: 2025130748
#
# Cliente de medição: executa uma das versões e mede tempo e memória.
#
# Grava a mesma saída que o trab2.py e escreve no stderr uma linha com o tempo
# de cada fase e o pico de memória do processo (usado por experimentos.py):
#
#   v3: leitura 0.109013 s | dijkstra 2.323941 s | ordenacao 0.002104 s | escrita 0.006102 s | total 2.441260 s | memoria 22.0 MB
#
# Na v3 a "leitura" é só a varredura que monta o índice das linhas; a
# conversão dos pesos acontece dentro do Dijkstra, uma linha por nó fechado.

import argparse
import resource
import sys
import time

from grafo import criaGrafo, liberaGrafo, LISTA_ADJ, MATRIZ, SOB_DEMANDA
from caminhosMinimos import dijkstraHeap, dijkstraDenso, ordemPorCusto, escreveCaminhos
from caminhosMinimos import ORDENACOES, TIMSORT

# versão -> (representação do grafo, algoritmo)
VERSOES = {
    "v1": (LISTA_ADJ, dijkstraHeap),
    "v2": (MATRIZ, dijkstraDenso),
    "v3": (SOB_DEMANDA, dijkstraDenso),
}

DESCRICAO = """versões:
  v1  lista de adjacências em memória + Dijkstra com heap binário indexado
  v2  matriz compacta (array) em memória + Dijkstra denso O(V^2)
  v3  linhas lidas do arquivo sob demanda + Dijkstra denso O(V^2) (trab2.py)

exemplo: python3 executa.py v3 entrada.txt saida.txt"""


# Retorna o pico de memória residente do processo, em MB. O ru_maxrss é
# dado em bytes no macOS e em kilobytes no Linux.
def picoMemoriaMB():
    pico = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    if sys.platform == "darwin":
        return pico / (1024 * 1024)
    return pico / 1024


def main():
    parser = argparse.ArgumentParser(
        description="Executa uma versão do Dijkstra e mede tempo e memória (stderr).",
        epilog=DESCRICAO,
        formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("versao", choices=VERSOES, help="versão a executar")
    parser.add_argument("entrada", help="arquivo de entrada")
    parser.add_argument("saida", help="arquivo de saída")
    parser.add_argument("--ordenacao", choices=ORDENACOES, default=TIMSORT,
                        help="algoritmo de ordenação da saída (padrão: {})".format(TIMSORT))
    args = parser.parse_args()
    representacao, dijkstra = VERSOES[args.versao]

    inicio = time.perf_counter()
    G = criaGrafo(args.entrada, representacao)
    lido = time.perf_counter()
    C = dijkstra(G)
    calculado = time.perf_counter()
    ordem = ordemPorCusto(C, args.ordenacao)
    ordenado = time.perf_counter()
    with open(args.saida, "w") as saida:
        escreveCaminhos(C, G, saida, ordem)
    fim = time.perf_counter()
    liberaGrafo(G)

    print("{}: leitura {:.6f} s | dijkstra {:.6f} s | ordenacao {:.6f} s | escrita {:.6f} s | "
          "total {:.6f} s | memoria {:.1f} MB".format(
              args.versao, lido - inicio, calculado - lido, ordenado - calculado,
              fim - ordenado, fim - inicio, picoMemoriaMB()), file=sys.stderr)


main()
