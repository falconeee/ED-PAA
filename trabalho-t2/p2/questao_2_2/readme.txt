Trabalho Prático T2 - Parte 2, Questão 2.2: ordenação por custo e por nome
Aluno: Gabriel Falcone da Silva - Matrícula: 2025130748

EXECUÇÃO
    python trab2.py <arquivo_de_entrada> <arquivo_de_saida>

A pasta é uma cópia da p1 (versão v3: grafo lido sob demanda e Dijkstra
denso) com uma única mudança: a ordem das linhas da saída. Os caminhos são os
mesmos da p1.

REGRA
    A saída é ordenada pelo custo e, dentro do mesmo custo, pelo nome do nó
    destino, na ordem canônica <string>_<número> (node_9 < node_10), que é a
    ordem lexicográfica definida no enunciado. "Mesmo custo" é o mesmo valor
    impresso: a chave usa o custo em centavos inteiros, e não o float (na p1,
    732.8 e 732.8000000000001 eram custos diferentes, mas os dois imprimem
    732.80).

ONDE FOI IMPLEMENTADO
    caminhosMinimos.py
        linha  43  TAD CaminhosMinimos ganha _fechados, a ordem em que o
                   Dijkstra fecha os nós (linha 50: inicialização)
        linha  71  dijkstraHeap (v1) registra cada nó fechado
        linha 104  dijkstraDenso (v2 e v3, usado pelo trab2.py) registra cada
                   nó fechado
        linha 144  centavos(C, v): custo em centavos inteiros
        linha 169  ordemPorCusto: chave (centavos, índice) sobre a ordem de
                   fechamento; Timsort (list.sort, linha 175) ou insertion sort
    ordenacao.py
        linha  31  insertion sort do Laboratório 04, usado na comparação
                   (python executa.py v3 entrada saida --ordenacao insercao)
    O mesmo texto está no cabeçalho do trab2.py.

ANÁLISE DE DESEMPENHO DA NOVA ORDENAÇÃO (V nós, I inversões)
    - A p1 ordenava todos os nós do zero com sorted() por (float, índice):
      O(V log V) comparações de tuplas com float.
    - Aqui, a entrada da ordenação é a ordem de fechamento do Dijkstra, que já
      está em ordem não decrescente de custo. Só os nós de mesmo custo podem
      estar fora de ordem (as I inversões), e as chaves são pares de inteiros.
    - Timsort (list.sort, o padrão): detecta os trechos já ordenados, custa
      O(V + I log V) no pior caso e fica perto de O(V) aqui, executado em C.
    - Insertion sort (Laboratório 04): O(V + I), mas executado em Python. Nos
      casos médios há cerca de 21 mil inversões, porque os custos se
      concentram em poucas centenas de valores distintos.
    - Medido no medio_1: chaves 0.6 ms + Timsort 0.2 ms (fase de ordenação
      inteira 0.9 ms), contra 1.0 ms da p1 e 10 ms com o insertion sort. A
      ordenação é menos de 0.1% do tempo total (2.3 s).

VERIFICAÇÃO
    Em todos os casos fornecidos, a saída está na ordem exata por (custo em
    centavos, nome) e tem as mesmas linhas da p1.
