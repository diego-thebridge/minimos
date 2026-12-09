# Capítulo 0 del libro: book/00-la-maquina.md (sección "La memoria").
#
# La memoria física (RAM): una fila de bytes numerados desde 0.
# Una "dirección" no es más que la posición de un byte en esa fila.

from .instructions import WORD_MASK


class PhysicalMemory:
    def __init__(self, size_in_bytes):
        self.size = size_in_bytes
        self.cells = bytearray(size_in_bytes)

    def read_byte(self, address):
        self._check_address(address)
        return self.cells[address]

    def write_byte(self, address, value):
        self._check_address(address)
        self.cells[address] = value & 0xFF

    def read_bytes(self, address, count):
        return bytes(self.read_byte(address + offset) for offset in range(count))

    def write_bytes(self, address, data):
        for offset, value in enumerate(data):
            self.write_byte(address + offset, value)

    def _check_address(self, address):
        if address < 0 or address >= self.size:
            raise IndexError(f"dirección física fuera de la RAM: {address}")


def join_word(high_byte, low_byte):
    """Une dos bytes en una palabra de 16 bits (el byte alto va primero)."""
    return ((high_byte << 8) | low_byte) & WORD_MASK


def split_word(value):
    """Parte una palabra de 16 bits en (byte alto, byte bajo)."""
    value = value & WORD_MASK
    return value >> 8, value & 0xFF
