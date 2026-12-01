# Nome: Gabriel Falcone da Silva
# Matrícula: 2025130748
#
# TAD FilaPrioridadeIndexada - fila de prioridade mínima indexada (heap binário)
#
# Baseada na IndexMinPQ de Sedgewick & Wayne (Algorithms, 4a ed.), usada pelo
# Dijkstra com heap. Cada item é um índice de nó 0..n-1 associado a uma chave
# (a distância provisória). Além de inserir e remover o mínimo, a fila permite
# diminuir a chave de um item que já está nela (decrease-key), o que o
# Dijkstra faz a cada relaxação bem-sucedida.
#
# Campos (todos privados):
#   _pq     heap binário de índices, a partir da posição 1 (_pq[0] não é usado)
#   _qp     inversa de _pq: _qp[i] é a posição de i no heap, ou -1 se i não está
#   _chaves _chaves[i] é a chave do item i
#
# Empates entre chaves iguais são desfeitos pelo menor índice, o que torna a
# ordem de remoção determinística.

FORA = -1   # valor de _qp para um item que não está na fila


# TAD de exceção para fila vazia
class Empty(Exception):
    pass


class FilaPrioridadeIndexada:

    __slots__ = '_n', '_pq', '_qp', '_chaves'

    def __init__ (self, capacidade):
        # cria uma fila vazia para os índices 0..capacidade-1
        self._n = 0
        self._pq = [0] * (capacidade + 1)
        self._qp = [FORA] * capacidade
        self._chaves = [None] * capacidade

    def __len__(self):
        # retorna o número de itens na fila
        return self._n

    def is_empty(self):
        # retorna True se a fila está vazia
        return self._n == 0

    def contem(self, i):
        # retorna True se o item i está na fila
        return self._qp[i] != FORA

    def chave(self, i):
        # retorna a chave do item i
        return self._chaves[i]

    def insere(self, i, chave):
        # insere o item i com a chave indicada
        self._n += 1
        self._qp[i] = self._n
        self._pq[self._n] = i
        self._chaves[i] = chave
        self._sobe(self._n)

    def diminuiChave(self, i, chave):
        # diminui a chave do item i, que já está na fila
        self._chaves[i] = chave
        self._sobe(self._qp[i])

    def removeMin(self):
        # remove e retorna o item de menor chave
        # sinaliza exceção se fila vazia
        if self.is_empty():
            raise Empty("Fila de prioridade vazia")
        minimo = self._pq[1]
        self._troca(1, self._n)
        self._n -= 1
        self._desce(1)
        self._qp[minimo] = FORA
        self._chaves[minimo] = None
        return minimo

    # -----------------------------------------------------------------------
    # Funções auxiliares do heap (posições 1.._n de _pq)
    # -----------------------------------------------------------------------

    def _menor(self, a, b):
        # retorna True se o item da posição a vem antes do item da posição b:
        # menor chave e, no empate, menor índice
        i = self._pq[a]
        j = self._pq[b]
        ci = self._chaves[i]
        cj = self._chaves[j]
        return ci < cj or (ci == cj and i < j)

    def _troca(self, a, b):
        # troca os itens das posições a e b, mantendo _qp consistente
        pq = self._pq
        pq[a], pq[b] = pq[b], pq[a]
        self._qp[pq[a]] = a
        self._qp[pq[b]] = b

    def _sobe(self, k):
        # sobe o item da posição k enquanto ele vier antes do pai
        while k > 1 and self._menor(k, k // 2):
            self._troca(k, k // 2)
            k //= 2

    def _desce(self, k):
        # desce o item da posição k enquanto algum filho vier antes dele
        while 2 * k <= self._n:
            j = 2 * k
            if j < self._n and self._menor(j + 1, j):
                j += 1
            if not self._menor(j, k):
                break
            self._troca(k, j)
            k = j


if __name__ == '__main__':
    # Testes
    import random

    # insere 10 itens com chaves aleatórias e remove todos: as chaves saem em ordem
    chaves = [random.randint(0, 20) for _ in range(10)]
    F = FilaPrioridadeIndexada(10)
    for i, c in enumerate(chaves):
        F.insere(i, c)
    print("chaves  =", chaves)
    saida = []
    while not F.is_empty():
        i = F.removeMin()
        saida.append((chaves[i], i))
    print("removidos (chave, índice) =", saida)
    assert saida == sorted(saida)

    # diminuiChave: o item 9 passa a ser o mínimo
    F = FilaPrioridadeIndexada(10)
    for i in range(10):
        F.insere(i, 100 + i)
    F.diminuiChave(9, 1)
    print("mínimo após diminuiChave(9, 1) =", F.removeMin())
    print("contem(9) =", F.contem(9), "| contem(0) =", F.contem(0), "| tamanho =", len(F))
    # remove 10 itens - vai dar exceção no último
    for k in range(10): F.removeMin()
