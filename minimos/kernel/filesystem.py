# Capítulo 7 del libro: book/07-ficheros.md.
#
# Un sistema de ficheros al estilo de Unix v6, sobre los bloques 0 a 31 del
# disco (los bloques 32 a 63 son el área de intercambio del capítulo 5).
#
#   bloque 0        superbloque: un número mágico y el tamaño de cada zona
#   bloque 1        mapa de bits: qué bloques están ocupados (1) o libres (0)
#   bloques 2 y 3   tabla de inodos: 16 inodos de 32 bytes
#   bloques 4 a 31  datos: el contenido de ficheros y directorios
#
# Un INODO describe un fichero: su tipo, cuántos nombres tiene, cuánto mide
# y en qué bloques de datos está su contenido. No guarda el nombre.
#
#   bytes 0-1  tipo (0 libre, 1 fichero, 2 directorio)
#   bytes 2-3  enlaces: cuántas entradas de directorio apuntan a él
#   bytes 4-5  tamaño en bytes
#   bytes 6-29 los números de hasta 12 bloques de datos (0 = ninguno)
#
# Un DIRECTORIO es un fichero cuyo contenido es una lista de entradas de 16
# bytes: el número de inodo (2 bytes) y el nombre (14 bytes, relleno con 0).
# Una entrada con inodo 0 está libre. El inodo 1 es el directorio raíz, "/".
#
# Todas las lecturas y escrituras de bloques pasan por la caché de bloques.

import struct
from dataclasses import dataclass, field

from .buffer_cache import BufferCache

MAGIC = 0x4D4F  # "MO", de MinimOS.

FS_BLOCK_COUNT = 32
SUPERBLOCK = 0
BITMAP_BLOCK = 1
INODE_START = 2
INODE_BLOCKS = 2
DATA_START = INODE_START + INODE_BLOCKS

INODE_SIZE = 32
DIRECT_BLOCKS = 12
DIRENT_SIZE = 16
NAME_LENGTH = 14
ROOT_INODE = 1

TYPE_FREE = 0
TYPE_FILE = 1
TYPE_DIRECTORY = 2

INODE_FORMAT = ">HHH" + "H" * DIRECT_BLOCKS  # 30 bytes; los 2 últimos, sin usar
SUPERBLOCK_FORMAT = ">HHHHHH"


class FileSystemError(Exception):
    """Algo que el sistema de ficheros no puede hacer: falta sitio, no existe..."""


@dataclass
class Inode:
    number: int
    type: int = TYPE_FREE
    links: int = 0
    size: int = 0
    blocks: list = field(default_factory=lambda: [0] * DIRECT_BLOCKS)


class FileSystem:
    def __init__(self, disk, cache_capacity=None):
        self.disk = disk
        self.block_size = disk.block_size
        self.cache = BufferCache(disk) if cache_capacity is None else BufferCache(disk, cache_capacity)
        self.inodes_per_block = self.block_size // INODE_SIZE
        self.inode_count = INODE_BLOCKS * self.inodes_per_block
        magic = struct.unpack_from(">H", self.cache.read_block(SUPERBLOCK))[0]
        if magic != MAGIC:
            raise FileSystemError("el disco no tiene un sistema de ficheros: hay que formatearlo")

    # --- Formatear ------------------------------------------------------------

    @staticmethod
    def format(disk):
        """Crea un sistema de ficheros vacío: solo el directorio raíz."""
        block_size = disk.block_size
        superblock = struct.pack(SUPERBLOCK_FORMAT, MAGIC, FS_BLOCK_COUNT, BITMAP_BLOCK,
                                 INODE_START, INODE_BLOCKS, DATA_START)
        disk.write_block(SUPERBLOCK, superblock.ljust(block_size, b"\0"))
        for block in range(BITMAP_BLOCK, FS_BLOCK_COUNT):
            disk.write_block(block, bytes(block_size))
        file_system = FileSystem(disk)
        for block in range(DATA_START):
            file_system.set_block_used(block, True)  # Las zonas fijas, ocupadas.
        root = Inode(ROOT_INODE, TYPE_DIRECTORY, links=1)
        file_system.write_inode(root)
        file_system.add_entry(root, ".", ROOT_INODE)
        file_system.add_entry(root, "..", ROOT_INODE)
        return file_system

    # --- Mapa de bits ---------------------------------------------------------

    def is_block_used(self, block_number):
        bitmap = self.cache.read_block(BITMAP_BLOCK)
        return bool(bitmap[block_number // 8] & (1 << (block_number % 8)))

    def set_block_used(self, block_number, used):
        bitmap = bytearray(self.cache.read_block(BITMAP_BLOCK))
        mask = 1 << (block_number % 8)
        if used:
            bitmap[block_number // 8] |= mask
        else:
            bitmap[block_number // 8] &= ~mask
        self.cache.write_block(BITMAP_BLOCK, bitmap)

    def allocate_block(self):
        """Busca un bloque de datos libre, lo marca como ocupado y lo pone a ceros."""
        for block_number in range(DATA_START, FS_BLOCK_COUNT):
            if not self.is_block_used(block_number):
                self.set_block_used(block_number, True)
                self.cache.write_block(block_number, bytes(self.block_size))
                return block_number
        raise FileSystemError("el disco está lleno")

    def free_block(self, block_number):
        self.set_block_used(block_number, False)

    # --- Inodos ---------------------------------------------------------------

    def _inode_position(self, number):
        block = INODE_START + number // self.inodes_per_block
        offset = (number % self.inodes_per_block) * INODE_SIZE
        return block, offset

    def read_inode(self, number):
        block, offset = self._inode_position(number)
        values = struct.unpack_from(INODE_FORMAT, self.cache.read_block(block), offset)
        return Inode(number, values[0], values[1], values[2], list(values[3:]))

    def write_inode(self, inode):
        block, offset = self._inode_position(inode.number)
        data = bytearray(self.cache.read_block(block))
        struct.pack_into(INODE_FORMAT, data, offset, inode.type, inode.links, inode.size, *inode.blocks)
        self.cache.write_block(block, data)

    def allocate_inode(self, inode_type):
        for number in range(ROOT_INODE, self.inode_count):
            inode = self.read_inode(number)
            if inode.type == TYPE_FREE:
                inode = Inode(number, inode_type)
                self.write_inode(inode)
                return inode
        raise FileSystemError("no quedan inodos libres")

    def used_inodes(self):
        return [inode for inode in (self.read_inode(n) for n in range(self.inode_count))
                if inode.type != TYPE_FREE]

    # --- Leer y escribir el contenido de un inodo -----------------------------

    def read(self, inode, offset, length):
        """Lee hasta `length` bytes del contenido de un inodo, desde `offset`."""
        length = max(0, min(length, inode.size - offset))
        data = bytearray()
        while len(data) < length:
            position = offset + len(data)
            block = inode.blocks[position // self.block_size]
            start = position % self.block_size
            piece = self.cache.read_block(block)[start:start + length - len(data)]
            data += piece
        return bytes(data)

    def write(self, inode, offset, data):
        """Escribe `data` en el contenido de un inodo desde `offset`. Crece si hace falta."""
        written = 0
        while written < len(data):
            position = offset + written
            index = position // self.block_size
            if index >= DIRECT_BLOCKS:
                raise FileSystemError("el fichero no puede crecer más")
            if inode.blocks[index] == 0:
                inode.blocks[index] = self.allocate_block()
            block = bytearray(self.cache.read_block(inode.blocks[index]))
            start = position % self.block_size
            piece = data[written:written + self.block_size - start]
            block[start:start + len(piece)] = piece
            self.cache.write_block(inode.blocks[index], block)
            written += len(piece)
        inode.size = max(inode.size, offset + written)
        self.write_inode(inode)
        return written

    def truncate(self, inode):
        """Vacía un fichero: devuelve sus bloques al mapa de bits."""
        for index, block in enumerate(inode.blocks):
            if block != 0:
                self.free_block(block)
                inode.blocks[index] = 0
        inode.size = 0
        self.write_inode(inode)

    # --- Directorios ----------------------------------------------------------

    def entries(self, directory):
        """Las entradas de un directorio: lista de (posición, inodo, nombre)."""
        content = self.read(directory, 0, directory.size)
        result = []
        for position in range(0, len(content), DIRENT_SIZE):
            number = struct.unpack_from(">H", content, position)[0]
            name = content[position + 2:position + DIRENT_SIZE].rstrip(b"\0").decode("utf-8", "replace")
            result.append((position, number, name))
        return result

    def lookup(self, directory, name):
        """El número de inodo que tiene ese nombre en el directorio, o None."""
        for _position, number, entry_name in self.entries(directory):
            if number != 0 and entry_name == name:
                return number
        return None

    def add_entry(self, directory, name, number):
        encoded = name.encode("utf-8")
        if not encoded or len(encoded) > NAME_LENGTH or "/" in name:
            raise FileSystemError(f"nombre no válido: {name!r}")
        entry = struct.pack(">H", number) + encoded.ljust(NAME_LENGTH, b"\0")
        free_positions = [position for position, entry_number, _ in self.entries(directory) if entry_number == 0]
        position = free_positions[0] if free_positions else directory.size
        self.write(directory, position, entry)

    # --- Rutas ----------------------------------------------------------------

    def resolve(self, path):
        """Sigue una ruta como "/docs/notas.txt" desde la raíz. Devuelve el inodo o None."""
        inode = self.read_inode(ROOT_INODE)
        for name in split_path(path):
            if inode.type != TYPE_DIRECTORY:
                return None
            number = self.lookup(inode, name)
            if number is None:
                return None
            inode = self.read_inode(number)
        return inode

    def resolve_parent(self, path):
        """Para "/docs/notas.txt" devuelve (inodo de /docs, "notas.txt")."""
        names = split_path(path)
        if not names:
            raise FileSystemError("la raíz no tiene padre")
        parent = self.resolve("/" + "/".join(names[:-1]))
        if parent is None or parent.type != TYPE_DIRECTORY:
            raise FileSystemError(f"no existe el directorio de {path}")
        return parent, names[-1]

    def create(self, path, inode_type):
        """Crea un fichero o un directorio vacío. Si ya existe un fichero, lo devuelve."""
        parent, name = self.resolve_parent(path)
        existing = self.lookup(parent, name)
        if existing is not None:
            inode = self.read_inode(existing)
            if inode_type == TYPE_FILE and inode.type == TYPE_FILE:
                return inode
            raise FileSystemError(f"ya existe: {path}")
        inode = self.allocate_inode(inode_type)
        inode.links = 1
        self.write_inode(inode)
        if inode_type == TYPE_DIRECTORY:
            self.add_entry(inode, ".", inode.number)
            self.add_entry(inode, "..", parent.number)
        self.add_entry(parent, name, inode.number)
        return inode


def split_path(path):
    """ "/docs//notas.txt" -> ["docs", "notas.txt"]. Todas las rutas empiezan en la raíz."""
    return [name for name in path.split("/") if name]
