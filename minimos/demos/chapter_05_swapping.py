# Capítulo 5 del libro: book/05-memoria-virtual.md (sección "Ejecútalo").
#
# Dos partes:
#   1. El simulador de reemplazo: FIFO sobre una lista de accesos, y la
#      anomalía de Belady (más marcos, más fallos).
#   2. Memoria virtual de verdad: una máquina con solo 8 marcos de RAM y dos
#      procesos que entre los dos quieren 12 páginas. Las que no caben van
#      y vienen del disco.

import tempfile
from pathlib import Path

from minimos.kernel import Kernel
from minimos.kernel.replacement import FifoPolicy, count_faults, simulate
from minimos.kernel.swap import SwapArea
from minimos.machine import Machine
from minimos.programs.assembler import assemble
from minimos.programs.swap_demo import BELADY_REFERENCES, OSTEP_REFERENCES, WALKER_SOURCE
from minimos.trace import Trace
from minimos.viz.page_table_view import format_page_table
from minimos.viz.replacement_view import format_simulation
from minimos.viz.trace_view import describe_event

QUANTUM = 10
FRAME_COUNT = 8
PAUSE_AT = 30  # Instrucciones antes de mirar la tabla de páginas.


def build_scenario(disk_path, seed=0, quantum=QUANTUM, policy=None, jitter=0):
    trace = Trace()
    machine = Machine(ram_size=FRAME_COUNT * Machine.page_size, seed=seed, timer_jitter=jitter,
                      disk_path=disk_path, trace=trace)
    kernel = Kernel(machine, quantum=quantum, swap=SwapArea(machine.disk), replacement_policy=policy)
    first = kernel.spawn("recorre", assemble(WALKER_SOURCE))
    second = kernel.spawn("recorre", assemble(WALKER_SOURCE))
    return machine, kernel, trace, first, second


def run_simulator_part():
    print("1. El simulador: FIFO con 3 marcos\n")
    steps = simulate(FifoPolicy(), OSTEP_REFERENCES, 3)
    print(format_simulation(steps, 3))
    print(f"\n  {count_faults(steps)} fallos en {len(steps)} accesos.\n")

    print("   La anomalía de Belady: la misma lista, con 3 y con 4 marcos\n")
    for frame_count in (3, 4):
        steps = simulate(FifoPolicy(), BELADY_REFERENCES, frame_count)
        print(format_simulation(steps, frame_count))
        print(f"\n  Con {frame_count} marcos: {count_faults(steps)} fallos.\n")


def run_kernel_part(disk_path, seed=0, quantum=QUANTUM, jitter=0):
    machine, kernel, trace, first, second = build_scenario(disk_path, seed=seed, quantum=quantum, jitter=jitter)
    print(f"2. Memoria virtual de verdad: {FRAME_COUNT} marcos de RAM, dos procesos de 6 páginas cada uno\n")
    kernel.schedule()
    machine.run(max_instructions=PAUSE_AT)
    print(f"Así está el primer proceso tras {PAUSE_AT} instrucciones:\n")
    print(format_page_table(first, machine.page_size))
    print("\nTodo lo que el kernel mete y saca de la RAM, de principio a fin:\n")
    machine.run()

    names = {first.pid: "recorre", second.pid: "recorre"}
    for event in trace.events:
        if event.kind in ("swap_out", "swap_in", "print", "exit"):
            print("  " + describe_event(event, names))

    outs = trace.events_of_kind("swap_out")
    written = sum(1 for event in outs if dict(event.details)["written"])
    print(f"\n  Páginas echadas al disco: {len(outs)} (copiadas: {written}, "
          f"ahorradas gracias a la marca «escrita»: {len(outs) - written})")
    print(f"  Páginas traídas del disco: {len(trace.events_of_kind('swap_in'))}")
    print(f"  Los dos imprimieron: {[number for _pid, number in kernel.printed_numbers]} (tiene que ser 10)")
    return machine, kernel, trace


def run_demo(seed=0, quantum=QUANTUM, jitter=0, **_options):
    print("Capítulo 5 — Memoria virtual: fallos de página y reemplazo\n")
    run_simulator_part()
    with tempfile.TemporaryDirectory() as folder:
        run_kernel_part(Path(folder) / "disco.img", seed=seed, quantum=quantum, jitter=jitter)
