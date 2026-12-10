# Capítulo 7 · Ejercicio "cámbialo": borrar ficheros.
# Enunciado en enunciado.md, en esta misma carpeta.

ERROR = 0xFFFF
UNLINK_NUMBER = 16


def sys_unlink(kernel, process, path_address, _unused_1, _unused_2):
    """unlink(ruta): borra el nombre de un fichero. 0 si va bien, -1 si no."""
    raise NotImplementedError("escribe aquí tu unlink")
