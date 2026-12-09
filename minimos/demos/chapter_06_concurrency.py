# Capítulo 6 del libro: book/06-concurrencia.md (sección "Ejecútalo").
#
# El mismo programa (padre e hijo suman 1 a un contador compartido) con tres
# formas de proteger la sección crítica, y con varias semillas para el reloj.
# Sin cerrojo, el resultado cambia según la semilla: es una carrera.

from minimos.kernel import Kernel
from minimos.machine import Machine
from minimos.programs.assembler import assemble
from minimos.programs.shared_counter import (
    ITERATIONS,
    NO_LOCK,
    NO_UNLOCK,
    SPIN_LOCK,
    SPIN_YIELD_LOCK,
    UNLOCK,
    make_counter_source,
)
from minimos.trace import Trace

QUANTUM = 50
JITTER = 4
SEEDS = range(5)

VARIANTS = [
    ("sin cerrojo", NO_LOCK, NO_UNLOCK),
    ("cerrojo que gira (SWAP)", SPIN_LOCK, UNLOCK),
    ("cerrojo que gira y cede (SWAP + yield)", SPIN_YIELD_LOCK, UNLOCK),
]


def run_counter(source, seed=0, quantum=QUANTUM, jitter=JITTER):
    """Ejecuta el contador y devuelve (número impreso, instrucciones, kernel)."""
    trace = Trace()
    machine = Machine(seed=seed, timer_jitter=jitter, trace=trace)
    kernel = Kernel(machine, quantum=quantum)
    kernel.spawn("contador", assemble(source))
    kernel.run(max_instructions=200_000)
    printed = [number for _pid, number in kernel.printed_numbers]
    return (printed[0] if printed else None), machine.instructions_executed, kernel


def run_demo(seed=0, quantum=QUANTUM, jitter=0, **_options):
    jitter = jitter or JITTER  # Sin variación no hay carrera que ver: usamos ±4 por defecto.
    print("Capítulo 6 — Concurrencia: cerrojos y condiciones de carrera\n")
    print(f"Padre e hijo suman 1 a un contador compartido, {ITERATIONS} veces cada uno.")
    print(f"El resultado correcto es {2 * ITERATIONS}. Cada columna es una semilla distinta")
    print(f"para el reloj (quantum {quantum}, variación ±{jitter}).\n")

    seeds = [seed + offset for offset in SEEDS]
    header = "  " + f"{'':<40}" + "".join(f"{'semilla ' + str(s):>12}" for s in seeds)
    print(header)
    for title, acquire, release in VARIANTS:
        source = make_counter_source(acquire, release)
        results = [run_counter(source, seed=s, quantum=quantum, jitter=jitter) for s in seeds]
        print("  " + f"{title:<40}" + "".join(f"{printed:>12}" for printed, _count, _k in results))
        print("  " + f"{'  instrucciones ejecutadas':<40}" + "".join(f"{count:>12}" for _p, count, _k in results))
        print()
