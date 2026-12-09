# Capítulo 1 del libro: book/01-procesos.md (sección "Ejecútalo").
#
# Dos procesos cuentan a la vez: A imprime 1, 2, 3... y B imprime 100, 101...
# Solo hay una CPU, así que el kernel los alterna. En cada cambio de contexto
# enseñamos la tabla de procesos con los registros guardados de cada uno.

from minimos.kernel import Kernel
from minimos.machine import Machine
from minimos.programs.assembler import assemble
from minimos.programs.counter import make_counter_source
from minimos.trace import Trace
from minimos.viz.process_view import format_process_table
from minimos.viz.trace_view import describe_event

QUANTUM = 7


def run_demo(seed=0, quantum=QUANTUM, **_options):
    trace = Trace()
    machine = Machine(seed=seed, trace=trace)
    kernel = Kernel(machine, quantum=quantum)
    kernel.spawn("A", assemble(make_counter_source(1, 4)))
    kernel.spawn("B", assemble(make_counter_source(100, 4)))

    print("Capítulo 1 — Procesos y cambio de contexto\n")
    print(f"Dos procesos, una CPU. El reloj interrumpe cada {quantum} instrucciones.\n")

    def show_switch(kernel, previous_process, next_process):
        print("─" * 78)
        if previous_process is None:
            print(f"Primer arranque: entra {next_process.name}.")
        else:
            print(f"Cambio de contexto: sale {previous_process.name}, entra {next_process.name}.")
        print(format_process_table(kernel))

    kernel.context_switch_observers.append(show_switch)
    kernel.run()

    print("─" * 78)
    print("\nTraza completa:")
    names = {process.pid: process.name for process in kernel.process_table.live_processes()}
    for event in trace.events:
        print("  " + describe_event(event, names))

    print("\nLo que imprimió cada proceso:")
    for process in kernel.process_table.live_processes():
        print(f"  {process.name}: {process.output}")
