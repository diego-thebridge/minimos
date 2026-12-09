# Punto de entrada: python -m minimos run <capítulo>
#
# Ejemplos:
#   python -m minimos list
#   python -m minimos run 0
#   python -m minimos run 2 --quantum 4 --variacion 2 --semilla 7

import argparse

from minimos.demos import (
    chapter_00_machine,
    chapter_01_processes,
    chapter_02_scheduling,
    chapter_03_syscalls,
    chapter_04_paging,
    chapter_05_swapping,
    chapter_06_concurrency,
    chapter_07_files,
    chapter_08_shell,
)

CHAPTERS = {
    0: ("Qué es un sistema operativo: la máquina desnuda", chapter_00_machine.run_demo),
    1: ("Procesos y cambio de contexto", chapter_01_processes.run_demo),
    2: ("Planificación round-robin", chapter_02_scheduling.run_demo),
    3: ("Llamadas al sistema: fork, exec, exit y wait", chapter_03_syscalls.run_demo),
    4: ("Espacios de direcciones y paginación", chapter_04_paging.run_demo),
    5: ("Memoria virtual: fallos de página y reemplazo", chapter_05_swapping.run_demo),
    6: ("Concurrencia: cerrojos y condiciones de carrera", chapter_06_concurrency.run_demo),
    7: ("Sistema de ficheros", chapter_07_files.run_demo),
    8: ("La shell: todo junto", chapter_08_shell.run_demo),
}


def main(arguments=None):
    parser = argparse.ArgumentParser(prog="python -m minimos", description="Demos de MinimOS")
    subcommands = parser.add_subparsers(dest="command", required=True)

    subcommands.add_parser("list", help="lista los capítulos con demo")

    run_parser = subcommands.add_parser("run", help="ejecuta la demo de un capítulo")
    run_parser.add_argument("chapter", type=int, help="número de capítulo")
    run_parser.add_argument("--semilla", type=int, default=0, help="semilla para reproducir la ejecución")
    run_parser.add_argument("--quantum", type=int, default=None, help="instrucciones por turno")
    run_parser.add_argument("--variacion", type=int, default=0, help="variación aleatoria del reloj (± instrucciones)")
    run_parser.add_argument("--interactivo", action="store_true",
                            help="capítulo 8: la shell lee del teclado de verdad")

    options = parser.parse_args(arguments)

    if options.command == "list":
        for number, (title, _demo) in CHAPTERS.items():
            print(f"  {number}  {title}")
        return

    if options.chapter not in CHAPTERS:
        parser.error(f"no hay demo para el capítulo {options.chapter}; prueba 'python -m minimos list'")

    _title, demo = CHAPTERS[options.chapter]
    demo_options = {"seed": options.semilla, "jitter": options.variacion, "interactive": options.interactivo}
    if options.quantum is not None:
        demo_options["quantum"] = options.quantum
    demo(**demo_options)


if __name__ == "__main__":
    main()
