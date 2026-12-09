# Capítulo 6 del libro: book/06-concurrencia.md.
#
# Dos llamadas al sistema para que los procesos puedan colaborar:
#   shared_page()  pone la página compartida en 0xF000 y devuelve esa dirección.
#   yield()        el proceso cede la CPU voluntariamente, sin esperar al reloj.

from .shared_memory import map_shared_page


def sys_shared_page(kernel, process, _unused_1, _unused_2, _unused_3):
    try:
        return map_shared_page(kernel, process)
    except MemoryError:
        return 0xFFFF


def sys_yield(kernel, process, _unused_1, _unused_2, _unused_3):
    kernel.yield_cpu(process)
    return 0
