# Solución del ejercicio cap05_rompelo_sucia.
#
# La primera vez que A sale de la RAM todavía vale 0 (sbrk la entrega a
# ceros), así que en su hueco del disco queda un 0. Desde entonces, cada vez
# que vuelve, el programa le suma 1 en la RAM... pero al salir otra vez el
# kernel no la escribe, porque "ya tiene copia". La siguiente vez que vuelve,
# vuelve con el 0 del disco. Las sumas se pierden y al final imprime 0.


def broken_evict_page(kernel, process, virtual_page):
    entry = process.page_table[virtual_page]
    slot = process.swap_slots.get(virtual_page)
    if slot is None:
        slot = kernel.swap.allocate_slot()
        process.swap_slots[virtual_page] = slot
        must_write = True
    else:
        must_write = False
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


NUMERO_IMPRESO = 0
