# Comprobaciones del ejercicio. Reciben el módulo con tus cerrojos.

from minimos.kernel import Kernel
from minimos.machine import Machine
from minimos.programs.assembler import assemble
from minimos.programs.shared_counter import ITERATIONS, make_counter_source
from minimos.trace import Trace

# El contador del capítulo usa r1 para contar vueltas, y las llamadas reciben
# el número de cerrojo en r1: lo guardamos en 0x8082 mientras tanto.
SLEEP_LOCK = """
        LOADI r3, 0x8082
        STORE r1, [r3]
        LOADI r0, 10           ; lock_acquire(0)
        LOADI r1, 0
        SYSCALL
        LOADI r3, 0x8082
        LOAD r1, [r3]
"""

SLEEP_UNLOCK = """
        LOADI r3, 0x8082
        STORE r1, [r3]
        LOADI r0, 11           ; lock_release(0)
        LOADI r1, 0
        SYSCALL
        LOADI r3, 0x8082
        LOAD r1, [r3]
"""


def run(solution, seed, source=None):
    trace = Trace()
    machine = Machine(seed=seed, timer_jitter=4, trace=trace)
    kernel = Kernel(machine, quantum=10)
    kernel.syscall_table[solution.LOCK_ACQUIRE_NUMBER] = ("lock_acquire", solution.sys_lock_acquire)
    kernel.syscall_table[solution.LOCK_RELEASE_NUMBER] = ("lock_release", solution.sys_lock_release)
    kernel.spawn("contador", assemble(source or make_counter_source(SLEEP_LOCK, SLEEP_UNLOCK)))
    kernel.run(max_instructions=200_000)
    return kernel, trace


def check_counter_is_correct(solution):
    for seed in range(5):
        kernel, _trace = run(solution, seed)
        printed = [number for _pid, number in kernel.printed_numbers]
        assert printed == [2 * ITERATIONS], f"con la semilla {seed} el contador acaba en {printed}"


def check_waiters_sleep(solution):
    _kernel, trace = run(solution, seed=0)
    channels = [dict(event.details)["channel"] for event in trace.events_of_kind("sleep")]
    assert "('lock', 0)" in channels, "cuando el cerrojo está cogido, quien lo pide tiene que dormirse"


def check_release_of_someone_else_lock(solution):
    kernel, _trace = run(solution, seed=0, source="""
        LOADI r0, 11           ; lock_release(3) sin haberlo cogido
        LOADI r1, 3
        SYSCALL
        MOV r1, r0
        LOADI r0, 1
        SYSCALL
        LOADI r0, 0
        LOADI r1, 0
        SYSCALL
    """)
    assert kernel.printed_numbers == [(1, 0xFFFF)], "soltar un cerrojo que no es tuyo devuelve -1"
