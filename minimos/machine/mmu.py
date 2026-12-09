# Capítulo 0 del libro: book/00-la-maquina.md (sección "La MMU").
# La paginación se explica a fondo en el capítulo 4.
#
# La MMU (unidad de gestión de memoria) traduce direcciones virtuales, las que
# usa el programa, a direcciones físicas, las de la RAM de verdad.
#
# La traducción usa una tabla de páginas que prepara el kernel:
#   - La memoria se divide en páginas de PAGE_SIZE bytes.
#   - tabla[número_de_página_virtual] = número de marco físico, o None.
#   - None significa "esa página no existe para este programa": fallo de página.
#
# Si no hay tabla de páginas (None), la MMU está apagada y cada dirección
# virtual es igual a la física.

PAGE_SIZE = 256
ADDRESS_SPACE_SIZE = 0x10000  # Las direcciones tienen 16 bits.
VIRTUAL_PAGE_COUNT = ADDRESS_SPACE_SIZE // PAGE_SIZE


class PageFault(Exception):
    """La dirección virtual no tiene traducción en la tabla de páginas."""

    def __init__(self, virtual_address):
        super().__init__(f"fallo de página en la dirección virtual {virtual_address}")
        self.virtual_address = virtual_address


class MemoryManagementUnit:
    def __init__(self):
        self.page_table = None

    def translate(self, virtual_address):
        """Devuelve la dirección física que corresponde a virtual_address."""
        if self.page_table is None:
            return virtual_address

        page_number = virtual_address // PAGE_SIZE
        offset = virtual_address % PAGE_SIZE

        if page_number >= len(self.page_table):
            raise PageFault(virtual_address)
        frame_number = self.page_table[page_number]
        if frame_number is None:
            raise PageFault(virtual_address)

        return frame_number * PAGE_SIZE + offset
