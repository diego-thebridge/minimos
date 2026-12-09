# El escenario del ejercicio: los dos contadores de la demo del capítulo 1.

from minimos.machine import Machine
from minimos.programs.assembler import assemble
from minimos.programs.counter import make_counter_source
from minimos.trace import Trace

QUANTUM = 7
COUNT = 4


def run_scenario(kernel_class, observer=None):
    machine = Machine(trace=Trace())
    kernel = kernel_class(machine, quantum=QUANTUM)
    process_a = kernel.spawn("A", assemble(make_counter_source(1, COUNT)))
    process_b = kernel.spawn("B", assemble(make_counter_source(100, COUNT)))
    if observer is not None:
        kernel.context_switch_observers.append(observer)
    kernel.run(max_instructions=2000)
    return kernel, process_a, process_b
