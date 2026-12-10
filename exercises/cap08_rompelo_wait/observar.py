# Ejecuta las diez órdenes con tu shell rota.
#   python -m exercises.cap08_rompelo_wait.observar

from .escenario import run_scenario
from .roto import RUN_COMMAND


def main():
    output, echoes = run_scenario(RUN_COMMAND)
    print(output)
    print(f"\nEcos que han salido: {echoes} de 10")


if __name__ == "__main__":
    main()
