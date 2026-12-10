# El escenario del ejercicio: un padre y un hijo, con tu copy_memory.
#
# El padre hace fork. El hijo escribe 99 en su variable y termina. El padre
# espera a que termine, lee SU variable (que nunca ha tocado) y la imprime.

from unittest import mock

from minimos.kernel.loader import VARIABLES_ADDRESS
from tests.helpers import make_kernel, spawn_source

PROGRAM = f"""
        LOADI r0, 3            ; fork()
        SYSCALL
        JZ r0, hijo
        LOADI r0, 4            ; padre: wait()
        SYSCALL
        LOADI r3, {VARIABLES_ADDRESS}
        LOAD r1, [r3]          ; el padre lee su variable
        LOADI r0, 1
        SYSCALL
        LOADI r0, 0
        LOADI r1, 0
        SYSCALL
    hijo:
        LOADI r3, {VARIABLES_ADDRESS}
        LOADI r2, 99
        STORE r2, [r3]         ; el hijo escribe en la suya
        LOADI r0, 0
        LOADI r1, 0
        SYSCALL
"""


def run_scenario(copy_function):
    """Ejecuta el programa usando copy_function dentro de fork.

    Devuelve (kernel, marcos liberados dos veces).
    """
    _machine, kernel, _trace = make_kernel()
    with mock.patch("minimos.kernel.syscalls_process.copy_memory", copy_function):
        spawn_source(kernel, "padre", PROGRAM)
        kernel.run(max_instructions=2000)
    free_list = kernel.frame_allocator.free_frames
    repeated = sorted({frame for frame in free_list if free_list.count(frame) > 1})
    return kernel, repeated
