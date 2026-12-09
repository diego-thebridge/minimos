# Capítulo 6 · Ejercicio "cámbialo": cerrojos que duermen.
# Enunciado en enunciado.md, en esta misma carpeta.

ERROR = 0xFFFF
LOCK_ACQUIRE_NUMBER = 10
LOCK_RELEASE_NUMBER = 11


def lock_owners(kernel):
    """Quién tiene cada cerrojo: {número de cerrojo: pid}. Úsalo tal cual."""
    if not hasattr(kernel, "lock_owners"):
        kernel.lock_owners = {}
    return kernel.lock_owners


def sys_lock_acquire(kernel, process, lock_number, _unused_1, _unused_2):
    """Coge el cerrojo lock_number. Si lo tiene otro, duerme hasta que se suelte."""
    raise NotImplementedError("escribe aquí tu lock_acquire")


def sys_lock_release(kernel, process, lock_number, _unused_1, _unused_2):
    """Suelta el cerrojo y despierta a quien lo espere. -1 si no era suyo."""
    raise NotImplementedError("escribe aquí tu lock_release")
