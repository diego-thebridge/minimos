# Capítulo 3 · Ejercicio "rómpelo": un fork que no distingue.
# Enunciado en enunciado.md, en esta misma carpeta.
#
# Esta es una copia exacta de sys_fork (minimos/kernel/syscalls_process.py).
# Borra la línea que pone a 0 el r0 del hijo.

from minimos.kernel.files import share_all
from minimos.kernel.process import ProcessState
from minimos.kernel.syscalls_process import copy_memory

ERROR = 0xFFFF


def broken_fork(kernel, process, _unused_1, _unused_2, _unused_3):
    try:
        child = kernel.process_table.allocate(process.name)
    except RuntimeError:
        return ERROR
    try:
        child.page_table, child.frames = copy_memory(kernel, process)
    except MemoryError:
        kernel.process_table.release(child)
        return ERROR
    child.parent_pid = process.pid
    child.priority = process.priority
    child.break_address = process.break_address
    share_all(process, child)
    child.saved_context = process.saved_context.copy()
    child.saved_context.registers[0] = 0
    child.state = ProcessState.RUNNABLE
    kernel.scheduler.add_ready_process(child)
    return child.pid
