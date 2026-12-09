# Solución del ejercicio cap04_cambialo_encoger.

from minimos.kernel.loader import HEAP_START
from minimos.kernel.syscalls_memory import HEAP_LIMIT, map_pages_up_to

ERROR = 0xFFFF


def sys_sbrk(kernel, process, increment, _unused_1, _unused_2):
    if increment >= 0x8000:
        increment -= 0x10000  # De 16 bits sin signo a negativo.
    old_break = process.break_address
    new_break = old_break + increment
    if new_break > HEAP_LIMIT or new_break < HEAP_START:
        return ERROR
    if increment >= 0:
        try:
            map_pages_up_to(kernel, process, new_break)
        except MemoryError:
            return ERROR
    else:
        unmap_pages_from(kernel, process, new_break)
    process.break_address = new_break
    return old_break


def unmap_pages_from(kernel, process, new_break):
    page_size = kernel.machine.page_size
    first_unused_page = (new_break + page_size - 1) // page_size
    last_page = (process.break_address - 1) // page_size
    for virtual_page in range(first_unused_page, last_page + 1):
        entry = process.page_table[virtual_page]
        if entry is None:
            continue
        process.page_table[virtual_page] = None
        process.frames.remove(entry.frame)
        kernel.frame_allocator.free_frame(entry.frame)
