# El escenario del ejercicio: la demo del capítulo 3 con tu fork.

from minimos.demos.chapter_03_syscalls import build_scenario
from minimos.kernel.syscalls import SYSCALL_FORK


def run_scenario(fork_function):
    _machine, kernel, trace = build_scenario()
    kernel.syscall_table[SYSCALL_FORK] = ("fork", fork_function)
    kernel.run(max_instructions=2000)
    return kernel, trace
