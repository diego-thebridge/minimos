# Capítulo 0 del libro: book/00-la-maquina.md (sección "La MMU").
# La paginación se explica a fondo en el capítulo 4 (book/04-paginacion.md).
#
# La MMU (unidad de gestión de memoria) traduce direcciones virtuales, las que
# usa el programa, a direcciones físicas, las de la RAM de verdad.
#
# La traducción usa una tabla de páginas que prepara el kernel:
#   - La memoria se divide en páginas de PAGE_SIZE bytes.
#   - tabla[número_de_página_virtual] = una entrada (PageTableEntry), o None.
#   - None significa "esa página no existe para este programa": fallo de página.
#   - La entrada dice en qué marco de la RAM está la página y qué se permite
#     hacer con ella. Escribir en una página de solo lectura también es un
#     fallo de página.
#
# Además, la MMU apunta en la entrada si la página se ha usado (accessed) y
# si se ha escrito en ella (dirty). El kernel lo aprovecha en el capítulo 5.
#
# Capítulo 5 (book/05-memoria-virtual.md): una entrada puede existir pero
# estar marcada como "no presente" (present=False). La página es del proceso,
# pero ahora mismo está en el disco, no en la RAM. Usarla también provoca un
# fallo de página, y el kernel la trae de vuelta.
#
# Si no hay tabla de páginas (None), la MMU está apagada y cada dirección
# virtual es igual a la física.

from dataclasses import dataclass

PAGE_SIZE = 256
ADDRESS_SPACE_SIZE = 0x10000  # Las direcciones tienen 16 bits.
VIRTUAL_PAGE_COUNT = ADDRESS_SPACE_SIZE // PAGE_SIZE


@dataclass
class PageTableEntry:
    """Una fila de la tabla de páginas."""

    frame: int                 # En qué marco de la RAM está la página.
    writable: bool = True      # ¿Se puede escribir? Si no, es de solo lectura.
    accessed: bool = False     # La MMU lo pone a True cada vez que se usa.
    dirty: bool = False        # La MMU lo pone a True cada vez que se escribe.
    present: bool = True       # Capítulo 5: False si la página está en el disco.


class PageFault(Exception):
    """La MMU no puede hacer la traducción que se le pide."""

    def __init__(self, virtual_address, is_write, reason):
        super().__init__(f"fallo de página en la dirección virtual {virtual_address}: {reason}")
        self.virtual_address = virtual_address
        self.is_write = is_write
        self.reason = reason


class MemoryManagementUnit:
    def __init__(self):
        self.page_table = None

    def translate(self, virtual_address, is_write=False):
        """Devuelve la dirección física que corresponde a virtual_address."""
        if self.page_table is None:
            return virtual_address

        page_number = virtual_address // PAGE_SIZE
        offset = virtual_address % PAGE_SIZE

        if page_number >= len(self.page_table) or self.page_table[page_number] is None:
            raise PageFault(virtual_address, is_write, "la página no existe")
        entry = self.page_table[page_number]
        if not entry.present:
            raise PageFault(virtual_address, is_write, "la página está en el disco")
        if is_write and not entry.writable:
            raise PageFault(virtual_address, is_write, "escritura en una página de solo lectura")

        entry.accessed = True
        if is_write:
            entry.dirty = True
        return entry.frame * PAGE_SIZE + offset
