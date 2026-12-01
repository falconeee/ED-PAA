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
#   _nos     _nos[v] = número de nós do caminho escolhido até v, contando a
#            origem e o próprio v (1 na origem, 0 nos inalcançáveis)
#
# Questão 2.1: o caminho escolhido é determinístico. Entre os caminhos de
# custo mínimo, fica o de MENOR NÚMERO DE NÓS; se ainda houver empate, fica o
# de MENOR PREDECESSOR na ordem canônica dos nomes, o que equivale a escolher
# o caminho impresso ("v <- pred <- ...") lexicograficamente menor. Ou seja,
# cada nó v guarda o melhor par (custo, número de nós, predecessor), na ordem
# lexicográfica. Custos são considerados iguais quando diferem em até
# TOLERANCIA: os pesos têm 2 casas decimais, então custos realmente diferentes
# diferem em pelo menos 0.01, e o erro de arredondamento das somas em float
# (732.8 contra 732.8000000000001) fica muitas ordens de grandeza abaixo disso.
#
# Duas implementações do Dijkstra, que dão o mesmo resultado:
#
#   dijkstraHeap  (v1) fila de prioridade indexada (heap binário) sobre a lista
#                 de adjacências. O(E log V), que no grafo denso (E ~ V^2) é
#                 O(V^2 log V).
#   dijkstraDenso (v2, v3) a cada passo, procura o nó pendente de menor
#                 distância por varredura de um vetor e relaxa a linha inteira
#                 de pesos do nó. O(V^2), que é ótimo para grafos densos.
#
# Em ambas, a relaxação segue a mesma regra (_relaxa), e as versões geram
# exatamente os mesmos caminhos.
#
# Por que o Dijkstra continua correto com o critério da questão 2.1: o menor
# peso é 0.1, muito maior que TOLERANCIA, então todo predecessor u de um
# caminho de custo mínimo até v tem distância estritamente menor que a de v e
# é fechado antes de v, já com _nos[u] definitivo. Quando v é fechado, todos
# os seus candidatos a predecessor já foram comparados. Pela mesma razão, um
# nó já fechado nunca é alterado de novo, e o Dijkstra denso não precisa
# marcar os nós fechados.

from filaPrioridade import FilaPrioridadeIndexada
from grafo import numVerticesGrafo, nomeVerticeGrafo, origemGrafo
from grafo import arestasGrafo, pesosGrafo

INF = float("inf")
NENHUM = -1             # predecessor da origem e dos nós inalcançáveis
TOLERANCIA = 1e-6       # diferença máxima entre dois custos considerados iguais
SEPARADOR = "  <- "     # separador entre os nós de um caminho na saída
FORMATO_LINHA = "SHORTEST PATH TO {}: {} (Distance: {:.2f})\n"


class CaminhosMinimos:

    __slots__ = '_origem', '_dist', '_pred', '_nos'

    def __init__ (self, n, origem):
        # cria o resultado vazio: só a origem tem distância conhecida
        self._origem = origem
        self._dist = [INF] * n
        self._pred = [NENHUM] * n
        self._nos = [0] * n
        self._dist[origem] = 0.0
        self._nos[origem] = 1


# ---------------------------------------------------------------------------
# Algoritmo de Dijkstra
# ---------------------------------------------------------------------------

# Questão 2.1: relaxa a aresta (u, v), de custo total nd, já sabendo que nd não
# é maior que o custo atual de v além da TOLERANCIA. Retorna True se a
# distância de v diminuiu (o Dijkstra com heap precisa atualizar a fila).
#   - custo estritamente menor: v passa a ser alcançado por u;
#   - mesmo custo: troca para u se o caminho por u tiver menos nós ou, com o
#     mesmo número de nós, se u vier antes do predecessor atual. A distância
#     não muda nesse caso (a diferença é menor que TOLERANCIA e não aparece
#     com 2 casas decimais).
def _relaxa(C, u, v, nd):
    nos = C._nos[u] + 1
    if nd < C._dist[v] - TOLERANCIA:
        C._dist[v] = nd
        C._pred[v] = u
        C._nos[v] = nos
        return True
    if nos < C._nos[v] or (nos == C._nos[v] and u < C._pred[v]):
        C._pred[v] = u
        C._nos[v] = nos
    return False

# v1: Dijkstra com heap binário indexado (Sedgewick, DijkstraSP).
# Cada nó entra na fila quando é alcançado pela primeira vez; uma relaxação
# que melhora um nó que já está na fila vira um decrease-key.
def dijkstraHeap(G):
    n = numVerticesGrafo(G)
    s = origemGrafo(G)
    C = CaminhosMinimos(n, s)
    dist = C._dist
    fila = FilaPrioridadeIndexada(n)
    fila.insere(s, 0.0)
    while not fila.is_empty():
        u = fila.removeMin()
        du = dist[u]
        for v, w in arestasGrafo(G, u):
            nd = du + w
            if nd < dist[v] + TOLERANCIA and _relaxa(C, u, v, nd):
                if fila.contem(v):
                    fila.diminuiChave(v, nd)
                else:
                    fila.insere(v, nd)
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
    limite = [INF] * n          # limite[v] = dist[v] + TOLERANCIA
    limite[s] = TOLERANCIA
    pendentes = list(range(n))
    chave = dist.__getitem__
    while pendentes:
        u = min(pendentes, key=chave)
        du = dist[u]
        if du == INF:
            break   # os nós restantes são inalcançáveis
        pendentes.remove(u)
        # relaxa todas as arestas de u. Peso INF ("bomba") nunca melhora uma
        # distância. limite[v] = dist[v] + TOLERANCIA mantém um único teste
        # por aresta no laço; o teste w > 0 (peso 0 = sem aresta) e a função
        # _relaxa só são executados quando o custo melhora ou empata, o que é raro
        for v, w in enumerate(pesosGrafo(G, u)):
            nd = du + w
            if nd < limite[v] and w > 0 and _relaxa(C, u, v, nd):
                limite[v] = nd + TOLERANCIA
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

# Retorna o número de nós do caminho escolhido até v (questão 2.1)
def numNos(C, v):
    return C._nos[v]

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
