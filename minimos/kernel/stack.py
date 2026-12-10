# Capítulo 4 del libro: book/04-paginacion.md (sección "La pila").
#
# La pila de un proceso vive en lo alto de su espacio de direcciones, justo
# debajo de 0xF000, y crece hacia abajo: cada PUSH o CALL resta 2 al puntero
# de pila (sp) y escribe ahí.
#
#     0xEC00 (STACK_LIMIT)                  0xF000 (STACK_TOP)
#       │  ← todavía libre  │  usado  │ usado │
#                           sp
#
# El kernel no reserva la pila por adelantado. Un proceso nuevo empieza con
# sp = 0xF000 y ninguna página de pila. El primer PUSH escribe en 0xEFFE, la
# MMU no encuentra la página y salta un fallo de página. El kernel mira la
# dirección: si cae dentro de la zona de la pila, reserva un marco a ceros,
# lo pone en la tabla y deja que la CPU repita la instrucción. Así un
# programa que no usa la pila no gasta memoria en ella, y uno con mucha
# recursión la va ganando página a página.
#
# Si la pila intenta pasar de STACK_LIMIT, el fallo es de verdad: es un
# desbordamiento de pila y el kernel mata al proceso.

from minimos.machine import PageTableEntry

from .loader import STACK_LIMIT, STACK_TOP


def grow_stack(kernel, process, fault_address):
    """Atiende un fallo de página dentro de la zona de la pila.

    Devuelve True si ha reservado la página que faltaba. Devuelve False si
    la dirección no es de la pila, si la página ya existía (el fallo era por
    otra cosa) o si no quedan marcos.
    """
    if fault_address is None or not STACK_LIMIT <= fault_address < STACK_TOP:
        return False
    virtual_page = fault_address // kernel.machine.page_size
    if process.page_table[virtual_page] is not None:
        return False
    try:
        frame_number = kernel.frame_allocator.allocate_frame()
    except MemoryError:
        return False
    page_size = kernel.machine.page_size
    kernel.machine.write_physical(frame_number * page_size, bytes(page_size))
    process.page_table[virtual_page] = PageTableEntry(frame_number, writable=True)
    process.frames.append(frame_number)
    kernel.record_event("stack_grow", pid=process.pid, page=virtual_page, frame=frame_number)
    return True
