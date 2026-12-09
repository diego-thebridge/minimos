# Capítulo 4 · Ejercicio "rómpelo": un fork que comparte en vez de copiar.
# Enunciado en enunciado.md, en esta misma carpeta.
#
# Esta es una copia exacta de copy_memory (minimos/kernel/syscalls_process.py).
# Cámbiala para que el hijo use LOS MISMOS marcos que el padre.

from minimos.machine import PageTableEntry


def broken_copy_memory(kernel, parent):
    machine = kernel.machine
    page_size = machine.page_size
    page_table = [None] * len(parent.page_table)
    frames = []
    try:
        for virtual_page, parent_entry in enumerate(parent.page_table):
            if parent_entry is None:
                continue
            child_frame = kernel.frame_allocator.allocate_frame()
            frames.append(child_frame)
            content = machine.read_physical(parent_entry.frame * page_size, page_size)
            machine.write_physical(child_frame * page_size, content)
            page_table[virtual_page] = PageTableEntry(child_frame, writable=parent_entry.writable)
    except MemoryError:
        for frame in frames:
            kernel.frame_allocator.free_frame(frame)
        raise
    return page_table, frames
