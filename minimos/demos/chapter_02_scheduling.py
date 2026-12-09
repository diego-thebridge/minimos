# Capítulo 2 del libro: book/02-planificacion.md (sección "Ejecútalo").
#
# Tres procesos que solo calculan, de duraciones distintas, compartiendo la
# CPU con el planificador round-robin. Al final dibujamos el diagrama de Gantt
# y el orden en que terminaron.
#
# Opciones:
#   --quantum N    instrucciones por turno (intervalo del reloj)
#   --variacion J  el reloj varía hasta ±J instrucciones en cada turno
#   --semilla S    semilla de esa variación; la misma semilla, el mismo Gantt

from minimos.kernel import Kernel
from minimos.machine import Machine
from minimos.programs.assembler import assemble
from minimos.programs.busy_loop import make_busy_loop_source
from minimos.trace import Trace
from minimos.viz.timeline_view import format_timeline

QUANTUM = 8

# (nombre, vueltas del bucle). Cada vuelta son 2 instrucciones.
WORKLOAD = [("largo", 30), ("corto", 6), ("medio", 15)]


def build_scenario(seed=0, quantum=QUANTUM, jitter=0, scheduler=None, workload=WORKLOAD):
    """Prepara máquina y kernel con la carga de trabajo. Lo usan demo y tests."""
    trace = Trace()
    machine = Machine(seed=seed, timer_jitter=jitter, trace=trace)
    kernel = Kernel(machine, scheduler=scheduler, quantum=quantum)
    for label_number, (name, iterations) in enumerate(workload, start=1):
        kernel.spawn(name, assemble(make_busy_loop_source(iterations, label_number)))
    return machine, kernel, trace


def finishing_order(kernel, trace):
    names = {process.pid: process.name for process in kernel.process_table.live_processes()}
    return [names[dict(event.details)["pid"]] for event in trace.events_of_kind("exit")]


def run_demo(seed=0, quantum=QUANTUM, jitter=0, **_options):
    machine, kernel, trace = build_scenario(seed=seed, quantum=quantum, jitter=jitter)

    print("Capítulo 2 — Planificación round-robin\n")
    print(f"quantum = {quantum} instrucciones, variación del reloj = ±{jitter}, semilla = {seed}\n")
    for name, iterations in WORKLOAD:
        print(f"  {name:<6} necesita {2 * iterations + 7} instrucciones")
    print()

    kernel.run()

    processes = kernel.process_table.live_processes()
    print(format_timeline(trace, processes, machine.instructions_executed))
    print(f"\nOrden en que terminaron: {', '.join(finishing_order(kernel, trace))}")
    print(f"Cambios de contexto: {len(trace.events_of_kind('dispatch'))}")
    print(f"Interrupciones de reloj: {machine.timer_interrupts}")

    print("\nMomento en que terminó cada uno (en instrucciones desde el arranque):")
    names = {process.pid: process.name for process in processes}
    for event in trace.events_of_kind("exit"):
        print(f"  {names[dict(event.details)['pid']]:<6} {event.instruction_count}")
