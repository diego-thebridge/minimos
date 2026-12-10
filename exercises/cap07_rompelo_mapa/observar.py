# Ejecuta el escenario con tu allocate_block roto.
#   python -m exercises.cap07_rompelo_mapa.observar

from .escenario import COMMANDS, TYPED_LINES, run_scenario
from .roto import broken_allocate_block


def main():
    print(f"Órdenes: {COMMANDS}")
    print(f"Líneas tecleadas: {TYPED_LINES}")
    print(f"cat /a.txt enseña: {run_scenario(broken_allocate_block)!r}")


if __name__ == "__main__":
    main()
