# Capítulo 4 del libro: book/04-paginacion.md (sección "Ejecútalo").
#
# Paramos la máquina a mitad de camino para mirar dentro de la tabla de
# páginas de un proceso: antes y después de pedir memoria con sbrk. Luego
# dejamos que otro proceso intente escribir en su propio código. Al final,
# una suma recursiva hace crecer la pila hasta que se desborda.

from minimos.kernel import Kernel
from minimos.machine import Machine
from minimos.programs.assembler import assemble
from minimos.programs.recursion import DEEP_ENOUGH, TOO_DEEP, make_recursive_sum_source
from minimos.programs.memory_demo import DATA_INSTRUCTIONS_UNTIL_STORE, DATA_SOURCE, VANDAL_SOURCE
from minimos.trace import Trace
from minimos.viz.page_table_view import format_page_table, format_translation

QUANTUM = 50


def build_scenario(seed=0, quantum=QUANTUM):
    trace = Trace()
    machine = Machine(seed=seed, trace=trace)
    kernel = Kernel(machine, quantum=quantum)
    data_process = kernel.spawn("datos", assemble(DATA_SOURCE))
    vandal_process = kernel.spawn("vándalo", assemble(VANDAL_SOURCE))
    return machine, kernel, trace, data_process, vandal_process


def run_demo(seed=0, quantum=QUANTUM, **_options):
    machine, kernel, trace, data_process, _vandal = build_scenario(seed=seed, quantum=quantum)
    page_size = machine.page_size

    print("Capítulo 4 — Espacios de direcciones y paginación\n")
    print("Recién cargado, «datos» tiene una página de código y una de datos:\n")
    print(format_page_table(data_process, page_size))

    kernel.schedule()  # Arranca el primer proceso...
    machine.run(max_instructions=DATA_INSTRUCTIONS_UNTIL_STORE)  # ...y paramos tras su STORE.

    print("\nDespués de sbrk(300) y de escribir al final del trozo nuevo:\n")
    print(format_page_table(data_process, page_size))
    print()
    last_word = 0x8100 + 298
    print(format_translation(data_process, last_word, page_size))

    machine.run()  # Que siga hasta el final.

    print("\nLo que pasó después:")
    names = {1: "datos", 2: "vándalo"}
    for event in trace.events_of_kind("exit"):
        details = dict(event.details)
        reason = f" — {details['reason']}" if details["reason"] else ""
        print(f"  [{event.instruction_count:>4}] {names[details['pid']]} termina con código {details['status']}{reason}")
    print(f"  «datos» imprimió: {[number for _pid, number in kernel.printed_numbers]}")

    print_stack_part(seed=seed, quantum=quantum)


def run_recursive_sum(n, seed=0, quantum=QUANTUM):
    """Ejecuta suma(n) en un proceso solo. Devuelve (kernel, trace, proceso)."""
    trace = Trace()
    machine = Machine(seed=seed, trace=trace)
    kernel = Kernel(machine, quantum=quantum)
    process = kernel.spawn(f"suma{n}", assemble(make_recursive_sum_source(n)))
    kernel.run()
    return kernel, trace, process


def print_stack_part(seed=0, quantum=QUANTUM):
    print("\nLa pila: una suma recursiva, suma(n) = n + suma(n - 1)")
    for n in (DEEP_ENOUGH, TOO_DEEP):
        kernel, trace, process = run_recursive_sum(n, seed=seed, quantum=quantum)
        print(f"\n  suma({n}):")
        for event in trace.events_of_kind("stack_grow"):
            details = dict(event.details)
            first_address = details["page"] * kernel.machine.page_size
            print(f"    [{event.instruction_count:>4}] la pila llega a la página {details['page']}"
                  f" (0x{first_address:04X}): el kernel le da el marco {details['frame']}")
        exit_event = trace.events_of_kind("exit")[-1]
        details = dict(exit_event.details)
        reason = f" — {details['reason']}" if details["reason"] else ""
        print(f"    [{exit_event.instruction_count:>4}] termina con código {details['status']}{reason}")
        printed = [number for _pid, number in kernel.printed_numbers]
        print(f"    imprimió: {printed}")
