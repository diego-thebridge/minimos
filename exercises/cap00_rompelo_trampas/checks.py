# Comprobaciones del ejercicio. Reciben el módulo con tu solución.

from minimos.machine import CpuContext, Machine, PageTableEntry, REGISTER_COUNT, TrapKind
from minimos.programs.assembler import assemble
from tests.helpers import run_on_bare_machine


def first_trap_that_is_not_the_clock(traps):
    for trap in traps:
        if trap.kind != TrapKind.TIMER_INTERRUPT:
            return trap
    return None


def run_with_only_page_zero(source):
    machine = Machine()
    traps = []

    def handle_trap(trap):
        traps.append(trap)
        machine.halt()

    machine.write_physical(0, assemble(source))
    page_table = [None] * machine.virtual_page_count
    page_table[0] = PageTableEntry(0)
    machine.set_page_table(page_table)
    machine.write_context(CpuContext([0] * REGISTER_COUNT, 0))
    machine.set_trap_handler(handle_trap)
    machine.return_to_user()
    machine.run(1000)
    return traps


def check_system_call(solution):
    _machine, traps = run_on_bare_machine(solution.SYSTEM_CALL_SOURCE, max_instructions=1000)
    trap = first_trap_that_is_not_the_clock(traps)
    assert trap is not None, "tu programa no provocó ninguna trampa"
    assert trap.kind == TrapKind.SYSTEM_CALL, f"saltó {trap.kind.value}, no una llamada al sistema"


def check_garbage(solution):
    _machine, traps = run_on_bare_machine(solution.GARBAGE_SOURCE, max_instructions=1000)
    trap = first_trap_that_is_not_the_clock(traps)
    assert trap is not None, "tu programa no provocó ninguna trampa"
    assert trap.kind == TrapKind.ILLEGAL_INSTRUCTION, f"saltó {trap.kind.value}, no una instrucción ilegal"
    assert "opcode desconocido" in trap.detail, "la trampa saltó, pero por HALT; aquí buscamos basura"
    assert solution.PC_DE_LA_TRAMPA_DE_BASURA == trap.program_counter, (
        f"la trampa saltó en pc={trap.program_counter}; repasa tu cuenta de bytes"
    )


def check_page_fault(solution):
    traps = run_with_only_page_zero(solution.PAGE_FAULT_SOURCE)
    trap = first_trap_that_is_not_the_clock(traps)
    assert trap is not None, "tu programa no provocó ninguna trampa"
    assert trap.kind == TrapKind.PAGE_FAULT, f"saltó {trap.kind.value}, no un fallo de página"
