# Nome: Gabriel Falcone da Silva
# Matrícula: 2025130748
#
# Ordenação da saída (questão 2.2) - insertion sort do Laboratório 04
#
# Mesma implementação do Exercício 4 do Laboratório de Métodos Elementares de
# Ordenação (laboratórios/04-lab-ordenacao/sorts.py): um primeiro laço leva o
# menor item para a[lo] com compare-exchanges da direita para a esquerda; ele
# serve de sentinela, e o laço de inserção dispensa o teste j > lo.
#
# Custo: O(N + I) comparações e movimentos, em que I é o número de inversões
# (pares fora de ordem) da entrada. No pior caso I = N(N-1)/2, mas para uma
# entrada quase ordenada I é pequeno e o custo é praticamente linear. É o caso
# da saída: o Dijkstra fecha os nós em ordem não decrescente de custo, então só
# os nós de mesmo custo podem estar fora de ordem.


def less(A, B):
    return A < B

def exch(A, B):
    return B, A

def compexch(A, B):
    if less(B, A):
        A, B = exch(A, B)
    return A, B


# Insertion sort de a[lo..hi], com sentinela (Laboratório 04, Exercício 4)
def insertion_sort(a, lo, hi):
    for i in range(hi, lo, -1):
        a[i - 1], a[i] = compexch(a[i - 1], a[i])
    for i in range(lo + 2, hi + 1):
        v = a[i]
        j = i
        while less(v, a[j - 1]):
            a[j] = a[j - 1]
            j -= 1
        a[j] = v
