# Comprobaciones del ejercicio. Reciben el módulo con tu LruPolicy.

import tempfile
from pathlib import Path

from minimos.demos.chapter_05_swapping import build_scenario
from minimos.kernel.replacement import count_faults, simulate
from minimos.programs.swap_demo import BELADY_REFERENCES, OSTEP_REFERENCES


def check_ostep_example(solution):
    steps = simulate(solution.LruPolicy(), OSTEP_REFERENCES, 3)
    victims = [step.victim for step in steps if step.victim is not None]
    assert victims == [2, 0], f"con LRU deberían salir 2 y luego 0, y salen {victims}"
    assert count_faults(steps) == 5


def check_no_belady(solution):
    faults = [count_faults(simulate(solution.LruPolicy(), BELADY_REFERENCES, frames)) for frames in (3, 4)]
    assert faults == [10, 8], f"con 3 y 4 marcos LRU da 10 y 8 fallos; tu política da {faults}"


def check_inside_the_kernel(solution):
    with tempfile.TemporaryDirectory() as folder:
        _machine, kernel, _trace, _first, _second = build_scenario(
            Path(folder) / "disco.img", policy=solution.LruPolicy())
        kernel.run()
    printed = [number for _pid, number in kernel.printed_numbers]
    assert printed == [10, 10], f"con tu LRU dentro del kernel, los procesos imprimen {printed}"
