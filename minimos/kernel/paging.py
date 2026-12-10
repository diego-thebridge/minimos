# Capítulo 5 del libro: book/05-memoria-virtual.md.
#
# Memoria virtual de verdad: los procesos pueden tener más páginas de las que
# caben en la RAM. Las que no caben esperan en el disco, en el área de
# intercambio (swap.py).
#
#   - Cuando hace falta un marco y no queda ninguno, evict_one_page() elige
#     una página (con la política de reemplazo), la copia al disco y libera
#     su marco. La fila de la tabla se queda, pero marcada como no presente.
#   - Cuando el proceso vuelve a usar esa página, la MMU provoca un fallo de
#     página. handle_page_fault() la trae del disco a un marco libre y el
#     proceso repite la instrucción como si nada.
#
# Nada de esto está activo si el kernel no tiene área de intercambio: en los
# capítulos 1 a 4, quedarse sin marcos es simplemente un error.


def resident_pages(kernel):
    """Qué página de qué proceso hay en cada marco: {marco: (proceso, página)}.

    Solo cuenta las páginas de procesos que ya tienen su tabla puesta, y se
    salta la página compartida del capítulo 6. Una
    tabla a medio construir (en mitad de un fork o un exec) no aparece, así
    que sus páginas no pueden ser víctimas mientras se construye.
    """
    owners = {}
    for process in kernel.process_table.live_processes():
        for virtual_page, entry in enumerate(process.page_table):
            if entry is None or not entry.present:
                continue
            if entry.frame == kernel.shared_frame:
                continue  # Capítulo 6: la página compartida no sale al disco.
            owners[entry.frame] = (process, virtual_page)
    return owners


def evict_one_page(kernel):
    """Echa una página al disco para dejar un marco libre."""
    owners = resident_pages(kernel)
    victim_frame = kernel.replacement_policy.choose_victim(set(owners))
    if victim_frame is None:
        raise MemoryError("no hay ninguna página que se pueda echar al disco")
    process, virtual_page = owners[victim_frame]
    evict_page(kernel, process, virtual_page)


def evict_page(kernel, process, virtual_page):
    """Saca una página de la RAM: la copia al disco si hace falta y libera su marco."""
    entry = process.page_table[virtual_page]
    slot = process.swap_slots.get(virtual_page)
    if slot is None:
        # Primera vez que sale: necesita un hueco y hay que escribirla.
        slot = kernel.swap.allocate_slot()
        process.swap_slots[virtual_page] = slot
        must_write = True
    else:
        # Ya tiene una copia en el disco. Solo hay que escribirla otra vez si
        # ha cambiado desde que la trajimos: eso dice la marca "escrita".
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


def page_in(kernel, process, virtual_page):
    """Trae del disco una página que no está en la RAM."""
    entry = process.page_table[virtual_page]
    frame = kernel.frame_allocator.allocate_frame()  # Puede echar a otra página.
    slot = process.swap_slots[virtual_page]
    kernel.machine.write_physical(frame * kernel.machine.page_size, kernel.swap.read(slot))
    entry.frame = frame
    entry.present = True
    entry.accessed = False
    entry.dirty = False  # Ahora la RAM y el disco tienen lo mismo.
    process.frames.append(frame)
    kernel.record_event("swap_in", pid=process.pid, page=virtual_page, frame=frame, slot=slot)


def handle_page_fault(kernel, process, fault_address):
    """Atiende un fallo de página. Devuelve True si se ha resuelto.

    Solo se resuelve si la página es del proceso pero está en el disco. Si
    la página no existe o el acceso no está permitido, es un error de
    verdad y el kernel matará al proceso.
    """
    if fault_address is None:
        return False
    virtual_page = fault_address // kernel.machine.page_size
    if virtual_page >= len(process.page_table):
        return False
    entry = process.page_table[virtual_page]
    if entry is None or entry.present:
        return False
    page_in(kernel, process, virtual_page)
    return True


def make_resident(kernel, process, virtual_address, length):
    """Trae a la RAM las páginas de un trozo de memoria del proceso.

    El kernel lo usa antes de copiar datos de o hacia el proceso (write,
    exec): él no pasa por la MMU, así que nadie le avisaría con un fallo.
    """
    page_size = kernel.machine.page_size
    first_page = virtual_address // page_size
    last_page = min((virtual_address + max(length, 1) - 1) // page_size, len(process.page_table) - 1)
    for virtual_page in range(first_page, last_page + 1):
        entry = process.page_table[virtual_page]
        if entry is not None and not entry.present:
            page_in(kernel, process, virtual_page)


def record_page_usage(kernel):
    """Cuenta a la política qué páginas se han usado y borra la marca.

    El kernel no ve cada acceso a memoria: solo la marca "usada" que deja la
    MMU. Por eso la mira cada vez que entra (en cada trampa) y la vuelve a
    poner a False, para saber si la página se usa otra vez después.
    """
    now = kernel.machine.instructions_executed
    for frame, (process, virtual_page) in resident_pages(kernel).items():
        entry = process.page_table[virtual_page]
        if entry.accessed:
            kernel.replacement_policy.used(frame, now)
            entry.accessed = False


def read_page_content(kernel, process, virtual_page):
    """El contenido de una página, esté en la RAM o en el disco."""
    entry = process.page_table[virtual_page]
    page_size = kernel.machine.page_size
    if entry.present:
        return kernel.machine.read_physical(entry.frame * page_size, page_size)
    return kernel.swap.read(process.swap_slots[virtual_page])
