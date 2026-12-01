# Nome: Gabriel Falcone da Silva
# Matrícula: 2025130748
#
# TAD FilaPrioridadeMax - fila de prioridade máxima indexada (max-heap binário)
#
# Versão "máxima" da IndexMinPQ de Sedgewick & Wayne (Algorithms, 4a ed.),
# usada pelo Dijkstra da questão 2.3. Cada item é um índice de nó 0..n-1
# associado a uma prioridade, e o item removido é sempre o de MAIOR prioridade.
#
# Como o Dijkstra precisa do nó de MENOR distância, o cliente usa a
# transformação prioridade = -distância (permitida pelo enunciado): a menor
# distância vira a maior prioridade, e diminuir a distância de um nó vira
# aumentar a sua prioridade (aumentaPrioridade, o "increase-key").
#
# Campos (todos privados):
#   _pq          heap de índices, a partir da posição 1 (_pq[0] não é usado)
#   _qp          inversa de _pq: _qp[i] é a posição de i no heap, ou -1 se i não está
#   _prioridades _prioridades[i] é a prioridade do item i
#
# Invariante da max-heap (verificado por _verificaInvariante nos testes):
#   para toda posição k > 1, o item de k // 2 (pai) vem antes do item de k,
#   isto é, tem prioridade maior ou, na mesma prioridade, índice menor.
# O desempate pelo menor índice torna a ordem de remoção determinística.
#
# Custos, com n itens na fila: insere, aumentaPrioridade e removeMax fazem no
# máximo lg n trocas (altura do heap); contem e prioridade são O(1).

FORA = -1   # valor de _qp para um item que não está na fila


# TAD de exceção para fila vazia
class Empty(Exception):
    pass


class FilaPrioridadeMax:

    __slots__ = '_n', '_pq', '_qp', '_prioridades'

    def __init__ (self, capacidade):
        # cria uma fila vazia para os índices 0..capacidade-1
        self._n = 0
        self._pq = [0] * (capacidade + 1)
        self._qp = [FORA] * capacidade
        self._prioridades = [None] * capacidade

    def __len__(self):
        # retorna o número de itens na fila
        return self._n

    def is_empty(self):
        # retorna True se a fila está vazia
        return self._n == 0

    def contem(self, i):
        # retorna True se o item i está na fila
        return self._qp[i] != FORA

    def prioridade(self, i):
        # retorna a prioridade do item i
        return self._prioridades[i]

    def insere(self, i, prioridade):
        # insere o item i com a prioridade indicada: entra na última posição
        # do heap e sobe até restaurar o invariante
        self._n += 1
        self._qp[i] = self._n
        self._pq[self._n] = i
        self._prioridades[i] = prioridade
        self._sobe(self._n)

    def aumentaPrioridade(self, i, prioridade):
        # aumenta a prioridade do item i, que já está na fila. Uma prioridade
        # maior só pode fazer o item subir; diminuí-la exigiria descer, então
        # é recusada para não quebrar o invariante silenciosamente.
        if prioridade < self._prioridades[i]:
            raise ValueError("aumentaPrioridade recebeu uma prioridade menor")
        self._prioridades[i] = prioridade
        self._sobe(self._qp[i])

    def removeMax(self):
        # remove e retorna o item de maior prioridade (a raiz do heap): o
        # último item vai para a raiz e desce até restaurar o invariante
        # sinaliza exceção se fila vazia
        if self.is_empty():
            raise Empty("Fila de prioridade vazia")
        maximo = self._pq[1]
        self._troca(1, self._n)
        self._n -= 1
        self._desce(1)
        self._qp[maximo] = FORA
        self._prioridades[maximo] = None
        return maximo

    # -----------------------------------------------------------------------
    # Funções auxiliares do heap (posições 1.._n de _pq)
    # -----------------------------------------------------------------------

    def _maior(self, a, b):
        # retorna True se o item da posição a vem antes do item da posição b:
        # maior prioridade e, no empate, menor índice
        i = self._pq[a]
        j = self._pq[b]
        pi = self._prioridades[i]
        pj = self._prioridades[j]
        return pi > pj or (pi == pj and i < j)

    def _troca(self, a, b):
        # troca os itens das posições a e b, mantendo _qp consistente
        pq = self._pq
        pq[a], pq[b] = pq[b], pq[a]
        self._qp[pq[a]] = a
        self._qp[pq[b]] = b

    def _sobe(self, k):
        # sobe o item da posição k enquanto ele vier antes do pai
        while k > 1 and self._maior(k, k // 2):
            self._troca(k, k // 2)
            k //= 2

    def _desce(self, k):
        # desce o item da posição k enquanto algum filho vier antes dele
        while 2 * k <= self._n:
            j = 2 * k
            if j < self._n and self._maior(j + 1, j):
                j += 1
            if not self._maior(j, k):
                break
            self._troca(k, j)
            k = j

    def _verificaInvariante(self):
        # retorna True se todo pai vem antes dos filhos e se _pq e _qp são
        # inversas uma da outra (usada só nos testes)
        for k in range(2, self._n + 1):
            if self._maior(k, k // 2):
                return False
        return all(self._qp[self._pq[k]] == k for k in range(1, self._n + 1))


if __name__ == '__main__':
    # Testes
    import random

    rng = random.Random(2026)

    # insere 10 itens com prioridades aleatórias e remove todos: as
    # prioridades saem em ordem decrescente (empate: menor índice primeiro)
    prioridades = [rng.randint(0, 20) for _ in range(10)]
    F = FilaPrioridadeMax(10)
    for i, p in enumerate(prioridades):
        F.insere(i, p)
        assert F._verificaInvariante()
    print("prioridades =", prioridades)
    saida = []
    while not F.is_empty():
        i = F.removeMax()
        assert F._verificaInvariante()
        saida.append((prioridades[i], i))
    print("removidos (prioridade, índice) =", saida)
    assert saida == sorted(saida, key=lambda x: (-x[0], x[1]))

    # uso no Dijkstra: prioridade = -distância. Com aumentos aleatórios de
    # prioridade, a ordem de remoção é a das distâncias crescentes
    n = 2000
    dist = [rng.uniform(0, 10000) for _ in range(n)]
    F = FilaPrioridadeMax(n)
    for i in range(n):
        F.insere(i, -dist[i])
    for _ in range(5000):
        i = rng.randrange(n)
        dist[i] -= rng.uniform(0, 100)
        F.aumentaPrioridade(i, -dist[i])
    assert F._verificaInvariante()
    ordem = [F.removeMax() for _ in range(n)]
    assert ordem == sorted(range(n), key=lambda i: (dist[i], i))
    print("2000 itens e 5000 aumentos de prioridade: ordem de remoção correta")

    # aumentaPrioridade com valor menor é recusado
    F = FilaPrioridadeMax(2)
    F.insere(0, 5)
    try:
        F.aumentaPrioridade(0, 1)
    except ValueError as e:
        print("aumentaPrioridade(0, 1) recusado:", e)
    print("contem(0) =", F.contem(0), "| contem(1) =", F.contem(1), "| tamanho =", len(F))
    # remove 2 itens - vai dar exceção no segundo
    for k in range(2): F.removeMax()
