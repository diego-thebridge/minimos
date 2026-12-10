# Capítulo 5 · Ejercicio "rómpelo": olvidarse de la marca "escrita".
# Enunciado en enunciado.md, en esta misma carpeta.
#
# Esta es una copia exacta de evict_page (minimos/kernel/paging.py). Cambia
# la línea `must_write = entry.dirty` por `must_write = False`: así, una
# página que ya tiene copia en el disco nunca se vuelve a escribir.


def broken_evict_page(kernel, process, virtual_page):
    entry = process.page_table[virtual_page]
    slot = process.swap_slots.get(virtual_page)
    if slot is None:
        slot = kernel.swap.allocate_slot()
        process.swap_slots[virtual_page] = slot
        must_write = True
    else:
        must_write = entry.dirty
    if must_write:
        page_size = kernel.machine.page_size
        kernel.swap.write(slot, kernel.machine.read_physical(entry.frame * page_size, page_size))

    frame = entry.frame
    entry.present = False
    entry.frame = None
    process.frames.remove(frame)
    kernel.frame_allocator.free_frame(frame)
    kernel.record_event("swap_out", pid=process.pid, page=virtual_page, frame=frame,
                        slot=slot, written=must_write)
