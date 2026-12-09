# El escenario del ejercicio: el contador del capítulo con tu cerrojo, con
# diez semillas distintas para el reloj.

from minimos.demos.chapter_06_concurrency import run_counter
from minimos.programs.shared_counter import UNLOCK, make_counter_source

SEEDS = range(10)


def run_scenario(acquire_source):
    """Devuelve lo que imprime el contador con cada semilla."""
    source = make_counter_source(acquire_source, UNLOCK)
    return [run_counter(source, seed=seed)[0] for seed in SEEDS]
