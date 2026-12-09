# Capítulo 3 del libro: book/03-llamadas-al-sistema.md (sección "La consola").
#
# Llamadas al sistema para enseñar cosas en la pantalla.

from .paging import make_resident
from .user_memory import BadUserAddress, copy_from_user

ERROR = 0xFFFF
CONSOLE_FILE_DESCRIPTOR = 1  # El capítulo 7 explica qué es un descriptor.


def sys_print_number(kernel, process, number, _unused_1, _unused_2):
    """print_number(n): imprime un número. Útil para depurar programas."""
    kernel.print_number(process, number)
    return 0


def sys_write(kernel, process, file_descriptor, address, length):
    """write(fd, dirección, longitud): escribe bytes de la memoria del proceso.

    De momento solo existe el descriptor 1, la consola. Devuelve cuántos bytes
    ha escrito, o -1 si algo falla.
    """
    if file_descriptor != CONSOLE_FILE_DESCRIPTOR:
        return kernel.write_to_file(process, file_descriptor, address, length)
    make_resident(kernel, process, address, length)  # Capítulo 5.
    try:
        data = copy_from_user(kernel.machine, process, address, length)
    except BadUserAddress:
        return ERROR
    kernel.console.write(data)
    return length
