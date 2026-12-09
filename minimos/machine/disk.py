# Capítulo 0 del libro: book/00-la-maquina.md (sección "El disco").
# El sistema de ficheros que lo usa se explica en el capítulo 7.
#
# El disco es un fichero normal del ordenador anfitrión, dividido en bloques
# de tamaño fijo. Solo se puede leer o escribir un bloque entero cada vez,
# igual que en un disco de verdad.

import os

DEFAULT_BLOCK_SIZE = 256
DEFAULT_BLOCK_COUNT = 64


class Disk:
    def __init__(self, path, block_count=DEFAULT_BLOCK_COUNT, block_size=DEFAULT_BLOCK_SIZE):
        self.path = path
        self.block_count = block_count
        self.block_size = block_size
        if not os.path.exists(path):
            with open(path, "wb") as disk_file:
                disk_file.write(bytes(block_count * block_size))

    def read_block(self, block_number):
        self._check_block_number(block_number)
        with open(self.path, "rb") as disk_file:
            disk_file.seek(block_number * self.block_size)
            return disk_file.read(self.block_size)

    def write_block(self, block_number, data):
        self._check_block_number(block_number)
        if len(data) != self.block_size:
            raise ValueError(f"un bloque tiene que medir exactamente {self.block_size} bytes")
        with open(self.path, "r+b") as disk_file:
            disk_file.seek(block_number * self.block_size)
            disk_file.write(data)

    def _check_block_number(self, block_number):
        if block_number < 0 or block_number >= self.block_count:
            raise IndexError(f"el disco no tiene el bloque {block_number}")
