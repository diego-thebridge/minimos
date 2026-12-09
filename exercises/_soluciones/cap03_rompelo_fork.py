# Solución del ejercicio cap03_rompelo_fork.
#
# Sin la línea que pone a 0 su r0, el hijo recibe un 3 (el número de la
# llamada fork, que seguía en r0) y va por la rama del padre: hace wait.
# Como él no tiene hijos, wait le devuelve -1 enseguida y deja r1 como
# estaba, a 0, así que imprime 0 y termina con exit(0). El padre, que
# dormía en su wait, se despierta, recoge a ese hijo, que salió con
# código 0, e imprime 0. Nadie hace exec: "saluda" nunca llega a correr.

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
    child.state = ProcessState.RUNNABLE
    kernel.scheduler.add_ready_process(child)
    return child.pid


NUMEROS_IMPRESOS = [0, 0]
