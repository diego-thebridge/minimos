# Capítulo 8 del libro: book/08-shell.md (sección "Ejecútalo").
#
# Todo junto: un disco con un sistema de ficheros, los programas del
# capítulo 7 en el catálogo de exec, y la shell como primer proceso.
#
# Por defecto, lo que "teclea" el usuario es una lista preparada, para que
# la demo sea siempre igual. Con --interactivo, el teclado es el de verdad:
# escribe órdenes y termina con Ctrl+D.

import tempfile
from pathlib import Path

from minimos.kernel import Kernel
from minimos.kernel.console import Console
from minimos.kernel.filesystem import TYPE_FILE, FileSystem
from minimos.machine import Machine
from minimos.programs.assembler import assemble
from minimos.programs.shell import SHELL_SOURCE
from minimos.programs.utilities import UTILITIES, install_utilities
from minimos.trace import Trace

WELCOME_TEXT = (
    "Bienvenido a MinimOS.\n"
    "Programas: " + " ".join(sorted(UTILITIES)) + "\n"
)

SCRIPTED_SESSION = [
    "ls",
    "cat /LEEME",
    "mkdir /tmp",
    "escribe /tmp/lista.txt",
    "pan",
    "leche",
    "",
    "cat /tmp/lista.txt",
    "",
    "ls /tmp",
    "echo hola, mundo",
    "rm /tmp/lista.txt",
]


def prepare_disk(disk):
    """Formatea el disco y deja un fichero de bienvenida."""
    file_system = FileSystem.format(disk)
    welcome = file_system.create("/LEEME", TYPE_FILE)
    file_system.write(welcome, 0, WELCOME_TEXT.encode("utf-8"))
    return file_system


def boot_shell(disk_path, console, seed=0, quantum=10, jitter=0, max_instructions=1_000_000):
    trace = Trace()
    machine = Machine(seed=seed, timer_jitter=jitter, disk_path=disk_path, trace=trace)
    file_system = prepare_disk(machine.disk)
    kernel = Kernel(machine, quantum=quantum, console=console, file_system=file_system)
    install_utilities(kernel)
    kernel.spawn("sh", assemble(SHELL_SOURCE))
    kernel.run(max_instructions=max_instructions)
    return machine, kernel, trace


def run_demo(seed=0, quantum=10, jitter=0, interactive=False, **_options):
    print("Capítulo 8 — La shell: todo junto\n")
    if interactive:
        print("Escribe órdenes (ls, cat, echo, mkdir, escribe). Ctrl+D para salir.\n")
        console = Console(read_from_keyboard=True, echo=True)
    else:
        console = Console(SCRIPTED_SESSION)
    with tempfile.TemporaryDirectory() as folder:
        machine, kernel, trace = boot_shell(Path(folder) / "disco.img", console, seed=seed,
                                            quantum=quantum, jitter=jitter)
    if not interactive:
        print("\n".join("  " + line for line in console.output.rstrip("\n").split("\n")))

    created = len(trace.events_of_kind("spawn"))
    execs = len(trace.events_of_kind("exec"))
    calls = len(trace.events_of_kind("syscall"))
    print(f"\n  Por debajo: {created} procesos creados, {execs} exec, {calls} llamadas al sistema,")
    print(f"  {machine.instructions_executed} instrucciones y {machine.timer_interrupts} interrupciones del reloj.")
