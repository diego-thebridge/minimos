# Capítulo 7 del libro: book/07-ficheros.md (sección "Las llamadas").
#
#   open(ruta, modo)            abre un fichero; devuelve un descriptor.
#                                modo 0: para leer. modo 1: para escribir
#                                (lo crea si no existe y lo vacía si existe).
#   read(fd, dirección, n)      lee hasta n bytes; devuelve cuántos (0 = se acabó).
#   write(fd, dirección, n)     está en syscalls_console.py: vale para todo.
#   close(fd)                   cierra el descriptor.
#   mkdir(ruta)                 crea un directorio vacío.
#
# Todas devuelven -1 (0xFFFF) si algo falla.

from .filesystem import TYPE_DIRECTORY, TYPE_FILE, FileSystemError
from .files import InodeFile, close, get_file, install
from .paging import make_resident
from .user_memory import BadUserAddress, copy_string_from_user, copy_to_user

ERROR = 0xFFFF
MODE_READ = 0
MODE_WRITE = 1
MAX_PATH_LENGTH = 64


def read_path(kernel, process, address):
    make_resident(kernel, process, address, MAX_PATH_LENGTH)
    return copy_string_from_user(kernel.machine, process, address, MAX_PATH_LENGTH)


def sys_open(kernel, process, path_address, mode, _unused):
    file_system = kernel.file_system
    if file_system is None or mode not in (MODE_READ, MODE_WRITE):
        return ERROR
    try:
        path = read_path(kernel, process, path_address)
        if mode == MODE_WRITE:
            inode = file_system.create(path, TYPE_FILE)
            file_system.truncate(inode)
        else:
            inode = file_system.resolve(path)
            if inode is None:
                return ERROR
    except (BadUserAddress, FileSystemError):
        return ERROR
    open_file = InodeFile(inode.number, readable=(mode == MODE_READ), writable=(mode == MODE_WRITE))
    descriptor = install(process, open_file)
    return ERROR if descriptor is None else descriptor


def sys_read(kernel, process, descriptor, address, length):
    open_file = get_file(process, descriptor)
    if open_file is None or not open_file.readable:
        return ERROR
    make_resident(kernel, process, address, length)
    data = open_file.read(kernel, length)
    try:
        copy_to_user(kernel.machine, process, address, data)
    except BadUserAddress:
        return ERROR
    return len(data)


def sys_close(kernel, process, descriptor, _unused_1, _unused_2):
    if get_file(process, descriptor) is None:
        return ERROR
    close(process, descriptor)
    return 0


def sys_mkdir(kernel, process, path_address, _unused_1, _unused_2):
    if kernel.file_system is None:
        return ERROR
    try:
        kernel.file_system.create(read_path(kernel, process, path_address), TYPE_DIRECTORY)
    except (BadUserAddress, FileSystemError):
        return ERROR
    return 0
