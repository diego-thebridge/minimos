# Capítulo 4 del libro: book/04-paginacion.md (sección "Pedir más memoria: sbrk").
#
# sbrk(n) agranda la memoria de datos del proceso en n bytes y devuelve la
# dirección donde empieza el trozo nuevo. El "break" es la frontera: todo lo
# que está por debajo es del proceso; lo de arriba, todavía no.
#
#     0x8100            break                     break + n
#       │  datos ya pedidos │   lo que se pide ahora  │
#
# El kernel solo trabaja con páginas enteras: si el trozo nuevo pisa páginas
# que el proceso todavía no tiene, las reserva y las añade a su tabla.

from minimos.machine import PageTableEntry

from .loader import STACK_LIMIT

ERROR = 0xFFFF
HEAP_LIMIT = STACK_LIMIT  # El break no puede pasar de aquí: empieza la pila.


def sys_sbrk(kernel, process, increment, _unused_1, _unused_2):
    """sbrk(n): crece n bytes. Devuelve el break antiguo, o -1 si no cabe."""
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


def map_pages_up_to(kernel, process, end_address):
    """Se asegura de que todas las páginas por debajo de end_address existan."""
    page_size = kernel.machine.page_size
    first_page = process.break_address // page_size
    last_page = (end_address - 1) // page_size
    new_frames = []
    try:
        for virtual_page in range(first_page, last_page + 1):
            if process.page_table[virtual_page] is not None:
                continue
            frame_number = kernel.frame_allocator.allocate_frame()
            new_frames.append((virtual_page, frame_number))
    except MemoryError:
        for _page, frame_number in new_frames:
            kernel.frame_allocator.free_frame(frame_number)
        raise
    for virtual_page, frame_number in new_frames:
        process.page_table[virtual_page] = PageTableEntry(frame_number, writable=True)
        process.frames.append(frame_number)
