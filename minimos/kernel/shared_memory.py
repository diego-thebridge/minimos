# Capítulo 6 del libro: book/06-concurrencia.md (sección "Memoria compartida").
#
# Hasta ahora cada proceso tenía su memoria y nadie más podía tocarla. Para
# que dos procesos colaboren necesitan algo en común: una página compartida.
#
# Hay una sola página compartida en todo el sistema. Un proceso la pide con
# la llamada shared_page() y el kernel la pone en su tabla de páginas en la
# dirección 0xF000. Todos los que la piden ven el MISMO marco: lo que uno
# escribe, el otro lo lee. Un fork también la comparte con el hijo en vez de
# copiarla (ver copy_memory en syscalls_process.py).
#
# El marco compartido no está en la lista `frames` de ningún proceso: no es
# de nadie en concreto. Se libera cuando ya no lo usa ningún proceso. Y no
# sale nunca al disco (capítulo 5): resident_pages() se lo salta.

from minimos.machine import PageTableEntry

SHARED_ADDRESS = 0xF000


def shared_page_number(kernel):
    return SHARED_ADDRESS // kernel.machine.page_size


def map_shared_page(kernel, process):
    """Pone la página compartida en la tabla del proceso. Devuelve su dirección."""
    page = shared_page_number(kernel)
    if process.page_table[page] is not None:
        return SHARED_ADDRESS  # Ya la tenía.
    if kernel.shared_frame is None:
        kernel.shared_frame = kernel.frame_allocator.allocate_frame()  # Empieza a ceros.
    process.page_table[page] = PageTableEntry(kernel.shared_frame, writable=True)
    return SHARED_ADDRESS


def release_shared_page_if_unused(kernel):
    """Libera el marco compartido si ya no lo tiene ningún proceso vivo."""
    if kernel.shared_frame is None:
        return
    page = shared_page_number(kernel)
    for process in kernel.process_table.live_processes():
        table = process.page_table
        if page < len(table) and table[page] is not None and table[page].frame == kernel.shared_frame:
            return
    kernel.frame_allocator.free_frame(kernel.shared_frame)
    kernel.shared_frame = None
