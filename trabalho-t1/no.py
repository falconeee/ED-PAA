# Nome: Gabriel Falcone da Silva
# Matrícula: 2025130748
#
# TAD No - nó de uma árvore B com representação de tamanho fixo em bytes
#
# O nó é uma estrutura opaca: os campos (_folha, _chaves, _registros, _filhos)
# são privados e os demais módulos só manipulam o nó através dos métodos desta
# classe. Os filhos não são referências para objetos, e sim índices das posições
# ocupadas pelos nós no arquivo binário.
#
# Layout em bytes de um nó de uma árvore de ordem d (sem preenchimento automático):
#
#   número de chaves    int              4 bytes
#   flag de folha       bool             1 byte
#   chaves              (d - 1) * int64  8 * (d - 1) bytes
#   registros           (d - 1) * int64  8 * (d - 1) bytes
#   filhos              d * int          4 * d bytes
#
# O espaço não utilizado é preenchido com valores neutros, o que garante que
# todos os nós de uma mesma árvore ocupem exatamente o mesmo número de bytes.

import struct

# índice que representa a ausência de um nó (equivalente ao ponteiro nulo)
NO_NULO = -1


# Retorna a string de formato do struct para um nó de uma árvore de ordem d.
# O prefixo '<' fixa a ordem dos bytes e desativa o alinhamento automático.
def formatoNo(ordem):
    return "<i?{0}q{0}q{1}i".format(ordem - 1, ordem)

# Retorna o tamanho em bytes de um nó (equivalente ao sizeof() da linguagem C)
def tamanhoNo(ordem):
    return struct.calcsize(formatoNo(ordem))


class No:

    __slots__ = '_folha', '_chaves', '_registros', '_filhos'

    def __init__ (self, folha):
        # cria um nó vazio
        self._folha = folha
        self._chaves = []
        self._registros = []
        self._filhos = []

    # -----------------------------------------------------------------------
    # Consultas
    # -----------------------------------------------------------------------

    def numChaves(self):
        # retorna o número de chaves armazenadas no nó
        return len(self._chaves)

    def numFilhos(self):
        # retorna o número de filhos do nó (zero para uma folha)
        return len(self._filhos)

    def ehFolha(self):
        # retorna True se o nó é uma folha
        return self._folha

    def chave(self, i):
        # retorna a chave da posição i
        return self._chaves[i]

    def registro(self, i):
        # retorna o registro indexado pela chave da posição i
        return self._registros[i]

    def filho(self, i):
        # retorna o índice, no arquivo binário, do filho da posição i
        return self._filhos[i]

    def localiza(self, k):
        # retorna a menor posição i tal que chave(i) >= k, por busca binária.
        # Se todas as chaves forem menores que k, retorna numChaves(). Em ambos
        # os casos, i também é a posição do filho por onde a descida continua.
        inicio = 0
        fim = len(self._chaves)
        while inicio < fim:
            meio = (inicio + fim) // 2
            if self._chaves[meio] < k:
                inicio = meio + 1
            else:
                fim = meio
        return inicio

    def contem(self, i, k):
        # retorna True se a posição i, obtida de localiza(k), guarda a chave k
        return i < len(self._chaves) and self._chaves[i] == k

    def texto(self):
        # retorna o nó no formato de impressão [key: a, key: b, ]
        return "[" + "".join("key: {}, ".format(k) for k in self._chaves) + "]"

    # -----------------------------------------------------------------------
    # Modificações
    # -----------------------------------------------------------------------

    def defineRegistro(self, i, registro):
        # substitui o registro da posição i, mantendo a chave
        self._registros[i] = registro

    def defineEntrada(self, i, chave, registro):
        # substitui o par (chave, registro) da posição i
        self._chaves[i] = chave
        self._registros[i] = registro

    def insereEntrada(self, i, chave, registro):
        # insere o par (chave, registro) na posição i, deslocando os seguintes
        self._chaves.insert(i, chave)
        self._registros.insert(i, registro)

    def removeEntrada(self, i):
        # remove e retorna o par (chave, registro) da posição i
        return self._chaves.pop(i), self._registros.pop(i)

    def insereFilho(self, i, filho):
        # insere o índice de um filho na posição i, deslocando os seguintes
        self._filhos.insert(i, filho)

    def removeFilho(self, i):
        # remove e retorna o índice do filho da posição i
        return self._filhos.pop(i)

    def divide(self, mediano):
        # divide o nó ao redor da chave da posição mediano. O nó atual mantém o
        # que vem antes do mediano e um novo nó recebe o que vem depois.
        # Retorna a chave e o registro promovidos e o novo nó (irmão direito).
        direito = No(self._folha)
        direito._chaves = self._chaves[mediano + 1:]
        direito._registros = self._registros[mediano + 1:]
        chave = self._chaves[mediano]
        registro = self._registros[mediano]
        self._chaves = self._chaves[:mediano]
        self._registros = self._registros[:mediano]
        if not self._folha:
            direito._filhos = self._filhos[mediano + 1:]
            self._filhos = self._filhos[:mediano + 1]
        return chave, registro, direito

    def absorve(self, chave, registro, direito):
        # concatena ao nó atual a chave separadora vinda do pai e todo o
        # conteúdo do irmão direito
        self._chaves.append(chave)
        self._registros.append(registro)
        self._chaves.extend(direito._chaves)
        self._registros.extend(direito._registros)
        self._filhos.extend(direito._filhos)

    # -----------------------------------------------------------------------
    # Conversão de e para bytes
    # -----------------------------------------------------------------------

    def toBytes(self, ordem):
        # converte o nó para a sequência de bytes de tamanho fixo. O nó nunca é
        # gravado com d chaves: o estouro da inserção é resolvido antes da escrita.
        vagas = ordem - 1 - len(self._chaves)
        vagasFilhos = ordem - len(self._filhos)
        return struct.pack(formatoNo(ordem),
                           len(self._chaves),
                           self._folha,
                           *(self._chaves + [0] * vagas),
                           *(self._registros + [0] * vagas),
                           *(self._filhos + [NO_NULO] * vagasFilhos))

    @classmethod
    def fromBytes(cls, dados, ordem):
        # reconstrói um nó a partir da sequência de bytes lida do arquivo
        campos = struct.unpack(formatoNo(ordem), dados)
        n = campos[0]
        no = cls(campos[1])
        inicioRegistros = 2 + (ordem - 1)
        inicioFilhos = inicioRegistros + (ordem - 1)
        no._chaves = list(campos[2:2 + n])
        no._registros = list(campos[inicioRegistros:inicioRegistros + n])
        if not no._folha:
            no._filhos = list(campos[inicioFilhos:inicioFilhos + n + 1])
        return no
