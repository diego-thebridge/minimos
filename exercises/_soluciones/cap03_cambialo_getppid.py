# Solución del ejercicio cap03_cambialo_getppid.

GETPPID_NUMBER = 20


def sys_getppid(kernel, process, _unused_1, _unused_2, _unused_3):
    if process.parent_pid is None:
        return 0
    return process.parent_pid
