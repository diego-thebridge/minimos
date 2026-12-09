# Comprobaciones del ejercicio. Reciben el módulo con tu solución.

from tests.helpers import make_kernel, spawn_source

PROGRAM = """
    LOADI r0, 3            ; fork()
    SYSCALL
    JZ r0, hijo
    LOADI r0, 4            ; padre: wait()
    SYSCALL
    LOADI r0, 7            ; getppid(): al padre lo creó el kernel
    SYSCALL
    MOV r1, r0
    LOADI r0, 1            ; print_number
    SYSCALL
    LOADI r0, 0
    LOADI r1, 0
    SYSCALL
hijo:
    LOADI r0, 7            ; getppid()
    SYSCALL
    MOV r1, r0
    LOADI r0, 1            ; print_number
    SYSCALL
    LOADI r0, 0
    LOADI r1, 0
    SYSCALL
"""


def check_getppid(solution):
    _machine, kernel, _trace = make_kernel()
    kernel.syscall_table[solution.GETPPID_NUMBER] = ("getppid", solution.sys_getppid)
    parent = spawn_source(kernel, "padre", PROGRAM)
    kernel.run()
    printed = dict(kernel.printed_numbers)
    assert printed.get(2) == parent.pid, "el hijo debería recibir el pid de su padre"
    assert printed.get(parent.pid) == 0, "un proceso creado por el kernel no tiene padre: 0"
