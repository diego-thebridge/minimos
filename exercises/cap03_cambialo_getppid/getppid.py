# Capítulo 3 · Ejercicio "cámbialo": una llamada al sistema nueva.
# Enunciado en enunciado.md, en esta misma carpeta.

GETPPID_NUMBER = 20


def sys_getppid(kernel, process, _unused_1, _unused_2, _unused_3):
    """Devuelve el pid del padre de `process`, o 0 si no tiene."""
    raise NotImplementedError("escribe aquí tu sys_getppid")
