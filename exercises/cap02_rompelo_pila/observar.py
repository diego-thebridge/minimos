# Ejecuta los escenarios con tu StackScheduler.
#   python -m exercises.cap02_rompelo_pila.observar

from minimos.viz.timeline_view import format_timeline

from .escenarios import run_demo_workload, run_starvation
from .stack_scheduler import StackScheduler


def main():
    machine, kernel, trace, order = run_demo_workload(StackScheduler())
    print("Escenario 1: la carga de la demo del capítulo 2, con una pila\n")
    print(format_timeline(trace, kernel.process_table.live_processes(), machine.instructions_executed))
    print(f"\nOrden en que terminaron: {', '.join(order)}\n")

    machine, victim = run_starvation(StackScheduler())
    print("Escenario 2: un proceso que no termina nunca y una víctima\n")
    print(f"Instrucciones ejecutadas: {machine.instructions_executed}")
    print(f"Interrupciones de reloj: {machine.timer_interrupts}")
    print(f"La víctima imprimió: {victim.output}")


if __name__ == "__main__":
    main()
