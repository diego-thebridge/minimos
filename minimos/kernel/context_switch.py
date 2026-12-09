# Capítulo 1 del libro: book/01-procesos.md (sección "El cambio de contexto").
#
# Cambiar de contexto es guardar el estado de la CPU del proceso que sale y
# cargar el del proceso que entra. Si se hace bien, cada proceso cree que
# tiene la CPU para él solo: no nota que alguien la ha usado entre medias.
#
# "Estado de la CPU" son los registros, el contador de programa y la tabla de
# páginas que usa la MMU.


def save_context(machine, process):
    """Copia los registros y el pc de la CPU a la ficha del proceso."""
    process.saved_context = machine.read_context()


def restore_context(machine, process):
    """Carga en la CPU los registros, el pc y la memoria del proceso."""
    machine.set_page_table(process.page_table)
    machine.write_context(process.saved_context)
