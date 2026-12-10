import pytest

from minimos.demos.chapter_07_files import FIRST_BOOT_COMMANDS, TYPED_LINES, boot
from minimos.kernel import Kernel
from minimos.kernel.buffer_cache import BufferCache
from minimos.kernel.console import Console
from minimos.kernel.filesystem import DATA_START, ROOT_INODE, TYPE_DIRECTORY, TYPE_FILE, FileSystem, FileSystemError
from minimos.machine import Machine
from minimos.machine.disk import Disk
from minimos.programs.assembler import assemble


@pytest.fixture
def disk(tmp_path):
    return Disk(tmp_path / "disco.img")


@pytest.fixture
def file_system(disk):
    return FileSystem.format(disk)


def test_unformatted_disk_is_rejected(disk):
    with pytest.raises(FileSystemError):
        FileSystem(disk)


def test_format_creates_the_root_directory(file_system):
    root = file_system.read_inode(ROOT_INODE)
    assert root.type == TYPE_DIRECTORY
    assert [(n, name) for _p, n, name in file_system.entries(root)] == [(1, "."), (1, "..")]


def test_write_and_read_across_blocks(file_system):
    inode = file_system.create("/grande", TYPE_FILE)
    data = bytes(range(256)) * 2 + b"final"
    assert file_system.write(inode, 0, data) == len(data)
    inode = file_system.read_inode(inode.number)
    assert inode.size == len(data)
    assert len([block for block in inode.blocks if block]) == 3
    assert file_system.read(inode, 0, 10_000) == data
    assert file_system.read(inode, 510, 4) == data[510:514]


def test_paths_and_directories(file_system):
    file_system.create("/a", TYPE_DIRECTORY)
    file_system.create("/a/b", TYPE_DIRECTORY)
    created = file_system.create("/a/b/c.txt", TYPE_FILE)
    assert file_system.resolve("/a/b/c.txt").number == created.number
    assert file_system.resolve("/a/x") is None
    parent = file_system.resolve("/a/b")
    assert file_system.lookup(parent, "..") == file_system.resolve("/a").number
    with pytest.raises(FileSystemError):
        file_system.create("/nada/c.txt", TYPE_FILE)
    with pytest.raises(FileSystemError):
        file_system.create("/un_nombre_demasiado_largo", TYPE_FILE)


def test_truncate_gives_blocks_back(file_system):
    inode = file_system.create("/f", TYPE_FILE)
    file_system.write(inode, 0, b"x" * 300)
    used = [block for block in inode.blocks if block]
    assert all(file_system.is_block_used(block) for block in used)
    file_system.truncate(inode)
    assert not any(file_system.is_block_used(block) for block in used)


def test_files_survive_a_new_mount(disk, file_system):
    inode = file_system.create("/f", TYPE_FILE)
    file_system.write(inode, 0, b"persiste")
    again = FileSystem(disk)
    assert again.read(again.resolve("/f"), 0, 100) == b"persiste"


def test_full_disk_and_big_files_fail_cleanly(file_system):
    inode = file_system.create("/f", TYPE_FILE)
    with pytest.raises(FileSystemError):
        file_system.write(inode, 0, b"x" * (13 * 256))
    assert DATA_START > 0


def test_buffer_cache_counts_hits_and_evicts_least_recently_used(disk):
    cache = BufferCache(disk, capacity=2)
    cache.read_block(5)
    cache.read_block(6)
    cache.read_block(5)   # acierto
    cache.read_block(7)   # echa al 6
    cache.read_block(6)   # fallo otra vez
    assert (cache.hits, cache.misses) == (1, 4)
    assert set(cache.blocks) == {7, 6}


def make_kernel_with_fs(tmp_path, typed_lines=()):
    machine = Machine(disk_path=tmp_path / "disco.img")
    file_system = FileSystem.format(machine.disk)
    kernel = Kernel(machine, console=Console(list(typed_lines)), file_system=file_system)
    return kernel, file_system


def run_program(kernel, source):
    process = kernel.spawn("p", assemble(source))
    kernel.run()
    return process


def test_open_missing_file_returns_minus_one_and_descriptors_start_at_two(tmp_path):
    kernel, _fs = make_kernel_with_fs(tmp_path)
    run_program(kernel, """
        LOADI r0, 12           ; open("/no", 0)
        LOADI r1, ruta_no
        LOADI r2, 0
        SYSCALL
        MOV r1, r0
        LOADI r0, 1
        SYSCALL
        LOADI r0, 12           ; open("/si", 1)
        LOADI r1, ruta_si
        LOADI r2, 1
        SYSCALL
        MOV r1, r0
        LOADI r0, 1
        SYSCALL
        LOADI r0, 0
        LOADI r1, 0
        SYSCALL
    ruta_no:
        .string "/no"
    ruta_si:
        .string "/si"
    """)
    assert [number for _pid, number in kernel.printed_numbers] == [0xFFFF, 2]


def test_parent_and_child_share_the_file_offset(tmp_path):
    kernel, file_system = make_kernel_with_fs(tmp_path)
    run_program(kernel, """
        LOADI r0, 12           ; open("/log", 1) -> fd 2
        LOADI r1, ruta
        LOADI r2, 1
        SYSCALL
        LOADI r0, 3            ; fork()
        SYSCALL
        JZ r0, hijo
        LOADI r0, 4            ; el padre espera y luego escribe "P"
        SYSCALL
        LOADI r0, 6
        LOADI r1, 2
        LOADI r2, letra_p
        LOADI r3, 1
        SYSCALL
        LOADI r0, 0
        LOADI r1, 0
        SYSCALL
    hijo:
        LOADI r0, 6            ; el hijo escribe "H"
        LOADI r1, 2
        LOADI r2, letra_h
        LOADI r3, 1
        SYSCALL
        LOADI r0, 0
        LOADI r1, 0
        SYSCALL
    ruta:
        .string "/log"
    letra_p:
        .string "P"
    letra_h:
        .string "H"
    """)
    log = file_system.resolve("/log")
    assert file_system.read(log, 0, 10) == b"HP"  # Sin pisarse: el desplazamiento es compartido.


def test_demo_runs_and_data_survives_reboot(tmp_path):
    path = tmp_path / "disco.img"
    kernel, _fs = boot(path, FIRST_BOOT_COMMANDS, TYPED_LINES, format_disk=True)
    assert kernel.console.output.count("Hola, disco.") == 2  # lo tecleado y el cat
    kernel, _fs = boot(path, ["cat /docs/notas.txt"])
    assert "Hola, disco." in kernel.console.output


def test_utilities_report_errors(tmp_path):
    kernel, _fs = boot(tmp_path / "disco.img", ["cat /nada", "ls /nada", "mkdir /a/b"], format_disk=True)
    output = kernel.console.output
    assert "cat: no puedo abrir el fichero" in output
    assert "ls: no existe" in output
    assert "mkdir: no puedo crearlo" in output
