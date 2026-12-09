# Capítulo 3 del libro: book/03-llamadas-al-sistema.md (sección "La tabla de llamadas").
# Cada capítulo siguiente añade sus llamadas a la tabla.
#
# Una llamada al sistema es un programa pidiendo algo al kernel. Convención:
#   - r0 lleva el NÚMERO de la llamada.
#   - r1, r2 y r3 llevan los argumentos.
#   - Al volver, r0 lleva el resultado. 65535 (es decir, -1) significa error.
#
# El kernel no tiene un "if" gigante con todas las llamadas: tiene una tabla
# que asocia cada número con la función que la atiende. Añadir una llamada es
# añadir una fila a la tabla.

from minimos.machine import INSTRUCTION_SIZE

from .syscalls_console import sys_print_number, sys_write
from .syscalls_files import sys_close, sys_mkdir, sys_open, sys_read
from .syscalls_memory import sys_sbrk
from .syscalls_process import sys_exec, sys_exit, sys_fork, sys_getpid, sys_wait
from .syscalls_sync import sys_shared_page, sys_yield

SYSCALL_EXIT = 0
SYSCALL_PRINT_NUMBER = 1
SYSCALL_GETPID = 2
SYSCALL_FORK = 3
SYSCALL_WAIT = 4
SYSCALL_EXEC = 5
SYSCALL_WRITE = 6
SYSCALL_SBRK = 7
SYSCALL_SHARED_PAGE = 8
SYSCALL_YIELD = 9
# Reservadas para el ejercicio "cámbialo" del capítulo 6: los cerrojos que
# duermen. Las añade el propio ejercicio a la tabla.
SYSCALL_LOCK_ACQUIRE = 10
SYSCALL_LOCK_RELEASE = 11
SYSCALL_OPEN = 12
SYSCALL_READ = 13
SYSCALL_CLOSE = 14
SYSCALL_MKDIR = 15
# Reservada para el ejercicio "cámbialo" del capítulo 7: borrar un fichero.
SYSCALL_UNLINK = 16

# número -> (nombre, función que la atiende)
SYSCALL_TABLE = {
    SYSCALL_EXIT: ("exit", sys_exit),
    SYSCALL_PRINT_NUMBER: ("print_number", sys_print_number),
    SYSCALL_GETPID: ("getpid", sys_getpid),
    SYSCALL_FORK: ("fork", sys_fork),
    SYSCALL_WAIT: ("wait", sys_wait),
    SYSCALL_EXEC: ("exec", sys_exec),
    SYSCALL_WRITE: ("write", sys_write),
    SYSCALL_SBRK: ("sbrk", sys_sbrk),
    SYSCALL_SHARED_PAGE: ("shared_page", sys_shared_page),
    SYSCALL_YIELD: ("yield", sys_yield),
    SYSCALL_OPEN: ("open", sys_open),
    SYSCALL_READ: ("read", sys_read),
    SYSCALL_CLOSE: ("close", sys_close),
    SYSCALL_MKDIR: ("mkdir", sys_mkdir),
}

ERROR = 0xFFFF  # -1 en 16 bits


def handle_system_call(kernel, process):
    """Atiende la llamada al sistema que acaba de hacer `process`."""
    context = process.saved_context

    # El pc apunta a la propia instrucción SYSCALL. Al volver, el programa
    # tiene que seguir por la siguiente, no repetir la llamada.
    context.program_counter += INSTRUCTION_SIZE

    number, first, second, third = context.registers
    if number not in kernel.syscall_table:
        kernel.terminate_process(process, exit_status=-1, reason=f"llamada al sistema desconocida: {number}")
        return

    name, handler = kernel.syscall_table[number]
    result = handler(kernel, process, first, second, third)

    # Algunas llamadas no devuelven nada (exit) o ya han preparado los
    # registros ellas mismas (exec, wait cuando tiene que dormir): esas
    # devuelven None y no tocamos r0.
    if result is not None:
        context.registers[0] = result & 0xFFFF
    kernel.record_event("syscall", pid=process.pid, name=name, args=(first, second, third), result=result)
