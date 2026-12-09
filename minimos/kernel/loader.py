# Capítulo 1 del libro: book/01-procesos.md (sección "Cargar un programa").
#
# Cargar un programa es darle memoria propia y copiar en ella su código.
#
# Cada proceso ve su memoria empezando en la dirección virtual 0. Por debajo,
# sus páginas pueden estar en cualquier marco de la RAM: la tabla de páginas
# hace la traducción (capítulo 4). Así dos programas pueden usar la misma
# dirección 0 sin pisarse.

EXTRA_DATA_PAGES = 1  # Una página más tras el código, para datos.


def pages_needed(program_size, page_size):
    """Cuántas páginas hacen falta para el programa (redondeando hacia arriba)."""
    return (program_size + page_size - 1) // page_size


def load_program(machine, frame_allocator, program_bytes):
    """Reserva memoria para un programa y lo copia en ella.

    Devuelve (tabla_de_páginas, marcos_usados).
    """
    page_size = machine.page_size
    page_count = pages_needed(len(program_bytes), page_size) + EXTRA_DATA_PAGES

    page_table = [None] * machine.virtual_page_count
    frames = []
    for virtual_page in range(page_count):
        frame_number = frame_allocator.allocate_frame()
        page_table[virtual_page] = frame_number
        frames.append(frame_number)

        # Copiamos el trozo del programa que cae en esta página.
        piece = program_bytes[virtual_page * page_size:(virtual_page + 1) * page_size]
        machine.write_physical(frame_number * page_size, piece)

    return page_table, frames
