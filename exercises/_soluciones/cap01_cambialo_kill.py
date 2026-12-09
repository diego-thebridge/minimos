# Solución del ejercicio cap01_cambialo_kill.

from minimos.kernel import ProcessState

KILLED_EXIT_STATUS = -9


def kill_process(kernel, pid):
    process = kernel.process_table.find(pid)
    if process is None or process.state != ProcessState.RUNNABLE:
        return False
    # Primero lo sacamos de la cola: si no, el planificador lo elegiría más
    # tarde y el kernel pondría a ejecutar un proceso que ya no tiene memoria.
    kernel.scheduler.ready_queue.remove(process)
    kernel.terminate_process(process, exit_status=KILLED_EXIT_STATUS, reason="kill")
    return True
