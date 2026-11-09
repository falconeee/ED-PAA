# Trabalho T1: Árvore B em arquivo binário

**Aluno:** Gabriel Falcone da Silva | **Matrícula:** 2025130748 | **Entrega:** até 08:00 de 10/11/2026

Este documento reúne o que é preciso saber para entender, explicar e entregar o trabalho.

## 1. Visão geral

O programa implementa uma árvore B em Python com os nós guardados em um arquivo binário, que simula um disco.
Ele lê um arquivo com a ordem da árvore e uma lista de operações, executa as operações e grava em outro arquivo o
resultado das buscas e a árvore final.

```bash
python trab1.py entrada.txt saida.txt
```

Nada é impresso na tela. Os nós ficam em `arvoreB.bin`, criado na pasta do `trab1.py`, e esse arquivo permanece
no disco ao final da execução, como pede o enunciado.

Por que usar árvore B? Ler do disco é muito mais lento que ler da RAM. Com várias chaves por nó, a árvore fica baixa e
cada busca precisa de poucas leituras. Com fator de ramificação 1000 e um milhão de registros, bastam cerca de 3 acessos.

## 2. Módulos e TADs

O enunciado exige pelo menos 2 TADs opacos. Este trabalho tem 5, e nenhum módulo acessa os campos privados de outro.

| Arquivo | TAD | Responsabilidade |
|---|---|---|
| `trab1.py` | (cliente) | Lê a entrada, chama as operações e grava a saída |
| `arvoreB.py` | `ArvoreB` | Algoritmos de busca, inserção, remoção e impressão |
| `no.py` | `No` | Conteúdo de um nó e sua conversão de e para bytes |
| `arquivoBinario.py` | `ArquivoBinario` | Todo o acesso ao arquivo: `seek`, `read`, `write` e controle de posições livres |
| `pilhaListaEncadeada.py` | `PilhaListaEncadeada` | Guarda o caminho da descida e as posições livres (vem do lab 03) |
| `filaListaEncadeada.py` | `FilaListaEncadeada` | Faz o percurso em largura da impressão (vem do lab 03) |

As dependências seguem uma direção só:

```
trab1 -> arvoreB -> arquivoBinario -> no
             |              `-> pilha
             |-> no, pilha, fila
```

O `arvoreB.py` não sabe nada sobre bytes e o `arquivoBinario.py` não sabe nada sobre as regras da árvore. Trocar o
disco por memória, por exemplo, mudaria só o `arquivoBinario.py`.

Atributos pedidos no enunciado:

- **Árvore:** ordem (`_ordem`), raiz (`_raiz`), número de nós (`_numNos`).
- **Nó:** número de chaves, flag de folha (`_folha`), chaves (`_chaves`), registros (`_registros`), filhos (`_filhos`).
  Em memória, o número de chaves é o tamanho da lista `_chaves`; no arquivo, ele é gravado como campo próprio.

## 3. Propriedades da árvore B

Com ordem `d` (número máximo de filhos):

| | Mínimo | Máximo |
|---|---|---|
| Chaves em nó comum | `ceil(d/2) - 1` | `d - 1` |
| Chaves na raiz | 1 | `d - 1` |
| Filhos de nó interno | número de chaves + 1 | `d` |

| Ordem | Mín. de chaves | Máx. de chaves |
|---:|---:|---:|
| 3 | 1 | 2 |
| 4 | 1 | 3 |
| 5 | 2 | 4 |
| 6 | 2 | 5 |

Outras regras: todas as folhas ficam no mesmo nível, as chaves de um nó são ordenadas e cada chave separa os intervalos
das subárvores vizinhas. Na árvore B clássica, os registros ficam junto das chaves em todos os nós. Na árvore B+,
ficariam só nas folhas.

No código, o mínimo é calculado como `(ordem + 1) // 2 - 1`, que dá o mesmo valor que `ceil(d/2) - 1` usando só inteiros.

## 4. Como um nó é gravado em bytes

Objetos Python não têm tamanho fixo. Por isso, o nó é convertido com `struct.pack` para uma sequência de tamanho fixo,
que faz o papel de uma `struct` de C. `struct.calcsize` faz o papel do `sizeof`.

O formato é `"<i?{d-1}q{d-1}q{d}i"`:

| Campo | Tipo | Bytes |
|---|---|---:|
| Número de chaves | `i` | 4 |
| Flag de folha | `?` | 1 |
| Chaves | `(d-1)` × `q` | 8(d-1) |
| Registros | `(d-1)` × `q` | 8(d-1) |
| Filhos | `d` × `i` | 4d |

- O `<` desativa o alinhamento automático, então o tamanho é exatamente a soma dos campos.
- Espaços sem uso são preenchidos (0 nas chaves e registros, -1 nos filhos), para que todo nó tenha o mesmo tamanho.
- `-1` representa "sem nó", como o `NULL` em C. Os filhos são **índices no arquivo**, não ponteiros.
- Chaves e registros usam 8 bytes (`q`) para aceitar valores grandes.

**Exemplo com d = 4:** 4 + 1 + 24 + 24 + 16 = **69 bytes** por nó. O acesso a um nó é:

```python
arquivo.seek(indice * 69)   # offset = indice * tamanho do nó
arquivo.read(69)
```

Conteúdo real do arquivo ao final do caso de teste 1:

| Índice | Offset | Conteúdo | Filhos |
|---:|---:|---|---|
| 0 | 0 | `20, 40, 45` | folha |
| 1 | 69 | `77` | folha |
| 2 | 138 | `51, 75` (**raiz**) | 0, 3, 1 |
| 3 | 207 | `55, 60, 62` | folha |

A raiz está no índice 2, e não no 0. O exemplo do enunciado mostra a raiz na posição 0, mas ele descreve uma árvore em
crescimento e também define um "ponteiro para a raiz". Aqui esse ponteiro é o campo `_raiz`: quando a raiz antiga se
divide, a nova raiz vai para uma posição nova e `_raiz` é atualizado. Esse índice fica só em memória, porque o arquivo
não tem cabeçalho. O programa nunca reabre um arquivo antigo, então isso não afeta o funcionamento.

### Regras de acesso ao arquivo

- Não há cache: cada visita a um nó é uma leitura, e cada alteração é uma escrita, como pede a seção 5 do enunciado.
- O arquivo é criado na alocação do primeiro nó, com o modo `w+b`. Esse modo apaga o conteúdo de execuções anteriores.
- Uma fusão libera a posição de um nó. Essa posição vai para uma pilha de posições livres e é reaproveitada.
- Durante uma operação, o caminho da descida mantém em memória os nós já lidos. Isso evita reler o pai na volta.

## 5. As operações

### Busca (`buscaArvoreB`)

Começa na raiz. Em cada nó, `localiza(k)` faz uma busca binária e devolve a posição da primeira chave `>= k`. Se ela for
igual a `k`, a chave foi encontrada. Se o nó for folha, a chave não existe. Caso contrário, a busca desce pelo filho
daquela posição.

### Inserção (`insereArvoreB`)

1. Desce até a folha, empilhando o caminho. Os nós não guardam referência para o pai, e a pilha resolve isso.
2. Se encontrar a chave no caminho, atualiza o registro e termina, sem mudar a estrutura.
3. Insere a chave na folha. O nó pode ficar com `d` chaves, mas só em memória.
4. Enquanto houver estouro, `_corrigeEstouro` divide o nó na posição `(d-1)//2`. O mediano sobe para o pai, e o novo nó
   fica à direita do nó dividido. O pai pode estourar também.
5. Se a raiz for dividida, é criada uma nova raiz. Essa é a única forma de a árvore aumentar de altura.

### Remoção (`removeArvoreB`)

1. Desce até a chave, empilhando o caminho. Se ela não existir, nada acontece.
2. Se a chave estiver em uma folha, remove direto.
3. Se estiver em nó interno, troca pelo **predecessor**: a maior chave da subárvore esquerda, que sempre está em uma
   folha. Assim, a chave que sai fisicamente sai sempre de uma folha.
4. Se a folha ficou abaixo do mínimo, `_corrigeFaltaDeChaves` tenta, nesta ordem:
   - **Pegar emprestado do irmão esquerdo**, se ele tiver mais que o mínimo. O separador desce do pai para o nó e a
     maior chave do irmão sobe para o pai. Em nó interno, o filho mais à direita do irmão passa para o nó.
   - **Pegar emprestado do irmão direito**, de forma simétrica.
   - **Fundir**, com o irmão direito se o nó for o primeiro filho, senão com o esquerdo. O separador desce do pai, os
     dois nós viram um só e a posição do nó da direita é liberada.
5. A fusão tira uma chave do pai, que pode ficar abaixo do mínimo. Por isso, a correção repete no nível de cima.
6. Se a raiz ficar sem chaves, `_reduzRaiz` entra em ação. Se tiver um filho, ele vira a raiz e a altura diminui. Se for
   folha, a árvore fica vazia.

### Impressão (`imprimeArvoreB`)

Percurso em largura com a fila. No início de cada volta do laço, o tamanho da fila é exatamente o número de nós daquele
nível, e isso permite imprimir um nível por linha.

### Exemplo completo: caso de teste 1 (d = 4, máximo de 3 chaves)

| Operação | O que acontece | Árvore |
|---|---|---|
| I 20, 75, 77 | Inserção direta na raiz | `[20 75 77]` |
| I 78 | Estouro em `[20 75 77 78]`; posição 1 (75) sobe | `[75]` / `[20] [77 78]` |
| I 55, 62 | Inserção direta | `[75]` / `[20 55 62] [77 78]` |
| I 51 | Estouro em `[20 51 55 62]`; posição 1 (51) sobe | `[51 75]` / `[20] [55 62] [77 78]` |
| I 40, 60, 45 | Inserção direta | `[51 75]` / `[20 40 45] [55 60 62] [77 78]` |
| R 78 | Remoção em folha; `[77]` continua no mínimo | `[51 75]` / `[20 40 45] [55 60 62] [77]` |
| B 15, 40, 25, 78 | Não, sim, não, não | Sem alteração |

## 6. Onde a implementação difere dos slides, e por quê

**Este é o ponto mais importante para uma entrevista.** O pseudocódigo dos slides usa a abordagem preventiva: divide
nós cheios durante a descida e, na remoção, reforça nós no mínimo antes de descer. A implementação faz o contrário:
altera primeiro e corrige depois, de baixo para cima, como o simulador da USFCA recomendado pelo enunciado.

Motivos, testados nos casos fornecidos:

1. **A saída do enunciado só é reproduzida assim.** No caso 1, o split preventivo divide `[20 55 62]` antes de inserir 51
   e a raiz final seria `[40 55 75]`. O enunciado mostra `[51 75]`. O texto da seção 3.2 também descreve a divisão
   depois que o nó enche, propagando "de baixo para cima".
2. **O mediano é a posição `(d-1)//2`.** Em ordem par, o nó estourado tem número par de chaves e não há um único meio.
   Usar a posição `d//2` no caso 1 daria a raiz `[51 62]`, também diferente do enunciado.
3. **A abordagem preventiva não funciona diretamente em ordem ímpar.** Na ordem 5, dois nós com 2 chaves mais o separador
   dão 5 chaves, acima do máximo de 4. O mesmo vale para a ordem 3 (1 + 1 + 1 = 3, acima do máximo de 2). A divisão
   preventiva também quebra na ordem 3, porque um nó cheio tem só 2 chaves, e o nó da direita ficaria vazio.

**Esse é o "tratamento especial" da ordem 3 citado no enunciado.** De baixo para cima, ele não precisa de código
separado. O nó que pede fusão já perdeu uma chave, então o resultado tem `(min-1) + min + 1 = 2*min` chaves. Esse valor
nunca passa de `d - 1`. E a raiz sem chaves é tratada por `_reduzRaiz`, o que impede uma raiz vazia com filho.

Os conceitos dos slides continuam valendo: a redistribuição é o caso 3A, a concatenação é o caso 3B, e a troca pelo
predecessor é o caso 2A. A diferença é que os slides escolhem entre predecessor e sucessor (2A, 2B) ou fundem (2C). A
implementação usa sempre o predecessor, como o simulador, e deixa a correção da folha resolver o restante.

## 7. Complexidade

Com `n` chaves e ordem `d`, a altura é `h = O(log_d n)`.

| Operação | Leituras no disco | Custo em memória |
|---|---|---|
| Busca | `O(h)`, uma por nível | `O(log d)` por nó, com busca binária |
| Inserção | `O(h)` | `O(d)` por nível, para deslocar e dividir |
| Remoção | `O(h)`, com até 2 irmãos lidos por nível | `O(d)` por nível, para deslocar e fundir |
| Impressão | `O(número de nós)` | `O(n)` no total |

O custo real é dominado pelos acessos ao disco, e por isso a altura é o que mais importa. Os slides citam `O(m log_m n)`
porque consideram busca linear dentro do nó. A busca binária reduz a parte da busca, mas deslocar chaves segue `O(d)`.

## 8. Entrada e saída

```
4            <- ordem d
15           <- número de operações n
I 20, 20     <- insere chave 20 com registro 20
R 78         <- remove a chave 78
B 15         <- busca a chave 15
```

A leitura ignora linhas em branco e espaços no fim das linhas, pois os casos fornecidos têm esses detalhes.

```
O REGISTRO NAO ESTA NA ARVORE!
O REGISTRO ESTA NA ARVORE!
O REGISTRO NAO ESTA NA ARVORE!
O REGISTRO NAO ESTA NA ARVORE!

-- ARVORE B
[key: 51, key: 75, ]
[key: 20, key: 40, key: 45, ][key: 55, key: 60, key: 62, ][key: 77, ]
```

A linha em branco antes de `-- ARVORE B` não aparece ao copiar o texto do PDF, mas está no layout: o espaçamento naquele
ponto é o dobro das demais linhas.

| Situação | Comportamento |
|---|---|
| Chave repetida | Atualiza o registro; a estrutura não muda |
| Remover chave inexistente | Nada acontece |
| Remover a última chave | Árvore vazia; imprime só `-- ARVORE B` |
| Inserir após esvaziar | A árvore volta a crescer normalmente |
| Entrada sem inserções | O arquivo binário não é criado |

## 9. Testes realizados

| Teste | Resultado |
|---|---|
| Caso 1 contra a saída do enunciado | Idêntico byte a byte |
| Casos 2, 3 e 4 contra um protótipo independente em memória | Iguais |
| 144.000 operações aleatórias, ordens 3 a 10, com invariantes lidas do arquivo após cada operação | Sem falhas |
| Esvaziar a árvore por completo e reinserir | Sem falhas |
| Extrair o `.tar.gz` e executar; repetir sobre um `.bin` antigo; executar de outra pasta | Sem falhas e sem saída na tela |
| Entrada com 200.000 operações (ordem 5) | Cerca de 4,5 s |

Invariantes verificadas: limites de chaves, ordem das chaves, intervalos das subárvores, filhos = chaves + 1, folhas no
mesmo nível, número de nós e conteúdo igual ao de um `dict`.

### Limites destes testes

- **Só o caso 1 tem saída oficial.** Os casos 2 a 4 foram comparados com um protótipo escrito com as mesmas regras, que
  mostra coerência, mas não prova que são as saídas do professor. Vale conferi-los no simulador da USFCA, com o grau
  máximo igual à ordem do caso: <https://www.cs.usfca.edu/~galles/visualization/BTree.html>
- **Sem buscas, a saída começa com uma linha em branco** (casos 2 e 4). O enunciado só mostra um exemplo com buscas, então
  isso é uma suposição. Vale confirmar com o professor.
- **A política de remoção segue o simulador.** Variantes testadas deram o mesmo resultado nos 4 casos fornecidos, mas
  casos ocultos podem diferenciar uma política da outra.
- **Foi testado com Python 3.12.** A versão do LabGrad é desconhecida, e o código evita recursos recentes. Vale rodar
  uma vez lá, se possível.

## 10. Como entregar

Dentro da pasta `trabalho-t1`:

```bash
COPYFILE_DISABLE=1 tar -czf T1-2025130748-EDPAA-2026-2.tar.gz \
  trab1.py arvoreB.py no.py arquivoBinario.py filaListaEncadeada.py pilhaListaEncadeada.py
```

Os arquivos ficam na raiz do pacote, porque o professor roda `python trab1.py` logo depois de extrair. O
`COPYFILE_DISABLE=1` impede que o macOS inclua arquivos ocultos. Conferência do conteúdo: `tar -tzf <arquivo>`.

## 11. Perguntas prováveis em uma entrevista

**Por que a raiz pode ter só 1 chave?** Quando a raiz se divide, a nova raiz nasce com apenas o mediano. Exigir o mínimo
ali impediria a árvore de crescer.

**Por que todas as folhas ficam no mesmo nível?** A altura só muda na raiz: ela sobe com uma nova raiz e desce quando a
raiz some. Essas mudanças afetam todos os caminhos igualmente.

**Por que usar pilha na inserção e na remoção?** A correção sobe pela árvore, mas o nó não tem referência para o pai.
Guardar o pai em cada nó exigiria atualizar vários nós no disco a cada divisão ou fusão.

**O que `w+b` faz?** Cria o arquivo ou apaga o conteúdo existente, e permite leitura e escrita binárias.

**Por que todos os nós têm o mesmo tamanho?** Para que `indice * tamanho` leve direto ao nó. Com tamanhos variáveis, seria
preciso percorrer o arquivo ou manter um índice à parte.

**Como o nó fica com `d` chaves se o layout só guarda `d-1`?** Ele nunca é gravado assim. O estouro existe só em memória,
porque a divisão acontece antes da escrita.

**O que acontece com a posição de um nó fundido?** O conteúdo antigo continua no arquivo, mas nada aponta para ele. A
posição entra na pilha de livres e é sobrescrita na próxima alocação.

**Por que `localiza` usa busca binária?** As chaves do nó estão ordenadas, então o custo por nó cai de `O(d)` para
`O(log d)`. Os slides citam a busca linear e comentam que ela pode ser melhorada.

**Por que trocar pelo predecessor na remoção em nó interno?** Tirar a chave direto deixaria dois filhos sem separador. O
predecessor mantém a ordem, porque é maior que tudo na subárvore esquerda e menor que tudo na direita.

**Por que tentar o empréstimo antes da fusão?** O empréstimo resolve o problema sem tirar chaves do pai, então não se
propaga. A fusão pode continuar subindo até a raiz.

**Como a ordem 3 é tratada?** Veja a seção 6: a abordagem de baixo para cima mantém a fusão dentro do limite, e
`_reduzRaiz` trata a raiz vazia.
