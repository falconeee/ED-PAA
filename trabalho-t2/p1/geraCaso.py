# Nome: Gabriel Falcone da Silva
# Matrícula: 2025130748
#
# Gera um caso de teste sintético no formato do enunciado, para simular os
# casos grandes e muito grandes (que não foram fornecidos).
#
# Uso: python3 geraCaso.py <V> <arquivo_de_saida> [--semente S]
#
# Imita os casos médios fornecidos: grafo completo em que cerca de 4,8% dos
# pesos são "bomba" (aresta inexistente) e os demais são valores com 2 casas
# decimais entre 0.10 e 10000.00. A origem é sorteada.

import argparse
import random

PROB_BOMBA = 0.048
MIN_CENTAVOS = 10           # 0.10
MAX_CENTAVOS = 1000000      # 10000.00


# Retorna os V - 1 pesos de uma linha, já formatados
def geraPesos(rng, quantidade):
    pesos = []
    for _ in range(quantidade):
        if rng.random() < PROB_BOMBA:
            pesos.append("bomba")
        else:
            centavos = rng.randint(MIN_CENTAVOS, MAX_CENTAVOS)
            pesos.append("%d.%02d" % divmod(centavos, 100))
    return pesos


def main():
    parser = argparse.ArgumentParser(description="Gera um caso de teste sintético.")
    parser.add_argument("V", type=int, help="número de nós")
    parser.add_argument("saida", help="arquivo a ser gerado")
    parser.add_argument("--semente", type=int, default=2026, help="semente (padrão: 2026)")
    args = parser.parse_args()
    if args.V < 1:
        parser.error("V deve ser >= 1")

    rng = random.Random(args.semente)
    with open(args.saida, "w") as f:
        f.write("node_{}\n".format(rng.randrange(args.V)))
        for i in range(args.V):
            f.write("node_{}, {}\n".format(i, ", ".join(geraPesos(rng, args.V - 1))))


main()
