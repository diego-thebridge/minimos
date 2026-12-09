# Solución del ejercicio cap04_rompelo_compartir.
#
# El hijo escribe 99 en el mismo marco que usa el padre, así que el padre lee
# 99 aunque nunca lo escribió. Al terminar, el hijo devuelve los 2 marcos
# (código y datos) y el padre vuelve a devolver los mismos 2: quedan
# repetidos en la lista de libres.

from minimos.machine import PageTableEntry


def broken_copy_memory(kernel, parent):
    page_table = [None] * len(parent.page_table)
    frames = []
    for virtual_page, parent_entry in enumerate(parent.page_table):
        if parent_entry is None:
            continue
        frames.append(parent_entry.frame)
        page_table[virtual_page] = PageTableEntry(parent_entry.frame, writable=parent_entry.writable)
    return page_table, frames


NUMERO_IMPRESO = 99
MARCOS_LIBERADOS_DOS_VECES = 2
