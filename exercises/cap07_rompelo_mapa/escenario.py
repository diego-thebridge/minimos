# El escenario del ejercicio: dos ficheros y un cat, con tu allocate_block.

import tempfile
from pathlib import Path
from unittest import mock

from minimos.demos.chapter_07_files import boot
from minimos.kernel.filesystem import FileSystem
from minimos.machine.disk import Disk

COMMANDS = ["escribe /a.txt", "escribe /b.txt", "cat /a.txt"]
TYPED_LINES = ["hola mundo", "", "adios", ""]


def run_scenario(allocate_function):
    """Devuelve lo que enseña el último cat."""
    with tempfile.TemporaryDirectory() as folder:
        disk_path = Path(folder) / "disco.img"
        FileSystem.format(Disk(disk_path))  # Formateamos con el allocate_block bueno.
        with mock.patch.object(FileSystem, "allocate_block", allocate_function):
            kernel, _fs = boot(disk_path, COMMANDS, TYPED_LINES)
    return kernel.console.output.split("$ cat /a.txt\n", 1)[1]
