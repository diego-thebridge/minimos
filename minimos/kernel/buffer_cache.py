# Capítulo 7 del libro: book/07-ficheros.md (sección "La caché de bloques").
#
# Leer del disco es lento, y el sistema de ficheros lee una y otra vez los
# mismos bloques (el superbloque, el mapa de bits, los inodos...). La caché
# de bloques guarda en memoria del kernel una copia de los últimos bloques
# usados.
#
#   - Al leer: si el bloque está en la caché, no se toca el disco (acierto).
#     Si no, se lee del disco y se guarda (fallo), echando al que lleve más
#     tiempo sin usarse si la caché está llena: LRU, como en el capítulo 5.
#   - Al escribir: se actualiza la copia de la caché y también el disco en el
#     momento ("escritura inmediata"). Así, si la máquina se apaga, el disco
#     nunca se queda atrás.

DEFAULT_CAPACITY = 6


class BufferCache:
    def __init__(self, disk, capacity=DEFAULT_CAPACITY):
        self.disk = disk
        self.capacity = capacity
        self.blocks = {}         # número de bloque -> bytes
        self.recent_order = []   # el último es el usado más recientemente
        self.hits = 0
        self.misses = 0

    def read_block(self, block_number):
        if block_number in self.blocks:
            self.hits += 1
        else:
            self.misses += 1
            self._store(block_number, self.disk.read_block(block_number))
        self._touch(block_number)
        return self.blocks[block_number]

    def write_block(self, block_number, data):
        data = bytes(data)
        self.disk.write_block(block_number, data)
        self._store(block_number, data)
        self._touch(block_number)

    def _store(self, block_number, data):
        if block_number not in self.blocks and len(self.blocks) >= self.capacity:
            oldest = self.recent_order.pop(0)
            del self.blocks[oldest]
        self.blocks[block_number] = data

    def _touch(self, block_number):
        if block_number in self.recent_order:
            self.recent_order.remove(block_number)
        self.recent_order.append(block_number)
