# Nome: Gabriel Falcone da Silva
# Matrícula: 2025130748
#
# Experimentos do relatório: tempo e memória das versões v1, v2 e v3.
#
# Uso: python3 experimentos.py                 # todas as seções
#      python3 experimentos.py fornecidos      # só algumas (fornecidos, grandes, memoria)
#
# Cada execução é um processo separado de executa.py, com limite de 300 s
# (o limite do enunciado é de 5 min por caso). O pico de memória é medido pelo
# próprio processo (ru_maxrss). Em cada caso, as saídas das versões que
# terminaram são comparadas byte a byte.
#
# Os casos sintéticos são gerados com geraCaso.py em casos_gerados/ (ignorada
# pelo git, como todos os .txt), se ainda não existirem.

import hashlib
import os
import re
import subprocess
import sys
import tempfile
import tracemalloc

DIR = os.path.dirname(os.path.abspath(__file__))
CASOS = os.path.join(DIR, "..", "enunciado", "casos_teste_v3")
GERADOS = os.path.join(DIR, "casos_gerados")
EXECUTA = os.path.join(DIR, "executa.py")
GERA = os.path.join(DIR, "geraCaso.py")
VERSOES = ["v1", "v2", "v3"]
LIMITE = 300                            # segundos por execução
TAMANHOS_GRANDES = [8000, 10000, 15000, 20000]
# a v1 aloca cerca de 110 bytes por aresta (seção "memoria"): com V = 8000 são
# cerca de 6,6 GB, e com V = 10000 seriam cerca de 10 GB, o que já leva a
# máquina de 16 GB a comprimir memória e usar swap.
# Por isso a v1 só roda nos casos sintéticos até este tamanho.
MAX_V_V1 = 8000
MEDIDA = re.compile(r"leitura ([\d.]+) s \| dijkstra ([\d.]+) s \| ordenacao ([\d.]+) s \| "
                    r"escrita ([\d.]+) s \| total ([\d.]+) s \| memoria ([\d.]+) MB")


class Estouro(Exception):
    pass

class Erro(Exception):
    pass


# Executa uma versão e retorna (leitura, dijkstra, ordenação, escrita, total, memória, hash da saída)
def medir(versao, entrada, pasta):
    saida = os.path.join(pasta, "saida_{}.txt".format(versao))
    try:
        r = subprocess.run([sys.executable, EXECUTA, versao, entrada, saida],
                           capture_output=True, text=True, timeout=LIMITE, check=True)
    except subprocess.TimeoutExpired:
        raise Estouro
    except subprocess.CalledProcessError as e:
        raise Erro(e.stderr.strip().splitlines()[-1] if e.stderr.strip() else "erro")
    m = MEDIDA.search(r.stderr)
    with open(saida, "rb") as f:
        resumo = hashlib.sha256(f.read()).hexdigest()
    os.remove(saida)
    return tuple(float(x) for x in m.groups()) + (resumo,)


def fmtTempo(t):
    return "{:.2f} ms".format(t * 1000) if t < 1 else "{:.2f} s".format(t)

def fmtMemoria(mb):
    return "{:.0f} MB".format(mb) if mb < 1024 else "{:.2f} GB".format(mb / 1024)

def fmtTamanho(bytes_):
    return "{} B".format(bytes_) if bytes_ < 1024 \
        else "{:.0f} KB".format(bytes_ / 1024) if bytes_ < 1024 ** 2 \
        else "{:.0f} MB".format(bytes_ / 1024 ** 2) if bytes_ < 1024 ** 3 \
        else "{:.2f} GB".format(bytes_ / 1024 ** 3)

# Número de nós de um caso: linhas não vazias menos a da origem
def numNos(entrada):
    with open(entrada, "rb") as f:
        return sum(1 for linha in f if linha.strip()) - 1

def titulo(texto):
    print("\n### {}\n".format(texto), flush=True)


# Mede as versões em uma lista de casos e imprime duas tabelas em markdown:
# tempo total e memória por versão, e o tempo por fase de cada versão
def tabela(entradas, versoesPorCaso):
    print("| Caso | V | Arquivo | " + " | ".join(
        "{0} tempo | {0} memória".format(v) for v in VERSOES) + " | Saídas |")
    print("|---|---:|---:|" + "---:|---:|" * len(VERSOES) + "---|", flush=True)
    fases = []
    with tempfile.TemporaryDirectory() as pasta:
        for entrada in entradas:
            nome = os.path.basename(entrada).replace("caso_teste_", "").replace(".txt", "")
            n = numNos(entrada)
            colunas = []
            resumos = set()
            for v in VERSOES:
                if v not in versoesPorCaso(n):
                    colunas.append("— | —")
                    continue
                try:
                    leitura, dijkstra, ordenacao, escrita, total, mem, resumo = medir(v, entrada, pasta)
                except Estouro:
                    colunas.append("> {} s | —".format(LIMITE))
                    continue
                except Erro as e:
                    colunas.append("erro ({}) | —".format(e))
                    continue
                resumos.add(resumo)
                colunas.append("{} | {}".format(fmtTempo(total), fmtMemoria(mem)))
                fases.append((nome, v, leitura, dijkstra, ordenacao, escrita))
            iguais = "iguais" if len(resumos) == 1 else "DIFERENTES"
            print("| {} | {} | {} | {} | {} |".format(
                nome, n, fmtTamanho(os.path.getsize(entrada)), " | ".join(colunas), iguais),
                flush=True)

    print("\nTempo por fase (na v3, a conversão dos pesos acontece dentro do Dijkstra):\n")
    print("| Caso | Versão | Leitura | Dijkstra | Ordenação | Escrita |")
    print("|---|---|---:|---:|---:|---:|")
    for nome, v, leitura, dijkstra, ordenacao, escrita in fases:
        print("| {} | {} | {} | {} | {} | {} |".format(
            nome, v, fmtTempo(leitura), fmtTempo(dijkstra), fmtTempo(ordenacao),
            fmtTempo(escrita)))


def expFornecidos():
    titulo("Casos fornecidos (casos_teste_v3)")
    ordem = ["muito_pequeno", "pequeno", "medio"]
    entradas = sorted((os.path.join(CASOS, c) for c in os.listdir(CASOS) if c.endswith(".txt")),
                      key=lambda c: (next(i for i, t in enumerate(ordem)
                                          if os.path.basename(c).startswith("caso_teste_" + t + "_")), c))
    tabela(entradas, lambda n: VERSOES)


def expGrandes():
    titulo("Casos sintéticos grandes (geraCaso.py, semente 2026)")
    os.makedirs(GERADOS, exist_ok=True)
    entradas = []
    for n in TAMANHOS_GRANDES:
        entrada = os.path.join(GERADOS, "sintetico_{}.txt".format(n))
        if not os.path.exists(entrada):
            subprocess.run([sys.executable, GERA, str(n), entrada], check=True)
        entradas.append(entrada)
    tabela(entradas, lambda n: VERSOES if n <= MAX_V_V1 else VERSOES[1:])


# Mede com tracemalloc os bytes alocados por entrada do grafo em cada
# representação. Ao contrário do ru_maxrss, a medida não é afetada pela
# compressão de memória do macOS nem pelo swap.
def expMemoria():
    titulo("Memória alocada por representação (tracemalloc, pequeno_3)")
    sys.path.insert(0, DIR)
    from grafo import criaGrafo, liberaGrafo, arestasGrafo, LISTA_ADJ, MATRIZ, SOB_DEMANDA
    entrada = os.path.join(CASOS, "caso_teste_pequeno_3.txt")
    print("| Representação | Memória do grafo | Bytes por entrada |")
    print("|---|---:|---:|")
    for rep, versao in ((LISTA_ADJ, "v1"), (MATRIZ, "v2"), (SOB_DEMANDA, "v3")):
        tracemalloc.start()
        G = criaGrafo(entrada, rep)
        memoria = tracemalloc.get_traced_memory()[0]
        tracemalloc.stop()
        n = 1000
        entradas = sum(len(arestasGrafo(G, u)) for u in range(n)) if rep == LISTA_ADJ else n * n
        porEntrada = "{:.1f}".format(memoria / entradas) if rep != SOB_DEMANDA else "—"
        print("| {} ({}) | {:.2f} MB | {} |".format(rep, versao, memoria / 2 ** 20, porEntrada))
        liberaGrafo(G)
    print("\nNa v1, a entrada é uma aresta existente; na v2, uma posição da matriz (V^2).")


EXPERIMENTOS = {
    "fornecidos": expFornecidos,
    "grandes": expGrandes,
    "memoria": expMemoria,
}

nomes = sys.argv[1:] or list(EXPERIMENTOS)
for nome in nomes:
    if nome not in EXPERIMENTOS:
        sys.exit("experimento desconhecido: {} (opções: {})".format(nome, ", ".join(EXPERIMENTOS)))
for nome in nomes:
    EXPERIMENTOS[nome]()
