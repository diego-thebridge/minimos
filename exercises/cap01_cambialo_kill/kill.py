# Capítulo 1 · Ejercicio "cámbialo": matar un proceso.
# Enunciado en enunciado.md, en esta misma carpeta.

from minimos.kernel import ProcessState  # noqa: F401  (te hará falta)

KILLED_EXIT_STATUS = -9


def kill_process(kernel, pid):
    """Termina el proceso `pid` si está listo. Devuelve True si lo ha matado."""
    raise NotImplementedError("escribe aquí tu kill_process")
