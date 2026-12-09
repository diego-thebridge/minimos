# Solución del ejercicio cap07_cambialo_borrar.

from minimos.kernel.filesystem import DIRENT_SIZE, TYPE_FILE, TYPE_FREE, FileSystemError
from minimos.kernel.syscalls_files import read_path
from minimos.kernel.user_memory import BadUserAddress

ERROR = 0xFFFF
UNLINK_NUMBER = 16


def sys_unlink(kernel, process, path_address, _unused_1, _unused_2):
    file_system = kernel.file_system
    try:
        path = read_path(kernel, process, path_address)
        parent, name = file_system.resolve_parent(path)
    except (BadUserAddress, FileSystemError):
        return ERROR
    for position, number, entry_name in file_system.entries(parent):
        if number == 0 or entry_name != name:
            continue
        inode = file_system.read_inode(number)
        if inode.type != TYPE_FILE:
            return ERROR  # Los directorios no se borran con unlink.
        file_system.write(parent, position, bytes(DIRENT_SIZE))  # La entrada queda libre.
        inode.links -= 1
        file_system.write_inode(inode)
        if inode.links == 0:
            file_system.truncate(inode)
            inode.type = TYPE_FREE
            file_system.write_inode(inode)
        return 0
    return ERROR
