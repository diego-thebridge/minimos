# Comprobaciones del ejercicio. Reciben el módulo con tu unlink.

import tempfile
from contextlib import contextmanager
from pathlib import Path

from minimos.kernel import Kernel
from minimos.kernel.filesystem import TYPE_DIRECTORY, TYPE_FILE, FileSystem
from minimos.machine import Machine
from minimos.programs.assembler import assemble


def unlink_program(path):
    return f"""
        LOADI r0, 16           ; unlink(ruta)
        LOADI r1, ruta
        SYSCALL
        MOV r1, r0
        LOADI r0, 1            ; print_number(resultado)
        SYSCALL
        LOADI r0, 0
        LOADI r1, 0
        SYSCALL
    ruta:
        .string "{path}"
    """


@contextmanager
def run_unlink(solution, path, prepare):
    """Prepara un disco, ejecuta unlink(path) y entrega (impreso, sistema de ficheros)."""
    with tempfile.TemporaryDirectory() as folder:
        machine = Machine(disk_path=Path(folder) / "disco.img")
        file_system = FileSystem.format(machine.disk)
        prepare(file_system)
        kernel = Kernel(machine, file_system=file_system)
        kernel.syscall_table[solution.UNLINK_NUMBER] = ("unlink", solution.sys_unlink)
        kernel.spawn("borra", assemble(unlink_program(path)))
        kernel.run()
        yield [number for _pid, number in kernel.printed_numbers], file_system


def with_file(file_system):
    inode = file_system.create("/docs", TYPE_DIRECTORY)
    inode = file_system.create("/docs/notas.txt", TYPE_FILE)
    file_system.write(inode, 0, b"x" * 300)


def check_removes_the_name(solution):
    with run_unlink(solution, "/docs/notas.txt", with_file) as (printed, file_system):
        assert printed == [0], f"unlink debería devolver 0 y devuelve {printed}"
        assert file_system.resolve("/docs/notas.txt") is None, "el nombre sigue en el directorio"
        names = [name for _p, number, name in file_system.entries(file_system.resolve("/docs")) if number]
        assert names == [".", ".."], f"en /docs quedan {names}"


def check_frees_inode_and_blocks(solution):
    blocks = []

    def prepare(file_system):
        with_file(file_system)
        inode = file_system.resolve("/docs/notas.txt")
        blocks.extend(block for block in inode.blocks if block)

    with run_unlink(solution, "/docs/notas.txt", prepare) as (_printed, file_system):
        assert not any(file_system.is_block_used(block) for block in blocks), "los bloques siguen ocupados"
        assert len(file_system.used_inodes()) == 2, "el inodo del fichero sigue ocupado"


def check_errors(solution):
    with run_unlink(solution, "/no/existe", with_file) as (printed, _fs):
        assert printed == [0xFFFF], "borrar algo que no existe devuelve -1"
    with run_unlink(solution, "/docs", with_file) as (printed, file_system):
        assert printed == [0xFFFF], "unlink no borra directorios: devuelve -1"
        assert file_system.resolve("/docs") is not None
