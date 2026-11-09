# Nome: Gabriel Falcone da Silva
# Matrícula: 2025130748
#
# Trabalho Prático T1 - Árvore B em armazenamento secundário
#
# Uso: python trab1.py <arquivo_de_entrada> <arquivo_de_saida>
#
# O programa lê a ordem da árvore e as operações de inserção (I), remoção (R) e
# busca (B), executa as operações na árvore B e grava no arquivo de saída o
# resultado das buscas e a árvore final impressa em largura. Os nós ficam no
# arquivo binário arvoreB.bin, criado no diretório do programa.

import os
import sys

from arvoreB import criaArvoreB, liberaArvoreB, buscaArvoreB
from arvoreB import insereArvoreB, removeArvoreB, imprimeArvoreB

ARQUIVO_BINARIO = "arvoreB.bin"
MSG_ENCONTRADO = "O REGISTRO ESTA NA ARVORE!\n"
MSG_NAO_ENCONTRADO = "O REGISTRO NAO ESTA NA ARVORE!\n"


# Lê o arquivo de entrada e retorna a ordem da árvore e a lista das n operações.
# Linhas em branco e espaços nas extremidades das linhas são ignorados.
def leEntrada(caminho):
    with open(caminho, "r") as entrada:
        linhas = [linha.strip() for linha in entrada if linha.strip()]
    ordem = int(linhas[0])
    n = int(linhas[1])
    return ordem, linhas[2:2 + n]

# Separa uma linha de operação no caractere da operação e nos seus inteiros.
# Exemplos: "I 20, 30" -> ("I", [20, 30]) e "B 15" -> ("B", [15])
def interpretaOperacao(linha):
    argumentos = linha[1:].replace(",", " ").split()
    return linha[0], [int(valor) for valor in argumentos]

# Executa uma operação na árvore. O resultado de uma busca vai para a saída.
def executaOperacao(T, linha, saida):
    operacao, argumentos = interpretaOperacao(linha)
    if operacao == "I":
        insereArvoreB(T, argumentos[0], argumentos[1])
    elif operacao == "R":
        removeArvoreB(T, argumentos[0])
    elif operacao == "B":
        encontrado = buscaArvoreB(T, argumentos[0]) is not None
        saida.write(MSG_ENCONTRADO if encontrado else MSG_NAO_ENCONTRADO)

def main():
    if len(sys.argv) != 3:
        sys.stderr.write("Uso: python trab1.py <arquivo_de_entrada> <arquivo_de_saida>\n")
        sys.exit(1)

    ordem, operacoes = leEntrada(sys.argv[1])

    diretorio = os.path.dirname(os.path.abspath(__file__))
    T = criaArvoreB(ordem, os.path.join(diretorio, ARQUIVO_BINARIO))
    try:
        with open(sys.argv[2], "w") as saida:
            for linha in operacoes:
                executaOperacao(T, linha, saida)
            # uma linha em branco separa as buscas da impressão da árvore
            saida.write("\n")
            imprimeArvoreB(T, saida)
    finally:
        liberaArvoreB(T)


main()
