# Capítulo 4 · Ejercicio "cámbialo": que sbrk también sepa encoger.
# Enunciado en enunciado.md, en esta misma carpeta.
#
# Esta es una copia de sys_sbrk (minimos/kernel/syscalls_memory.py), que
# solo sabe crecer. Cámbiala para que acepte cantidades negativas.

from minimos.kernel.syscalls_memory import HEAP_LIMIT, map_pages_up_to

ERROR = 0xFFFF


def sys_sbrk(kernel, process, increment, _unused_1, _unused_2):
    old_break = process.break_address
    new_break = old_break + increment
    if new_break > HEAP_LIMIT:
        return ERROR
    try:
        map_pages_up_to(kernel, process, new_break)
    except MemoryError:
        return ERROR
    process.break_address = new_break
    return old_break
