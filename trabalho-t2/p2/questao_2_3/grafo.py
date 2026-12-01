# Nome: Gabriel Falcone da Silva
# Matrícula: 2025130748
#
# TAD Grafo - rede de postos de transporte G(V, E, w), com arestas direcionadas
#
# O grafo é uma estrutura opaca: os campos são privados e o cliente só usa as
# funções públicas deste módulo. Os nós são identificados pelos índices
# 0..V-1 da ordem canônica (ver arquivoGrafo.py); os nomes servem só para a saída.
#
# Há três representações, escolhidas na criação, que formam as versões
# comparadas no relatório:
#
#   LISTA_ADJ    (v1) lista de adjacências: para cada nó u, uma lista de tuplas
#                (v, w) só com as arestas que existem. Todo o grafo fica em
#                memória como objetos Python: O(V + E) objetos.
#   MATRIZ       (v2) matriz de adjacências compacta: uma array('d') por nó,
#                com os V pesos (INF onde não há aresta). 8 * V^2 bytes.
#   SOB_DEMANDA  (v3) nada é carregado na criação: a linha do nó u é lida e
#                convertida do arquivo no momento em que é pedida. O(V) memória.
#
# Funções de acesso às arestas:
#   arestasGrafo(G, u) -> lista de (v, w) das arestas existentes (para o heap)
#   pesosGrafo(G, u)   -> os V pesos da linha de u, INF onde não há aresta
#                         (para o Dijkstra denso)

from array import array

from arquivoGrafo import ArquivoGrafo, INF

LISTA_ADJ = "lista"
MATRIZ = "matriz"
SOB_DEMANDA = "sob_demanda"
REPRESENTACOES = (LISTA_ADJ, MATRIZ, SOB_DEMANDA)


class Grafo:

    __slots__ = '_arquivo', '_representacao', '_linhas'

    def __init__ (self, caminho, representacao):
        # abre o arquivo de entrada; as linhas são carregadas por criaGrafo
        self._arquivo = ArquivoGrafo(caminho)
        self._representacao = representacao
        self._linhas = None   # adjacências (v1), matriz (v2) ou None (v3)


# ---------------------------------------------------------------------------
# Criação e liberação
# ---------------------------------------------------------------------------

# Retorna as arestas existentes de uma linha de pesos, como tuplas (v, w).
# Peso 0 ou INF ("bomba") significa ausência de aresta.
def _arestasDaLinha(pesos):
    return [(v, w) for v, w in enumerate(pesos) if 0 < w < INF]

# Cria o grafo descrito no arquivo de entrada, na representação indicada
def criaGrafo(caminho, representacao=SOB_DEMANDA):
    if representacao not in REPRESENTACOES:
        raise ValueError("representação desconhecida: {}".format(representacao))
    G = Grafo(caminho, representacao)
    n = G._arquivo.numNos()
    if representacao == LISTA_ADJ:
        G._linhas = [_arestasDaLinha(G._arquivo.leLinha(u)) for u in range(n)]
    elif representacao == MATRIZ:
        G._linhas = [array("d", G._arquivo.leLinha(u)) for u in range(n)]
    return G

# Fecha o arquivo de entrada e descarta as linhas carregadas
def liberaGrafo(G):
    G._arquivo.fecha()
    G._linhas = None


# ---------------------------------------------------------------------------
# Consultas
# ---------------------------------------------------------------------------

# Retorna o número de nós do grafo
def numVerticesGrafo(G):
    return G._arquivo.numNos()

# Retorna o nome do nó v (por exemplo, "node_3")
def nomeVerticeGrafo(G, v):
    return G._arquivo.nome(v)

# Retorna o índice do nó de origem (Vsrc)
def origemGrafo(G):
    return G._arquivo.origem()

# Retorna a representação usada pelo grafo
def representacaoGrafo(G):
    return G._representacao

# Retorna a lista de arestas (v, w) que saem de u
def arestasGrafo(G, u):
    if G._representacao == LISTA_ADJ:
        return G._linhas[u]
    return _arestasDaLinha(pesosGrafo(G, u))

# Retorna os V pesos das arestas que saem de u, indexados pelo destino.
# Nas posições sem aresta o peso é 0 ou INF, como no arquivo de entrada.
def pesosGrafo(G, u):
    if G._representacao == MATRIZ:
        return G._linhas[u]
    if G._representacao == SOB_DEMANDA:
        return G._arquivo.leLinha(u)
    pesos = [INF] * G._arquivo.numNos()
    for v, w in G._linhas[u]:
        pesos[v] = w
    return pesos
