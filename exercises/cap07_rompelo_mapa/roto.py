# Capítulo 7 · Ejercicio "rómpelo": olvidarse de apuntar el bloque.
# Enunciado en enunciado.md, en esta misma carpeta.
#
# Esta es una copia exacta de FileSystem.allocate_block
# (minimos/kernel/filesystem.py). Borra la línea que marca el bloque como
# ocupado en el mapa de bits.

from minimos.kernel.filesystem import DATA_START, FS_BLOCK_COUNT, FileSystemError


def broken_allocate_block(self):
    for block_number in range(DATA_START, FS_BLOCK_COUNT):
        if not self.is_block_used(block_number):
            self.set_block_used(block_number, True)
            self.cache.write_block(block_number, bytes(self.block_size))
            return block_number
    raise FileSystemError("el disco está lleno")
