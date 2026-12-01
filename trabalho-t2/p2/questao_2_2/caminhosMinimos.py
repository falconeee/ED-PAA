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
#   _fechados nós na ordem em que o Dijkstra os fechou (questão 2.2), que é
#            uma ordem não decrescente de custo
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
# Em ambas, a relaxação usa "<" estrito e, entre nós pendentes com a mesma
# distância, o de menor índice é fechado primeiro. Por isso as versões geram
# exatamente os mesmos predecessores, mesmo quando há caminhos de mesmo custo.
#
# Os pesos são positivos: um nó já fechado nunca é melhorado de novo, então o
# Dijkstra denso não precisa marcar os nós fechados.

from filaPrioridade import FilaPrioridadeIndexada
from ordenacao import insertion_sort
from grafo import numVerticesGrafo, nomeVerticeGrafo, origemGrafo
from grafo import arestasGrafo, pesosGrafo

INF = float("inf")
NENHUM = -1             # predecessor da origem e dos nós inalcançáveis
SEPARADOR = "  <- "     # separador entre os nós de um caminho na saída
FORMATO_LINHA = "SHORTEST PATH TO {}: {} (Distance: {:.2f})\n"


class CaminhosMinimos:

    __slots__ = '_origem', '_dist', '_pred', '_fechados'

    def __init__ (self, n, origem):
        # cria o resultado vazio: só a origem tem distância conhecida
        self._origem = origem
        self._dist = [INF] * n
        self._pred = [NENHUM] * n
        self._fechados = []
        self._dist[origem] = 0.0


# ---------------------------------------------------------------------------
# Algoritmo de Dijkstra
# ---------------------------------------------------------------------------

# v1: Dijkstra com heap binário indexado (Sedgewick, DijkstraSP).
# Cada nó entra na fila quando é alcançado pela primeira vez; uma relaxação
# que melhora um nó que já está na fila vira um decrease-key.
def dijkstraHeap(G):
    n = numVerticesGrafo(G)
    s = origemGrafo(G)
    C = CaminhosMinimos(n, s)
    dist = C._dist
    pred = C._pred
    fila = FilaPrioridadeIndexada(n)
    fila.insere(s, 0.0)
    while not fila.is_empty():
        u = fila.removeMin()
        C._fechados.append(u)
        du = dist[u]
        for v, w in arestasGrafo(G, u):
            nd = du + w
            if nd < dist[v]:
                dist[v] = nd
                pred[v] = u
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
    pred = C._pred
    pendentes = list(range(n))
    chave = dist.__getitem__
    while pendentes:
        u = min(pendentes, key=chave)
        du = dist[u]
        if du == INF:
            break   # os nós restantes são inalcançáveis
        pendentes.remove(u)
        C._fechados.append(u)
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

# Retorna o custo de v em centavos inteiros, exatamente o valor impresso com
# 2 casas decimais. Comparar centavos evita que dois custos iguais na saída
# (732.8 e 732.8000000000001, ambos "732.80") sejam tratados como diferentes.
def centavos(C, v):
    return round(distancia(C, v) * 100)

# Algoritmos de ordenação disponíveis para ordemPorCusto (questão 2.2)
TIMSORT = "timsort"     # list.sort() do Python (padrão, usado pelo trab2.py)
INSERCAO = "insercao"   # insertion sort do Laboratório 04 (ordenacao.py)
ORDENACOES = (TIMSORT, INSERCAO)

# Questão 2.2: retorna os nós ordenados pelo custo e, dentro do mesmo custo,
# pelo nome do nó destino (ordem canônica <string>_<número>, que é a ordem
# dos índices). A chave é o par (custo em centavos, índice), comparado como
# inteiros. A ordenação recebe a ordem de fechamento do Dijkstra, que já está
# em ordem não decrescente de custo: só os nós de mesmo custo podem estar fora
# da ordem dos nomes. Os nós inalcançáveis (custo 0 na saída) vão no fim da
# entrada e são levados para junto da origem pela própria ordenação.
#
# Custo, com V nós e I inversões (pares de mesmo custo fora da ordem dos nomes):
#   - montar as chaves: O(V);
#   - TIMSORT: o list.sort() detecta os trechos já ordenados da entrada, então
#     custa O(V + I log V) no pior caso e fica perto de O(V) aqui, em C;
#   - INSERCAO: O(V + I), mas executado em Python, comparação a comparação.
# Nos casos médios, I fica em torno de 21 mil, porque os custos se concentram
# em poucas centenas de valores distintos. Medido no medio_1: chaves 0.6 ms,
# TIMSORT 0.2 ms, INSERCAO 10 ms, contra 1.0 ms do sorted() da p1, que ordena
# do zero por (float, índice) em O(V log V).
def ordemPorCusto(C, algoritmo=TIMSORT):
    inalcancaveis = [v for v in range(len(C._dist)) if C._dist[v] == INF]
    chaves = [(centavos(C, v), v) for v in C._fechados + inalcancaveis]
    if algoritmo == INSERCAO:
        insertion_sort(chaves, 0, len(chaves) - 1)
    else:
        chaves.sort()
    return [v for _, v in chaves]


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
