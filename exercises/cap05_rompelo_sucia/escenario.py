# El escenario del ejercicio: un contador que entra y sale de la RAM.
#
# "contador" pide tres páginas con sbrk: A (0x8100), B (0x8200) y C (0x8300).
# Cinco veces seguidas suma 1 al número que guarda en A y escribe algo en B
# y en C. Al final imprime lo que hay en A. Con solo 3 marcos de RAM para
# sus 5 páginas, A sale al disco y vuelve varias veces por el camino.

import tempfile
from pathlib import Path
from unittest import mock

from minimos.kernel import Kernel
from minimos.kernel.swap import SwapArea
from minimos.machine import Machine
from minimos.programs.assembler import assemble
from minimos.trace import Trace

PROGRAM = """
        LOADI r0, 7            ; sbrk(768): páginas A, B y C
        LOADI r1, 768
        SYSCALL
        LOADI r1, 5            ; r1 = vueltas que quedan
vuelta:
        LOADI r3, 0x8100
        LOAD r2, [r3]
        ADDI r2, 1
        STORE r2, [r3]         ; A = A + 1
        LOADI r3, 0x8200
        STORE r1, [r3]         ; escribe en B
        LOADI r3, 0x8300
        STORE r1, [r3]         ; escribe en C
        ADDI r1, -1
        JNZ r1, vuelta
        LOADI r3, 0x8100
        LOAD r1, [r3]
        LOADI r0, 1            ; print_number(A)
        SYSCALL
        LOADI r0, 0
        LOADI r1, 0
        SYSCALL
"""

FRAME_COUNT = 3


def run_scenario(evict_function):
    """Ejecuta el contador usando evict_function para sacar páginas.

    Devuelve (kernel, traza).
    """
    with tempfile.TemporaryDirectory() as folder:
        trace = Trace()
        machine = Machine(ram_size=FRAME_COUNT * Machine.page_size,
                          disk_path=Path(folder) / "disco.img", trace=trace)
        kernel = Kernel(machine, quantum=10, swap=SwapArea(machine.disk))
        with mock.patch("minimos.kernel.paging.evict_page", evict_function):
            kernel.spawn("contador", assemble(PROGRAM))
            kernel.run(max_instructions=5000)
    return kernel, trace
