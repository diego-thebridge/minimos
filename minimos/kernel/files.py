# Capítulo 7 del libro: book/07-ficheros.md (sección "Descriptores de fichero").
#
# Un programa no trabaja con inodos: trabaja con DESCRIPTORES, números
# pequeños que le da open(). Cada proceso tiene su tabla de descriptores:
#
#   process.files[0]  la entrada estándar (el teclado de la consola)
#   process.files[1]  la salida estándar (la pantalla de la consola)
#   process.files[2..7]  lo que abra con open()
#
# Cada casilla apunta a un "fichero abierto", que sabe qué es (la consola o
# un inodo) y por dónde va leyendo o escribiendo (el desplazamiento). fork
# copia la tabla, así que padre e hijo comparten los mismos ficheros
# abiertos, desplazamiento incluido. Por eso cada fichero abierto cuenta
# cuántas casillas lo usan, y solo se cierra de verdad cuando llega a 0.

MAX_OPEN_FILES = 8
STANDARD_INPUT = 0
STANDARD_OUTPUT = 1


class ConsoleFile:
    """La consola vista como fichero: se lee del teclado y se escribe en la pantalla."""

    readable = True
    writable = True

    def __init__(self, console):
        self.console = console
        self.references = 0
        self.pending = b""  # Lo que queda de una línea que no cupo en un read.

    def read(self, kernel, length):
        if not self.pending:
            self.pending = self.console.read_line()
        data, self.pending = self.pending[:length], self.pending[length:]
        return data

    def write(self, kernel, data):
        self.console.write(data)
        return len(data)


class InodeFile:
    """Un fichero o directorio del disco, abierto."""

    def __init__(self, inode_number, readable, writable):
        self.inode_number = inode_number
        self.readable = readable
        self.writable = writable
        self.offset = 0
        self.references = 0

    def read(self, kernel, length):
        file_system = kernel.file_system
        data = file_system.read(file_system.read_inode(self.inode_number), self.offset, length)
        self.offset += len(data)
        return data

    def write(self, kernel, data):
        file_system = kernel.file_system
        written = file_system.write(file_system.read_inode(self.inode_number), self.offset, data)
        self.offset += written
        return written


def install(process, open_file):
    """Pone un fichero abierto en la casilla libre más baja. Devuelve el descriptor."""
    for descriptor, current in enumerate(process.files):
        if current is None:
            process.files[descriptor] = open_file
            open_file.references += 1
            return descriptor
    return None


def close(process, descriptor):
    open_file = process.files[descriptor]
    process.files[descriptor] = None
    open_file.references -= 1


def close_all(process):
    for descriptor, open_file in enumerate(process.files):
        if open_file is not None:
            close(process, descriptor)


def share_all(parent, child):
    """fork: el hijo recibe una copia de la tabla de descriptores del padre."""
    child.files = list(parent.files)
    for open_file in child.files:
        if open_file is not None:
            open_file.references += 1


def get_file(process, descriptor):
    if 0 <= descriptor < len(process.files):
        return process.files[descriptor]
    return None
