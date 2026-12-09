# Ejecuta el contador con tu cerrojo, con diez semillas.
#   python -m exercises.cap06_rompelo_cerrojo.observar

from .escenario import SEEDS, run_scenario
from .roto import ACQUIRE


def main():
    for seed, printed in zip(SEEDS, run_scenario(ACQUIRE)):
        print(f"  semilla {seed}: el contador acaba en {printed}")


if __name__ == "__main__":
    main()
