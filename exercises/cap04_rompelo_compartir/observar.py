# Ejecuta el escenario con tu copy_memory rota.
#   python -m exercises.cap04_rompelo_compartir.observar

from .escenario import run_scenario
from .roto import broken_copy_memory


def main():
    kernel, repeated = run_scenario(broken_copy_memory)
    print(f"print_number imprimió: {[number for _pid, number in kernel.printed_numbers]}")
    print(f"Marcos que están dos veces en la lista de libres: {repeated}")


if __name__ == "__main__":
    main()
