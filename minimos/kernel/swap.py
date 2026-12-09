# Capítulo 5 del libro: book/05-memoria-virtual.md (sección "El área de intercambio").
#
# El área de intercambio (en inglés, swap) es un trozo del disco donde el
# kernel guarda las páginas que no caben en la RAM. Un bloque del disco mide
# lo mismo que una página, así que cada página cabe justo en un "hueco".
#
# El disco se reparte así (64 bloques de 256 bytes):
#
#   bloques  0 a 31   sistema de ficheros (capítulo 7)
#   bloques 32 a 63   área de intercambio
#
# Como los marcos, los huecos se reparten siempre empezando por el más bajo.

SWAP_FIRST_BLOCK = 32
SWAP_BLOCK_COUNT = 32


class SwapArea:
    def __init__(self, disk, first_block=SWAP_FIRST_BLOCK, block_count=SWAP_BLOCK_COUNT):
        self.disk = disk
        self.first_block = first_block
        self.free_slots = list(range(block_count))
        self.reads = 0
        self.writes = 0

    def allocate_slot(self):
        if not self.free_slots:
            raise MemoryError("el área de intercambio está llena")
        slot = min(self.free_slots)
        self.free_slots.remove(slot)
        return slot

    def free_slot(self, slot):
        self.free_slots.append(slot)

    def write(self, slot, page_bytes):
        self.writes += 1
        self.disk.write_block(self.first_block + slot, page_bytes)

    def read(self, slot):
        self.reads += 1
        return self.disk.read_block(self.first_block + slot)
