# Capítulo 1 del libro: book/01-procesos.md (sección "Cargar un programa").
# El mapa de memoria de un proceso se detalla en el capítulo 3.
#
# Cargar un programa es darle memoria propia y copiar en ella su código.
#
# Cada proceso ve su memoria empezando en la dirección virtual 0. Por debajo,
# sus páginas pueden estar en cualquier marco de la RAM: la tabla de páginas
# hace la traducción (capítulo 4). Así dos programas pueden usar la misma
# dirección 0 sin pisarse.
#
# Mapa de memoria (virtual) de todos los procesos:
#
#   0x0000  código del programa (las páginas que haga falta)
#   ...     nada: usar estas direcciones provoca un fallo de página
#   0x8000  página de datos:
#             0x8000-0x807F  texto de los argumentos que le pasa exec
#             0x8080-0x80FF  variables del programa
#   0x8100  más datos, si el programa los pide con sbrk (capítulo 4)
#   ...
#   0xEC00  la pila: crece hacia abajo desde 0xF000 y no puede pasar de
#           0xEC00 (4 páginas). Sus páginas se reservan al usarlas
#           (capítulo 4, sección "La pila": minimos/kernel/stack.py)
#   0xF000  la página compartida, si el proceso la pide (capítulo 6)
#
# Desde el capítulo 4, las páginas de código son de SOLO LECTURA: un programa
# que intenta escribir en su propio código provoca un fallo de página.

from minimos.machine import PageTableEntry

DATA_START = 0x8000
ARGUMENTS_ADDRESS = DATA_START
VARIABLES_ADDRESS = 0x8080
HEAP_START = 0x8100  # Donde empieza lo que se pide con sbrk.
STACK_TOP = 0xF000    # El sp de un proceso nuevo: la pila empieza justo debajo.
STACK_LIMIT = 0xEC00  # La pila no puede crecer por debajo de aquí.
MAX_ARGUMENT_LENGTH = VARIABLES_ADDRESS - ARGUMENTS_ADDRESS - 1  # deja sitio al byte 0


def pages_needed(program_size, page_size):
    """Cuántas páginas hacen falta para el programa (redondeando hacia arriba)."""
    return (program_size + page_size - 1) // page_size


def load_program(machine, frame_allocator, program_bytes):
    """Reserva memoria para un programa y lo copia en ella.

    Devuelve (tabla_de_páginas, marcos_usados).
    """
    page_size = machine.page_size
    page_table = [None] * machine.virtual_page_count
    frames = []

    code_pages = pages_needed(len(program_bytes), page_size)
    data_page = DATA_START // page_size
    try:
        for virtual_page in list(range(code_pages)) + [data_page]:
            frame_number = frame_allocator.allocate_frame()
            is_data_page = virtual_page == data_page
            page_table[virtual_page] = PageTableEntry(frame_number, writable=is_data_page)
            frames.append(frame_number)
            # Copiamos el trozo del programa que cae en esta página (en la
            # página de datos no cae nada: se queda a ceros).
            piece = program_bytes[virtual_page * page_size:(virtual_page + 1) * page_size]
            machine.write_physical(frame_number * page_size, piece)
    except MemoryError:
        for frame_number in frames:
            frame_allocator.free_frame(frame_number)
        raise

    return page_table, frames
