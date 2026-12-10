# El escenario del ejercicio: diez órdenes echo seguidas, con tu shell.

import re
import tempfile
from pathlib import Path
from unittest import mock

from minimos.demos import chapter_08_shell
from minimos.kernel.console import Console
from minimos.programs.shell import make_shell_source

LINES = [f"echo eco {number}" for number in range(1, 11)]


def run_scenario(run_command):
    """Devuelve (lo que sale por la consola, cuántos ecos han salido)."""
    console = Console(LINES)
    source = make_shell_source(run_command=run_command)
    with tempfile.TemporaryDirectory() as folder:
        with mock.patch.object(chapter_08_shell, "SHELL_SOURCE", source):
            chapter_08_shell.boot_shell(Path(folder) / "disco.img", console)
    echoes = re.findall(r"(?<!echo )eco \d+", console.output)
    return console.output, len(echoes)
