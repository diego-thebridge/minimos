# Capítulo 3 del libro: book/03-llamadas-al-sistema.md (sección "Ejecútalo").
#
# Un proceso "lanzador" hace fork. El hijo hace exec del programa "saluda",
# que escribe en la consola y termina con un código de salida. El padre,
# mientras tanto, duerme en wait hasta que el hijo termina, y luego imprime
# ese código. Enseñamos cada llamada al sistema con sus argumentos y su
# resultado, y el árbol de procesos en el momento en que hay dos.

from minimos.kernel import Kernel
from minimos.machine import Machine
from minimos.programs.assembler import assemble
from minimos.programs.greeter import GREETER_SOURCE, make_launcher_source
from minimos.trace import Trace
from minimos.viz.process_tree_view import format_process_tree
from minimos.viz.trace_view import describe_event

QUANTUM = 10
INTERESTING_EVENTS = {"syscall", "wakeup", "exit"}


def build_scenario(seed=0, quantum=QUANTUM, command="saluda MinimOS"):
    trace = Trace()
    machine = Machine(seed=seed, trace=trace)
    kernel = Kernel(machine, quantum=quantum)
    kernel.install_program("saluda", assemble(GREETER_SOURCE))
    kernel.spawn("lanzador", assemble(make_launcher_source(command)))
    return machine, kernel, trace


def run_demo(seed=0, quantum=QUANTUM, **_options):
    machine, kernel, trace = build_scenario(seed=seed, quantum=quantum)
    tree_snapshots = []

    def take_tree_snapshot(kernel, previous_process, next_process):
        if not tree_snapshots and len(kernel.process_table.live_processes()) >= 2:
            tree_snapshots.append(format_process_tree(kernel))

    kernel.context_switch_observers.append(take_tree_snapshot)

    print("Capítulo 3 — Llamadas al sistema\n")
    print("El lanzador hace fork; el hijo hace exec(\"saluda MinimOS\"); el padre espera con wait.\n")

    kernel.run()

    if tree_snapshots:
        print("Árbol de procesos justo después del fork:")
        print(tree_snapshots[0])
        print()

    print("Lo que ha pasado, en orden ([instrucción] quién → qué):")
    names = {}
    name_after_exec = {}
    for event in trace.events:
        details = dict(event.details)
        # El nombre de un proceso cambia con exec: lo vamos siguiendo.
        if event.kind == "spawn":
            names[details["pid"]] = details["name"]
        if event.kind == "exec":
            name_after_exec[details["pid"]] = details["name"]
        if event.source == "kernel" and event.kind in INTERESTING_EVENTS:
            if event.kind == "syscall" and details["name"] == "exit":
                continue  # Ya sale como "termina con código ...".
            print("  " + describe_event(event, names))
        if event.kind == "syscall" and details["name"] == "exec" and details["pid"] in name_after_exec:
            names[details["pid"]] = name_after_exec.pop(details["pid"])

    print("\nLo que se ve en la consola:")
    for line in kernel.console.output.splitlines():
        print(f"  │ {line}")
    print(f"\nEl padre imprimió con print_number: {[number for _pid, number in kernel.printed_numbers]}")
