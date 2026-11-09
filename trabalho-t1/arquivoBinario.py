# Nome: Gabriel Falcone da Silva
# Matrícula: 2025130748
#
# TAD ArquivoBinario - simulação do armazenamento secundário
#
# Estrutura opaca responsável pelo acesso ao arquivo binário. O arquivo é
# visto como um vetor de posições de tamanho fixo, cada uma com um nó da árvore B:
#
#   offset = indice * tamanho do nó
#
# As posições liberadas pelas fusões de nós são guardadas em uma pilha e
# reaproveitadas nas próximas alocações, o que evita o crescimento do arquivo.

from no import No, tamanhoNo
from pilhaListaEncadeada import PilhaListaEncadeada


class ArquivoBinario:

    __slots__ = '_caminho', '_ordem', '_tamanho', '_arquivo', '_total', '_livres'

    def __init__ (self, caminho, ordem):
        # prepara o acesso ao arquivo, que só é criado na alocação do primeiro nó
        self._caminho = caminho
        self._ordem = ordem
        self._tamanho = tamanhoNo(ordem)
        self._arquivo = None
        self._total = 0                       # posições já utilizadas no arquivo
        self._livres = PilhaListaEncadeada()  # posições liberadas

    def aloca(self):
        # retorna o índice de uma posição disponível para um novo nó, dando
        # preferência às posições liberadas. O modo w+b descarta o conteúdo de
        # uma execução anterior, sendo que em cada execução se constrói uma nova árvore.
        if self._arquivo is None:
            self._arquivo = open(self._caminho, "w+b")
        if not self._livres.is_empty():
            return self._livres.pop()
        indice = self._total
        self._total += 1
        return indice

    def libera(self, indice):
        # marca a posição como disponível para uma alocação futura
        self._livres.push(indice)

    def le(self, indice):
        # posiciona o arquivo no offset do nó e reconstrói o nó a partir dos bytes
        self._arquivo.seek(indice * self._tamanho)
        return No.fromBytes(self._arquivo.read(self._tamanho), self._ordem)

    def escreve(self, indice, no):
        # posiciona o arquivo no offset do nó e grava os bytes do nó
        self._arquivo.seek(indice * self._tamanho)
        self._arquivo.write(no.toBytes(self._ordem))

    def fecha(self):
        # grava os dados pendentes e fecha o arquivo, que permanece no disco
        if self._arquivo is not None:
            self._arquivo.close()
            self._arquivo = None
