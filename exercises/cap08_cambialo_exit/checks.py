# Comprobaciones del ejercicio. Reciben el módulo con tus BUILTINS.

import tempfile
from pathlib import Path
from unittest import mock

from minimos.demos import chapter_08_shell
from minimos.kernel.console import Console
from minimos.programs.shell import make_shell_source


def run_session(solution, lines):
    console = Console(lines)
    with tempfile.TemporaryDirectory() as folder:
        with mock.patch.object(chapter_08_shell, "SHELL_SOURCE", make_shell_source(builtins=solution.BUILTINS)):
            _machine, _kernel, trace = chapter_08_shell.boot_shell(Path(folder) / "disco.img", console)
    return console.output, trace


def check_exit_ends_the_shell(solution):
    output, trace = run_session(solution, ["exitazo", "ex", "echo uno", "exit", "echo dos"])
    assert output.count("sh: no existe la orden") == 2, "solo la línea exacta «exit» es la orden interna"
    assert "uno" in output, "la shell ya no ejecuta órdenes normales"
    assert "dos" not in output, "después de exit la shell sigue leyendo órdenes"
    shell_exit = [dict(event.details) for event in trace.events_of_kind("exit") if dict(event.details)["pid"] == 1]
    assert shell_exit and shell_exit[0]["status"] == 0, "la shell tiene que terminar con exit(0)"

