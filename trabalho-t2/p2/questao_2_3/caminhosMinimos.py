# Nome: Gabriel Falcone da Silva
# Matrícula: 2025130748
#
# TAD CaminhosMinimos - árvore de caminhos mínimos a partir do nó de origem
#
# Estrutura opaca com o resultado do algoritmo de Dijkstra:
#   _origem  índice do nó de origem
#   _dist    _dist[v] = custo do caminho mínimo da origem até v (INF se não há)
#   _pred    _pred[v] = nó anterior a v no caminho mínimo (-1 na origem e nos
#            nós inalcançáveis)
#
# Três implementações do Dijkstra, que dão o mesmo resultado:
#
#   dijkstraHeap      (v1) max-heap indexada sobre a lista de adjacências.
#                     O(E log V), que no grafo denso (E ~ V^2) é O(V^2 log V).
#   dijkstraDenso     (v2, v3) a cada passo, procura o nó pendente de menor
#                     distância por varredura de um vetor e relaxa a linha
#                     inteira de pesos do nó. O(V^2).
#   dijkstraHeapDenso (v4, questão 2.3, usada pelo trab2.py) max-heap indexada
#                     para escolher o próximo nó e relaxação da linha inteira
#                     de pesos, lida sob demanda. O(V^2 + K log V), com K o
#                     número de relaxações que melhoram uma distância.
#
# Questão 2.3: as filas usam a max-heap (FilaPrioridadeMax) com a
# transformação prioridade = -distância. O nó de maior prioridade é o de menor
# distância, e diminuir a distância de um nó é aumentar a sua prioridade.
#
# Em todas, a relaxação usa "<" estrito e, entre nós pendentes com a mesma
# distância, o de menor índice é fechado primeiro (na max-heap: mesma
# prioridade, menor índice primeiro). Por isso as versões geram exatamente os
# mesmos predecessores que a p1, mesmo quando há caminhos de mesmo custo.
#
# Os pesos são positivos: um nó já fechado nunca é melhorado de novo, então o
# Dijkstra denso não precisa marcar os nós fechados.

from filaPrioridadeMax import FilaPrioridadeMax
from grafo import numVerticesGrafo, nomeVerticeGrafo, origemGrafo
from grafo import arestasGrafo, pesosGrafo

INF = float("inf")
NENHUM = -1             # predecessor da origem e dos nós inalcançáveis
SEPARADOR = "  <- "     # separador entre os nós de um caminho na saída
FORMATO_LINHA = "SHORTEST PATH TO {}: {} (Distance: {:.2f})\n"


class CaminhosMinimos:

    __slots__ = '_origem', '_dist', '_pred'

    def __init__ (self, n, origem):
        # cria o resultado vazio: só a origem tem distância conhecida
        self._origem = origem
        self._dist = [INF] * n
        self._pred = [NENHUM] * n
        self._dist[origem] = 0.0


# ---------------------------------------------------------------------------
# Algoritmo de Dijkstra
# ---------------------------------------------------------------------------

# v1: Dijkstra com heap binário indexado (Sedgewick, DijkstraSP), agora com a
# max-heap e prioridade = -distância. Cada nó entra na fila quando é alcançado
# pela primeira vez; uma relaxação que melhora um nó que já está na fila
# aumenta a sua prioridade (increase-key).
def dijkstraHeap(G):
    n = numVerticesGrafo(G)
    s = origemGrafo(G)
    C = CaminhosMinimos(n, s)
    dist = C._dist
    pred = C._pred
    fila = FilaPrioridadeMax(n)
    fila.insere(s, -0.0)
    while not fila.is_empty():
        u = fila.removeMax()          # maior prioridade = menor distância
        du = dist[u]
        for v, w in arestasGrafo(G, u):
            nd = du + w
            if nd < dist[v]:
                dist[v] = nd
                pred[v] = u
                if fila.contem(v):
                    fila.aumentaPrioridade(v, -nd)
                else:
                    fila.insere(v, -nd)
    return C

# v4 (questão 2.3): Dijkstra com max-heap sobre as linhas densas de pesos.
# O próximo nó a ser fechado sai da raiz da max-heap (O(log V)) em vez da
# varredura de todos os pendentes (O(V)). Cada nó entra na fila quando é
# alcançado pela primeira vez, e cada melhora de distância é um
# aumentaPrioridade. A linha de u só é pedida ao grafo quando u é fechado (na
# representação sob demanda, é aí que ela é lida do arquivo). Um nó fechado
# nunca melhora (pesos positivos), então nunca volta para a fila.
def dijkstraHeapDenso(G):
    n = numVerticesGrafo(G)
    s = origemGrafo(G)
    C = CaminhosMinimos(n, s)
    dist = C._dist
    pred = C._pred
    fila = FilaPrioridadeMax(n)
    fila.insere(s, -0.0)
    while not fila.is_empty():
        u = fila.removeMax()          # maior prioridade = menor distância
        du = dist[u]
        # relaxa todas as arestas de u, como no Dijkstra denso. Peso INF
        # ("bomba") nunca melhora uma distância; o teste w > 0 (peso 0 = sem
        # aresta) só é avaliado quando a distância melhora
        for v, w in enumerate(pesosGrafo(G, u)):
            nd = du + w
            if nd < dist[v] and w > 0:
                dist[v] = nd
                pred[v] = u
                if fila.contem(v):
                    fila.aumentaPrioridade(v, -nd)
                else:
                    fila.insere(v, -nd)
    return C

# v2 e v3: Dijkstra com varredura de vetor, para grafos densos.
# Os nós pendentes ficam em uma lista em ordem crescente de índice. O min()
# com key percorre essa lista em C e, no empate, devolve o primeiro, ou seja,
# o de menor índice. A linha de pesos de u só é pedida ao grafo quando u é
# fechado; na representação sob demanda, é nesse momento que ela é lida do
# arquivo, e cada linha é lida uma única vez.
def dijkstraDenso(G):
    n = numVerticesGrafo(G)
    s = origemGrafo(G)
    C = CaminhosMinimos(n, s)
    dist = C._dist
    pred = C._pred
    pendentes = list(range(n))
    chave = dist.__getitem__
    while pendentes:
        u = min(pendentes, key=chave)
        du = dist[u]
        if du == INF:
            break   # os nós restantes são inalcançáveis
        pendentes.remove(u)
        # relaxa todas as arestas de u. Peso INF ("bomba") nunca melhora uma
        # distância; o teste w > 0 (peso 0 = sem aresta) só é avaliado quando
        # a distância melhora, o que é raro
        for v, w in enumerate(pesosGrafo(G, u)):
            nd = du + w
            if nd < dist[v] and w > 0:
                dist[v] = nd
                pred[v] = u
    return C


# ---------------------------------------------------------------------------
# Consultas
# ---------------------------------------------------------------------------

# Retorna True se existe caminho da origem até v
def alcancavel(C, v):
    return C._dist[v] < INF

# Retorna o custo do caminho mínimo até v, como deve aparecer na saída:
# segundo o enunciado, o custo é 0 quando não existe caminho
def distancia(C, v):
    return C._dist[v] if C._dist[v] < INF else 0.0

# Retorna o caminho mínimo até v como lista de nós, de v até a origem
# (a ordem em que ele é impresso). O caminho até a própria origem é
# [origem, origem], e o de um nó inalcançável é só [v].
def caminho(C, v):
    if v == C._origem:
        return [v, v]
    nos = [v]
    while C._pred[v] != NENHUM:
        v = C._pred[v]
        nos.append(v)
    return nos

# Retorna os nós ordenados pelo custo do caminho mínimo e, no empate, pelo
# índice (ordem canônica dos nomes), com o sorted() do Python: O(V log V).
def ordemPorCusto(C):
    return sorted(range(len(C._dist)), key=lambda v: (distancia(C, v), v))


# ---------------------------------------------------------------------------
# Saída
# ---------------------------------------------------------------------------

# Retorna a linha de saída do caminho mínimo até v
def linhaCaminho(C, G, v):
    nomes = SEPARADOR.join(nomeVerticeGrafo(G, u) for u in caminho(C, v))
    return FORMATO_LINHA.format(nomeVerticeGrafo(G, v), nomes, distancia(C, v))

# Grava no arquivo de saída um caminho mínimo por linha, na ordem dada
# (normalmente a de ordemPorCusto). As linhas são montadas em memória e
# gravadas com uma única escrita.
def escreveCaminhos(C, G, saida, ordem):
    saida.write("".join(linhaCaminho(C, G, v) for v in ordem))
