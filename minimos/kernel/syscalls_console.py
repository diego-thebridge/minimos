# Capítulo 3 del libro: book/03-llamadas-al-sistema.md (sección "La consola").
#
# Llamadas al sistema para enseñar cosas en la pantalla.

from .files import get_file
from .filesystem import FileSystemError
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

    El descriptor 1 es la consola. Desde el capítulo 7, cualquier otro
    descriptor puede ser un fichero abierto con open(): write mira en la
    tabla de descriptores del proceso a qué corresponde. Devuelve cuántos
    bytes ha escrito, o -1 si algo falla.
    """
    open_file = get_file(process, file_descriptor)
    if open_file is None or not open_file.writable:
        return ERROR
    make_resident(kernel, process, address, length)  # Capítulo 5.
    try:
        data = copy_from_user(kernel.machine, process, address, length)
    except BadUserAddress:
        return ERROR
    try:
        return open_file.write(kernel, data)
    except FileSystemError:
        return ERROR
