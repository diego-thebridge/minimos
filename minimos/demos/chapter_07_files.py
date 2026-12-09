# Capítulo 7 del libro: book/07-ficheros.md (sección "Ejecútalo").
#
# Dos arranques de la máquina sobre el mismo disco:
#   1. Formatea el disco y ejecuta un guion de órdenes que crea un directorio
#      y un fichero. Después enseña cómo ha quedado el disco por dentro.
#   2. Arranca otra máquina, con la RAM vacía, sobre el mismo disco, y lee el
#      fichero: los datos han sobrevivido al apagado.

import tempfile
from pathlib import Path

from minimos.kernel import Kernel
from minimos.kernel.console import Console
from minimos.kernel.filesystem import FileSystem
from minimos.machine import Machine
from minimos.programs.assembler import assemble
from minimos.programs.utilities import install_utilities, make_script_source
from minimos.trace import Trace
from minimos.viz.fs_view import (
    format_cache_stats,
    format_directory,
    format_disk_map,
    format_inodes,
    format_path_walk,
)

FIRST_BOOT_COMMANDS = ["mkdir /docs", "escribe /docs/notas.txt", "ls /", "ls /docs", "cat /docs/notas.txt"]
TYPED_LINES = ["Hola, disco.", "Esto sigue aquí tras apagar.", ""]
SECOND_BOOT_COMMANDS = ["cat /docs/notas.txt"]


def boot(disk_path, commands, typed_lines=(), format_disk=False, seed=0, quantum=10, jitter=0):
    """Arranca una máquina con el disco, ejecuta el guion y devuelve (kernel, sistema de ficheros)."""
    trace = Trace()
    machine = Machine(seed=seed, timer_jitter=jitter, disk_path=disk_path, trace=trace)
    if format_disk:
        FileSystem.format(machine.disk)
    file_system = FileSystem(machine.disk)
    kernel = Kernel(machine, quantum=quantum, console=Console(list(typed_lines)), file_system=file_system)
    install_utilities(kernel)
    kernel.spawn("guion", assemble(make_script_source(commands)))
    kernel.run()
    return kernel, file_system


def run_demo(seed=0, quantum=10, jitter=0, **_options):
    print("Capítulo 7 — Sistema de ficheros\n")
    with tempfile.TemporaryDirectory() as folder:
        disk_path = Path(folder) / "disco.img"

        print("Primer arranque: formatear el disco y ejecutar unas órdenes.\n")
        kernel, file_system = boot(disk_path, FIRST_BOOT_COMMANDS, TYPED_LINES, format_disk=True,
                                   seed=seed, quantum=quantum, jitter=jitter)
        print(indent(kernel.console.output))
        print("\nAsí ha quedado el disco (bloques 0 a 31):\n")
        print(format_disk_map(file_system))
        print("\nLa tabla de inodos:\n")
        print(format_inodes(file_system))
        print()
        print(format_directory(file_system, "/"))
        print(format_directory(file_system, "/docs"))
        print()
        print(format_path_walk(file_system, "/docs/notas.txt"))
        print()
        print(format_cache_stats(file_system.cache))

        print("\nSegundo arranque: otra máquina, con la RAM vacía, sobre el mismo disco.\n")
        kernel, file_system = boot(disk_path, SECOND_BOOT_COMMANDS, seed=seed, quantum=quantum, jitter=jitter)
        print(indent(kernel.console.output))
        print()
        print(format_cache_stats(file_system.cache))


def indent(text):
    return "\n".join("  " + line for line in text.rstrip("\n").split("\n"))
