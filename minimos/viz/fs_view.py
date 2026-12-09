# Capítulo 7 del libro: book/07-ficheros.md (sección "Ejecútalo").
#
# Dibuja el sistema de ficheros: qué hay en cada bloque, la tabla de inodos,
# el contenido de un directorio y el camino que sigue una ruta.

from minimos.kernel.filesystem import (
    BITMAP_BLOCK,
    DATA_START,
    FS_BLOCK_COUNT,
    INODE_START,
    ROOT_INODE,
    SUPERBLOCK,
    TYPE_DIRECTORY,
    TYPE_FILE,
    split_path,
)

TYPE_NAMES = {TYPE_FILE: "fichero", TYPE_DIRECTORY: "directorio"}


def format_disk_map(file_system):
    symbols = []
    for block in range(FS_BLOCK_COUNT):
        if block == SUPERBLOCK:
            symbols.append("S")
        elif block == BITMAP_BLOCK:
            symbols.append("M")
        elif INODE_START <= block < DATA_START:
            symbols.append("I")
        else:
            symbols.append("#" if file_system.is_block_used(block) else ".")
    ruler = "".join(str(block // 10) if block % 10 == 0 else " " for block in range(FS_BLOCK_COUNT))
    return "\n".join([
        "  bloque   " + ruler,
        "           " + "".join(symbols),
        "  S superbloque · M mapa de bits · I inodos · # datos ocupados · . libre",
    ])


def format_inodes(file_system):
    lines = ["  inodo  tipo         enlaces  tamaño  bloques de datos"]
    for inode in file_system.used_inodes():
        blocks = [block for block in inode.blocks if block != 0]
        lines.append(f"  {inode.number:>5}  {TYPE_NAMES[inode.type]:<11}  {inode.links:>7}  {inode.size:>6}  {blocks}")
    return "\n".join(lines)


def format_directory(file_system, path):
    directory = file_system.resolve(path)
    lines = [f"  Directorio {path} (inodo {directory.number}):"]
    for _position, number, name in file_system.entries(directory):
        if number != 0:
            lines.append(f"    {name:<14} → inodo {number}")
    return "\n".join(lines)


def format_path_walk(file_system, path):
    """Explica paso a paso cómo se encuentra el inodo de una ruta."""
    inode = file_system.read_inode(ROOT_INODE)
    lines = [f"  Buscar {path}:", f"    «/» es siempre el inodo {ROOT_INODE}"]
    current = "/"
    for name in split_path(path):
        number = file_system.lookup(inode, name)
        lines.append(f"    busca «{name}» en las entradas de {current} → inodo {number}")
        inode = file_system.read_inode(number)
        current = current.rstrip("/") + "/" + name
    blocks = [block for block in inode.blocks if block != 0]
    lines.append(f"    el inodo {inode.number} dice: {inode.size} bytes, en los bloques {blocks}")
    return "\n".join(lines)


def format_cache_stats(cache):
    total = cache.hits + cache.misses
    return (f"  Caché de bloques: {total} lecturas, {cache.hits} aciertos y {cache.misses} fallos "
            f"(solo los fallos han ido al disco)")
