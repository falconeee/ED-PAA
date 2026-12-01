# Nome: Gabriel Falcone da Silva
# Matrícula: 2025130748
#
# Gera o pacote de entrega do T2: T2-<matricula>-EDPAA-2026-2.tar.gz
#
# Uso: python3 empacota.py
#
# O pacote tem as pastas p1/ e p2/ (com uma subpasta por questão da 2a parte)
# e, como pede o enunciado da 2a parte, só arquivos fonte .py e readme.txt:
# ficam de fora os casos de teste, os PDFs, os .md, o __pycache__ e os casos
# sintéticos. O relatório é entregue à parte.

import os
import sys
import tarfile

DIR = os.path.dirname(os.path.abspath(__file__))
MATRICULA = "2025130748"
PACOTE = "T2-{}-EDPAA-2026-2.tar.gz".format(MATRICULA)
PASTAS = ("p1", "p2")
IGNORADAS = {"__pycache__", "casos_gerados"}


# Retorna True se o arquivo deve ir para o pacote
def entregavel(nome):
    return nome.endswith(".py") or nome == "readme.txt"


def main():
    destino = os.path.join(DIR, PACOTE)
    incluidos = []
    with tarfile.open(destino, "w:gz") as pacote:
        for pasta in PASTAS:
            for raiz, subpastas, arquivos in os.walk(os.path.join(DIR, pasta)):
                subpastas[:] = sorted(p for p in subpastas if p not in IGNORADAS)
                for nome in sorted(arquivos):
                    if entregavel(nome):
                        caminho = os.path.join(raiz, nome)
                        relativo = os.path.relpath(caminho, DIR)
                        pacote.add(caminho, arcname=relativo)
                        incluidos.append(relativo)
    print("{}: {} arquivos".format(PACOTE, len(incluidos)))
    for relativo in incluidos:
        print("  " + relativo)


if __name__ == "__main__":
    sys.exit(main())
