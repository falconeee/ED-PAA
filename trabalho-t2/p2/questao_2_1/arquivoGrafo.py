# Nome: Gabriel Falcone da Silva
# Matrícula: 2025130748
#
# TAD ArquivoGrafo - acesso ao arquivo de entrada
#
# Estrutura opaca responsável por todo acesso ao arquivo de entrada. Formato:
#
#   node_0                       <- nó de origem (Vsrc)
#   node_0, 10, 0, 5, 0          <- uma linha por nó: nome e V - 1 pesos
#   node_1, 0, 1, 2, 0
#   ...
#
# A linha do nó i traz os pesos das arestas (i, k) para todo k != i, na ordem
# canônica dos nós. Peso 0 ou "bomba" significa que a aresta não existe.
#
# Ordem canônica: <string> _ <número>, comparando a parte textual como string
# e o sufixo como número (node_9 < node_10). As linhas podem vir fora dessa
# ordem no arquivo, então os nomes são ordenados depois da leitura.
#
# Na abertura, o arquivo é percorrido uma única vez para guardar, de cada
# linha, apenas o nome do nó e o offset (em bytes) em que a linha começa. Os
# pesos não são convertidos nessa varredura: leLinha(i) posiciona o arquivo no
# offset da linha i e converte só aquela linha. Assim, o grafo pode ser lido
# linha a linha sob demanda, sem nunca ficar inteiro em memória.

INF = float("inf")


# Chave da ordem canônica de um nome no formato <string>_<número>.
# Nomes fora desse formato são comparados apenas como string (sufixo -1).
def chaveNome(nome):
    prefixo, separador, sufixo = nome.rpartition("_")
    if separador and sufixo.isdigit():
        return (prefixo, int(sufixo))
    return (nome, -1)

# Retorna o nome de uma linha de nó (texto antes da primeira vírgula)
def _nomeDaLinha(linha):
    virgula = linha.find(b",")
    if virgula < 0:
        return linha.strip().decode()   # nó sem pesos (grafo com um único nó)
    return linha[:virgula].strip().decode()


class ArquivoGrafo:

    __slots__ = '_arquivo', '_origem', '_nomes', '_offsets', '_indices'

    def __init__ (self, caminho):
        # abre o arquivo em modo binário (offsets exatos, independentes do
        # fim de linha \n ou \r\n) e monta o índice das linhas
        self._arquivo = open(caminho, "rb")
        self._origem = None
        nomes = []
        offsets = []
        offset = 0
        for linha in self._arquivo:
            if linha.strip():   # linhas em branco são ignoradas
                if self._origem is None:
                    self._origem = linha.strip().decode()
                else:
                    nomes.append(_nomeDaLinha(linha))
                    offsets.append(offset)
            offset += len(linha)
        if self._origem is None or not nomes:
            raise ValueError("arquivo de entrada sem nós")

        # ordena as linhas na ordem canônica dos nomes
        ordem = sorted(range(len(nomes)), key=lambda i: chaveNome(nomes[i]))
        self._nomes = [nomes[i] for i in ordem]
        self._offsets = [offsets[i] for i in ordem]
        self._indices = {nome: i for i, nome in enumerate(self._nomes)}
        if self._origem not in self._indices:
            raise ValueError("nó de origem {} não existe na rede".format(self._origem))

    def numNos(self):
        # retorna o número de nós (|V|)
        return len(self._nomes)

    def nome(self, i):
        # retorna o nome do nó de índice i
        return self._nomes[i]

    def origem(self):
        # retorna o índice do nó de origem
        return self._indices[self._origem]

    def leLinha(self, i):
        # lê e converte a linha do nó i. Retorna a lista com os V pesos das
        # arestas que saem de i, indexada pelo nó de destino, com INF na
        # posição do próprio i. "bomba" vira INF ainda nos bytes, o que deixa a
        # conversão inteira para o map(float, ...), implementado em C.
        self._arquivo.seek(self._offsets[i])
        linha = self._arquivo.readline().rstrip().rstrip(b",")
        campos = linha.replace(b"bomba", b"inf").split(b",")
        pesos = list(map(float, campos[1:]))
        if len(pesos) != len(self._nomes) - 1:
            raise ValueError("a linha de {} tem {} pesos, esperados {}".format(
                self._nomes[i], len(pesos), len(self._nomes) - 1))
        pesos.insert(i, INF)    # a diagonal é omitida no arquivo
        return pesos

    def fecha(self):
        # fecha o arquivo de entrada
        if self._arquivo is not None:
            self._arquivo.close()
            self._arquivo = None
