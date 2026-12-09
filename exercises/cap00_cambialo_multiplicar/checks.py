# Comprobaciones del ejercicio. Reciben el módulo con tu solución.

from minimos.machine import TrapKind
from tests.helpers import run_on_bare_machine

CASES = [(3, 4), (7, 1), (1, 9), (5, 0), (0, 5), (12, 12)]


def check_multiplication(solution):
    for a, b in CASES:
        machine, traps = run_on_bare_machine(solution.make_multiply_source(a, b))
        assert traps, f"{a} × {b}: el programa no terminó"
        assert traps[-1].kind == TrapKind.ILLEGAL_INSTRUCTION, f"{a} × {b}: el programa no acabó en HALT"
        high_byte, low_byte = machine.read_physical(solution.RESULT_ADDRESS, 2)
        result = (high_byte << 8) | low_byte
        assert result == a * b, f"{a} × {b} debería dar {a * b} y tu programa guardó {result}"
