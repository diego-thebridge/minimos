# Ejecuta el escenario con tu BrokenKernel y enseña qué pasa.
#   python -m exercises.cap01_rompelo_contexto.observar

from minimos.viz.process_view import format_process_table

from .escenario import run_scenario
from .roto import BrokenKernel


SWITCHES_TO_SHOW = 8
switches_shown = []


def show_switch(kernel, previous_process, next_process):
    # Con el kernel roto puede haber cientos de cambios: enseñamos los primeros.
    if len(switches_shown) >= SWITCHES_TO_SHOW:
        return
    switches_shown.append(next_process.name)
    print("─" * 78)
    print(f"Entra {next_process.name}. Así queda la tabla de procesos:")
    print(format_process_table(kernel))


def main():
    _kernel, process_a, process_b = run_scenario(BrokenKernel, observer=show_switch)
    print("─" * 78)
    print(f"A imprimió: {process_a.output}   (lo correcto sería [1, 2, 3, 4])")
    print(f"B imprimió: {process_b.output[:12]}{' ...' if len(process_b.output) > 12 else ''}"
          f"   (lo correcto sería [100, 101, 102, 103])")
    print(f"A terminó con código {process_a.exit_status}; B con {process_b.exit_status}"
          " (None = no terminó)")


if __name__ == "__main__":
    main()
