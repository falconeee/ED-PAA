# Nome: Gabriel Falcone da Silva
# Matrícula: 2025130748
#
# TAD ArvoreB - árvore B de ordem d com os nós armazenados em arquivo binário
#
# A árvore é uma estrutura opaca: os campos são privados e o cliente só manipula
# a árvore através das funções públicas do módulo. Os nós existem em memória
# só durante uma operação; toda visita a um nó é uma leitura no arquivo e toda
# alteração é uma escrita.
#
# Limites de um nó em uma árvore de ordem d:
#   - máximo de d filhos e d - 1 chaves
#   - mínimo de ceil(d / 2) - 1 chaves, exceto na raiz, que tem no mínimo 1 chave
#
# Inserção e remoção são feitas de baixo para cima: a alteração ocorre primeiro e
# o estouro ou a falta de chaves é corrigido depois, no caminho de volta à raiz.
# Como os nós não guardam referência para o pai, o caminho percorrido na descida
# é empilhado. Cada item da pilha é a tupla (índice do nó, nó, posição do filho
# pelo qual a descida continuou).
#
# Esse sentido de correção também resolve as ordens ímpares, incluindo a ordem 3.
# Na fusão de um nó com falta de chaves com um irmão no mínimo, o nó resultante
# tem (min - 1) + min + 1 = 2 * min chaves, valor que nunca ultrapassa d - 1.

from arquivoBinario import ArquivoBinario
from filaListaEncadeada import FilaListaEncadeada
from no import No, NO_NULO
from pilhaListaEncadeada import PilhaListaEncadeada


class ArvoreB:

    __slots__ = '_ordem', '_raiz', '_numNos', '_maxChaves', '_minChaves', '_disco'

    def __init__ (self, ordem, caminhoArquivo):
        # cria uma árvore vazia
        self._ordem = ordem
        self._raiz = NO_NULO
        self._numNos = 0
        self._maxChaves = ordem - 1
        self._minChaves = (ordem + 1) // 2 - 1   # ceil(d / 2) - 1
        self._disco = ArquivoBinario(caminhoArquivo, ordem)


# ---------------------------------------------------------------------------
# Criação, consulta e liberação
# ---------------------------------------------------------------------------

# Cria uma árvore B vazia de ordem d, armazenada no arquivo indicado
def criaArvoreB(ordem, caminhoArquivo):
    return ArvoreB(ordem, caminhoArquivo)

# Retorna o número de nós da árvore
def numNosArvoreB(T):
    return T._numNos

# Fecha o arquivo da árvore. O arquivo binário permanece no disco.
def liberaArvoreB(T):
    T._disco.fecha()

# Grava um novo nó em uma posição disponível e retorna o índice dessa posição
def _alocaNo(T, no):
    indice = T._disco.aloca()
    T._disco.escreve(indice, no)
    T._numNos += 1
    return indice

# Devolve ao arquivo a posição de um nó que deixou de existir
def _liberaNo(T, indice):
    T._disco.libera(indice)
    T._numNos -= 1


# ---------------------------------------------------------------------------
# Busca
# ---------------------------------------------------------------------------

# Procura a chave k a partir da raiz, com uma leitura no arquivo por nível.
# Retorna o par (índice do nó, posição da chave no nó) ou None se k não existe.
def buscaArvoreB(T, k):
    indice = T._raiz
    while indice != NO_NULO:
        no = T._disco.le(indice)
        i = no.localiza(k)
        if no.contem(i, k):
            return indice, i
        if no.ehFolha():
            return None
        indice = no.filho(i)
    return None


# ---------------------------------------------------------------------------
# Inserção
# ---------------------------------------------------------------------------

# Insere o par (k, registro) na árvore. Se a chave k já existe, apenas atualiza
# o registro, sem alterar a estrutura. Toda chave nova é inserida em uma folha.
def insereArvoreB(T, k, registro):
    # o primeiro nó da árvore é criado aqui, junto com o arquivo binário
    if T._raiz == NO_NULO:
        raiz = No(True)
        raiz.insereEntrada(0, k, registro)
        T._raiz = _alocaNo(T, raiz)
        return

    # desce até a folha de destino, empilhando o caminho
    caminho = PilhaListaEncadeada()
    indice = T._raiz
    no = T._disco.le(indice)
    i = no.localiza(k)
    while not no.contem(i, k) and not no.ehFolha():
        caminho.push((indice, no, i))
        indice = no.filho(i)
        no = T._disco.le(indice)
        i = no.localiza(k)

    # chave repetida: atualiza o registro no próprio nó em que ela está
    if no.contem(i, k):
        no.defineRegistro(i, registro)
        T._disco.escreve(indice, no)
        return

    # a folha pode ficar temporariamente com d chaves, somente em memória
    no.insereEntrada(i, k, registro)
    _corrigeEstouro(T, caminho, indice, no)

# Divide o nó enquanto ele exceder o máximo de chaves, promovendo o mediano para
# o pai, e grava os nós alterados. A divisão pode se propagar até a raiz, e nesse
# caso a árvore cresce em altura com a criação de uma nova raiz.
def _corrigeEstouro(T, caminho, indice, no):
    mediano = (T._ordem - 1) // 2
    while no.numChaves() > T._maxChaves:
        k, registro, direito = no.divide(mediano)
        indiceDireito = _alocaNo(T, direito)
        T._disco.escreve(indice, no)

        # a raiz foi dividida: a nova raiz tem o mediano e os dois nós como filhos
        if caminho.is_empty():
            raiz = No(False)
            raiz.insereEntrada(0, k, registro)
            raiz.insereFilho(0, indice)
            raiz.insereFilho(1, indiceDireito)
            T._raiz = _alocaNo(T, raiz)
            return

        # o mediano sobe para o pai, com o novo nó à direita do nó dividido
        indice, no, i = caminho.pop()
        no.insereEntrada(i, k, registro)
        no.insereFilho(i + 1, indiceDireito)
    T._disco.escreve(indice, no)


# ---------------------------------------------------------------------------
# Remoção
# ---------------------------------------------------------------------------

# Remove a chave k da árvore. Uma chave inexistente não altera a árvore.
# Uma chave em nó interno é substituída pelo predecessor, a maior chave da
# subárvore à esquerda, de modo que a remoção física sempre ocorre em uma folha.
def removeArvoreB(T, k):
    if T._raiz == NO_NULO:
        return

    # desce até o nó que contém k, empilhando o caminho
    caminho = PilhaListaEncadeada()
    indice = T._raiz
    no = T._disco.le(indice)
    i = no.localiza(k)
    while not no.contem(i, k):
        if no.ehFolha():
            return
        caminho.push((indice, no, i))
        indice = no.filho(i)
        no = T._disco.le(indice)
        i = no.localiza(k)

    if no.ehFolha():
        no.removeEntrada(i)
    else:
        indice, no = _substituiPeloPredecessor(T, caminho, indice, no, i)
    _corrigeFaltaDeChaves(T, caminho, indice, no)

# Substitui a chave da posição i do nó interno pelo seu predecessor, que é retirado
# da folha mais à direita da subárvore esquerda. O caminho até essa folha é
# empilhado. Retorna o índice e o nó da folha, que ainda precisa ser gravada.
def _substituiPeloPredecessor(T, caminho, indice, no, i):
    interno, indiceInterno = no, indice
    caminho.push((indice, no, i))
    indice = no.filho(i)
    no = T._disco.le(indice)
    while not no.ehFolha():
        ultimo = no.numFilhos() - 1
        caminho.push((indice, no, ultimo))
        indice = no.filho(ultimo)
        no = T._disco.le(indice)

    chave, registro = no.removeEntrada(no.numChaves() - 1)
    interno.defineEntrada(i, chave, registro)
    T._disco.escreve(indiceInterno, interno)
    return indice, no

# Corrige o nó que ficou abaixo do mínimo de chaves e grava os nós alterados.
# Ordem de tentativa: empréstimo do irmão esquerdo, empréstimo do irmão direito e
# fusão. A fusão retira uma chave do pai, que pode ficar com falta de chaves, e
# por isso a correção continua no nível de cima.
def _corrigeFaltaDeChaves(T, caminho, indice, no):
    while no.numChaves() < T._minChaves and not caminho.is_empty():
        indicePai, pai, i = caminho.pop()

        # irmão esquerdo com chave sobrando
        if i > 0:
            indiceEsquerdo = pai.filho(i - 1)
            esquerdo = T._disco.le(indiceEsquerdo)
            if esquerdo.numChaves() > T._minChaves:
                _emprestaDoEsquerdo(pai, i, no, esquerdo)
                T._disco.escreve(indiceEsquerdo, esquerdo)
                T._disco.escreve(indice, no)
                T._disco.escreve(indicePai, pai)
                return

        # irmão direito com chave sobrando
        if i < pai.numChaves():
            indiceDireito = pai.filho(i + 1)
            direito = T._disco.le(indiceDireito)
            if direito.numChaves() > T._minChaves:
                _emprestaDoDireito(pai, i, no, direito)
                T._disco.escreve(indiceDireito, direito)
                T._disco.escreve(indice, no)
                T._disco.escreve(indicePai, pai)
                return

        # nenhum irmão pode ceder: funde com o direito se o nó for o primeiro
        # filho e com o esquerdo nos demais casos
        if i == 0:
            _fundeFilhos(T, pai, 0, indice, no, indiceDireito, direito)
        else:
            _fundeFilhos(T, pai, i - 1, indiceEsquerdo, esquerdo, indice, no)
        indice, no = indicePai, pai

    # somente a raiz pode chegar aqui sem nenhuma chave
    if no.numChaves() == 0:
        _reduzRaiz(T, indice, no)
    else:
        T._disco.escreve(indice, no)

# Redistribuição: o separador desce do pai para o início do nó e a maior chave do
# irmão esquerdo sobe para o lugar do separador. O filho mais à direita do irmão
# passa a ser o primeiro filho do nó.
def _emprestaDoEsquerdo(pai, i, no, esquerdo):
    no.insereEntrada(0, pai.chave(i - 1), pai.registro(i - 1))
    chave, registro = esquerdo.removeEntrada(esquerdo.numChaves() - 1)
    pai.defineEntrada(i - 1, chave, registro)
    if not esquerdo.ehFolha():
        no.insereFilho(0, esquerdo.removeFilho(esquerdo.numFilhos() - 1))

# Redistribuição: o separador desce do pai para o final do nó e a menor chave do
# irmão direito sobe para o lugar do separador. O primeiro filho do irmão passa a
# ser o último filho do nó.
def _emprestaDoDireito(pai, i, no, direito):
    no.insereEntrada(no.numChaves(), pai.chave(i), pai.registro(i))
    chave, registro = direito.removeEntrada(0)
    pai.defineEntrada(i, chave, registro)
    if not direito.ehFolha():
        no.insereFilho(no.numFilhos(), direito.removeFilho(0))

# Concatenação: o separador da posição i do pai e todo o conteúdo do filho direito
# passam para o filho esquerdo, e a posição do filho direito é liberada no arquivo.
# O pai é gravado pela função que o corrige em seguida.
def _fundeFilhos(T, pai, i, indiceEsquerdo, esquerdo, indiceDireito, direito):
    chave, registro = pai.removeEntrada(i)
    pai.removeFilho(i + 1)
    esquerdo.absorve(chave, registro, direito)
    T._disco.escreve(indiceEsquerdo, esquerdo)
    _liberaNo(T, indiceDireito)

# Trata a raiz que ficou sem chaves. Se ela é uma folha, a árvore fica vazia. Caso
# contrário, a raiz tem um único filho, que passa a ser a raiz, e a altura diminui.
def _reduzRaiz(T, indice, raiz):
    T._raiz = NO_NULO if raiz.ehFolha() else raiz.filho(0)
    _liberaNo(T, indice)


# ---------------------------------------------------------------------------
# Impressão
# ---------------------------------------------------------------------------

# Escreve a árvore em largura no arquivo de saída, com uma linha por nível.
# O tamanho da fila no início de cada volta é o número de nós daquele nível.
def imprimeArvoreB(T, saida):
    saida.write("-- ARVORE B\n")
    if T._raiz == NO_NULO:
        return
    F = FilaListaEncadeada()
    F.enqueue(T._raiz)
    while not F.is_empty():
        for _ in range(len(F)):
            no = T._disco.le(F.dequeue())
            saida.write(no.texto())
            for i in range(no.numFilhos()):
                F.enqueue(no.filho(i))
        saida.write("\n")
