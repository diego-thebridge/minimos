# Solución del ejercicio cap07_rompelo_mapa.
#
# /a.txt recibe el primer bloque libre, el 5, pero el mapa de bits no se
# entera. Cuando /b.txt pide un bloque, el 5 sigue "libre": se lo dan, lo
# ponen a ceros (borrando "hola mundo") y escriben "adios\n". /a.txt sigue
# diciendo que mide 11 bytes en el bloque 5: el cat lee "adios\n" y cinco
# bytes 0, que la consola no enseña.

from minimos.kernel.filesystem import DATA_START, FS_BLOCK_COUNT, FileSystemError


def broken_allocate_block(self):
    for block_number in range(DATA_START, FS_BLOCK_COUNT):
        if not self.is_block_used(block_number):
            self.cache.write_block(block_number, bytes(self.block_size))
            return block_number
    raise FileSystemError("el disco está lleno")


LO_QUE_ENSENA_CAT = "adios\n"
