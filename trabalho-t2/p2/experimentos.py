# Nome: Gabriel Falcone da Silva
# Matrícula: 2025130748
#
# Experimentos da 2a parte: tempo por fase e memória de cada questão,
# comparados com a p1.
#
# Uso: python3 experimentos.py                  # todas as seções
#      python3 experimentos.py questoes heap    # só algumas (questoes, maxheap, heap)
#
# Cada execução é um processo separado do executa.py da pasta correspondente,
# com limite de 300 s. Seções:
#
#   questoes  casos fornecidos: p1 (v3) e a versão do trab2.py de cada questão
#             (2.1 v3, 2.2 v3 com Timsort e com insertion sort, 2.3 v4)
#   maxheap   questão 2.3: v1 (lista + max-heap), v3 (vetor) e v4 (max-heap),
#             nos casos médios e em casos sintéticos de 10000 e 20000 nós
#   heap      questão 2.3: operações feitas na max-heap pelo Dijkstra (v4)
#
# Os casos sintéticos são gerados com ../p1/geraCaso.py em ../p1/casos_gerados
# (ignorada pelo git) e apagados no fim, porque ocupam cerca de 4 GB.

import os
import re
import subprocess
import sys

DIR = os.path.dirname(os.path.abspath(__file__))
CASOS = os.path.join(DIR, "..", "enunciado", "casos_teste_v3")
P1 = os.path.join(DIR, "..", "p1")
GERA = os.path.join(P1, "geraCaso.py")
GERADOS = os.path.join(P1, "casos_gerados")
LIMITE = 300
TAMANHOS_SINTETICOS = [10000, 20000]
MEDIDA = re.compile(r"leitura ([\d.]+) s \| dijkstra ([\d.]+) s \| ordenacao ([\d.]+) s \| "
                    r"escrita ([\d.]+) s \| total ([\d.]+) s \| memoria ([\d.]+) MB")

# (rótulo, pasta, argumentos do executa.py antes da entrada, depois da saída)
CONFIGURACOES = [
    ("p1 v3", P1, ["v3"], []),
    ("2.1 v3", os.path.join(DIR, "questao_2_1"), ["v3"], []),
    ("2.2 v3 Timsort", os.path.join(DIR, "questao_2_2"), ["v3"], []),
    ("2.2 v3 inserção", os.path.join(DIR, "questao_2_2"), ["v3"], ["--ordenacao", "insercao"]),
    ("2.3 v4", os.path.join(DIR, "questao_2_3"), ["v4"], []),
]
Q23 = os.path.join(DIR, "questao_2_3")


class Estouro(Exception):
    pass


# Executa uma configuração e retorna (leitura, dijkstra, ordenação, escrita, total, memória)
def medir(pasta, antes, entrada, depois):
    cmd = [sys.executable, os.path.join(pasta, "executa.py")] + antes + [entrada, os.devnull] + depois
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=LIMITE, check=True)
    except subprocess.TimeoutExpired:
        raise Estouro
    return tuple(float(x) for x in MEDIDA.search(r.stderr).groups())


def fmtTempo(t):
    return "{:.2f} ms".format(t * 1000) if t < 1 else "{:.2f} s".format(t)

def fmtMemoria(mb):
    return "{:.0f} MB".format(mb) if mb < 1024 else "{:.2f} GB".format(mb / 1024)

def titulo(texto):
    print("\n### {}\n".format(texto), flush=True)

def casosFornecidos(prefixos):
    return [os.path.join(CASOS, c) for c in sorted(os.listdir(CASOS))
            if c.endswith(".txt") and any(c.startswith("caso_teste_" + p) for p in prefixos)]

def nomeCaso(entrada):
    return os.path.basename(entrada).replace("caso_teste_", "").replace(".txt", "")


# Imprime uma tabela com as fases de cada configuração em cada caso
def tabelaFases(entradas, configuracoes):
    print("| Caso | Configuração | Leitura | Dijkstra | Ordenação | Escrita | Total | Memória |")
    print("|---|---|---:|---:|---:|---:|---:|---:|")
    for entrada in entradas:
        for rotulo, pasta, antes, depois in configuracoes:
            try:
                leitura, dijkstra, ordenacao, escrita, total, mem = medir(pasta, antes, entrada, depois)
            except Estouro:
                print("| {} | {} | > {} s | | | | | |".format(nomeCaso(entrada), rotulo, LIMITE))
                continue
            print("| {} | {} | {} | {} | {} | {} | {} | {} |".format(
                nomeCaso(entrada), rotulo, fmtTempo(leitura), fmtTempo(dijkstra),
                fmtTempo(ordenacao), fmtTempo(escrita), fmtTempo(total), fmtMemoria(mem)),
                flush=True)


def expQuestoes():
    titulo("Casos fornecidos: p1 e a versão de cada questão")
    tabelaFases(casosFornecidos(["pequeno_3", "pequeno_4", "medio"]), CONFIGURACOES)


def expMaxHeap():
    titulo("Questão 2.3: lista + max-heap (v1), vetor (v3) e max-heap (v4)")
    v1 = [("2.3 v1", Q23, ["v1"], [])]
    v3v4 = [("2.3 v3", Q23, ["v3"], []), ("2.3 v4", Q23, ["v4"], [])]
    medios = casosFornecidos(["medio"])
    tabelaFases(medios, v1 + v3v4)
    os.makedirs(GERADOS, exist_ok=True)
    gerados = []
    try:
        for n in TAMANHOS_SINTETICOS:
            entrada = os.path.join(GERADOS, "sintetico_{}.txt".format(n))
            if not os.path.exists(entrada):
                subprocess.run([sys.executable, GERA, str(n), entrada], check=True)
                gerados.append(entrada)
            print()
            tabelaFases([entrada], v3v4)
    finally:
        for entrada in gerados:
            os.remove(entrada)


# Conta as operações da max-heap no Dijkstra v4, trocando a classe usada pelo
# módulo caminhosMinimos da questão 2.3 por uma subclasse que conta as chamadas
def expHeap():
    titulo("Questão 2.3: operações na max-heap (v4)")
    sys.path.insert(0, Q23)
    import caminhosMinimos
    from filaPrioridadeMax import FilaPrioridadeMax
    from grafo import criaGrafo, liberaGrafo, SOB_DEMANDA

    class Contadora(FilaPrioridadeMax):
        __slots__ = 'contagem'

        def __init__(self, capacidade):
            super().__init__(capacidade)
            self.contagem = {"insere": 0, "aumentaPrioridade": 0, "removeMax": 0}

        def insere(self, i, prioridade):
            self.contagem["insere"] += 1
            super().insere(i, prioridade)

        def aumentaPrioridade(self, i, prioridade):
            self.contagem["aumentaPrioridade"] += 1
            super().aumentaPrioridade(i, prioridade)

        def removeMax(self):
            self.contagem["removeMax"] += 1
            return super().removeMax()

    filas = []

    def criaContadora(capacidade):
        fila = Contadora(capacidade)
        filas.append(fila)
        return fila

    caminhosMinimos.FilaPrioridadeMax = criaContadora
    print("| Caso | V | E (arestas) | insere | aumentaPrioridade | removeMax | K / E |")
    print("|---|---:|---:|---:|---:|---:|---:|")
    for entrada in casosFornecidos(["pequeno", "medio"]):
        G = criaGrafo(entrada, SOB_DEMANDA)
        arestas = 0
        filas.clear()

        # conta as arestas existentes enquanto o Dijkstra lê as linhas
        pesosOriginal = caminhosMinimos.pesosGrafo

        def pesosContando(G, u):
            nonlocal arestas
            pesos = pesosOriginal(G, u)
            arestas += sum(1 for w in pesos if 0 < w < float("inf"))
            return pesos

        caminhosMinimos.pesosGrafo = pesosContando
        caminhosMinimos.dijkstraHeapDenso(G)
        caminhosMinimos.pesosGrafo = pesosOriginal
        n = caminhosMinimos.numVerticesGrafo(G)
        liberaGrafo(G)
        c = filas[0].contagem
        k = c["insere"] + c["aumentaPrioridade"]
        print("| {} | {} | {} | {} | {} | {} | {:.4f} |".format(
            nomeCaso(entrada), n, arestas, c["insere"], c["aumentaPrioridade"],
            c["removeMax"], k / arestas), flush=True)
    print("\nK = insere + aumentaPrioridade = relaxações que melhoram uma distância.")


EXPERIMENTOS = {
    "questoes": expQuestoes,
    "maxheap": expMaxHeap,
    "heap": expHeap,
}

nomes = sys.argv[1:] or list(EXPERIMENTOS)
for nome in nomes:
    if nome not in EXPERIMENTOS:
        sys.exit("experimento desconhecido: {} (opções: {})".format(nome, ", ".join(EXPERIMENTOS)))
for nome in nomes:
    EXPERIMENTOS[nome]()
