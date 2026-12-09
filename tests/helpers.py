# Utilidades compartidas por los tests.

from minimos.kernel import Kernel
from minimos.machine import CpuContext, Machine, REGISTER_COUNT
from minimos.programs.assembler import assemble
from minimos.trace import Trace


def run_on_bare_machine(source, timer_interval=1000, max_instructions=10_000):
    """Ejecuta un programa sin kernel y devuelve (máquina, lista de trampas).

    El manejador apunta cada trampa: si es de reloj sigue, si no, apaga.
    """
    machine = Machine(timer_interval=timer_interval)
    traps = []

    def handle_trap(trap):
        traps.append(trap)
        if trap.kind.name == "TIMER_INTERRUPT":
            machine.return_to_user()
        else:
            machine.halt()

    machine.write_physical(0, assemble(source))
    machine.write_context(CpuContext([0] * REGISTER_COUNT, 0))
    machine.set_trap_handler(handle_trap)
    machine.return_to_user()
    machine.run(max_instructions)
    return machine, traps


def make_kernel(quantum=5, seed=0, jitter=0, scheduler=None):
    trace = Trace()
    machine = Machine(seed=seed, timer_jitter=jitter, trace=trace)
    kernel = Kernel(machine, scheduler=scheduler, quantum=quantum)
    return machine, kernel, trace


def spawn_source(kernel, name, source, priority=0):
    return kernel.spawn(name, assemble(source), priority=priority)
