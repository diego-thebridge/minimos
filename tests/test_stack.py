from minimos.demos.chapter_04_paging import run_recursive_sum
from minimos.kernel import Kernel
from minimos.kernel.loader import STACK_LIMIT, STACK_TOP
from minimos.kernel.paging import evict_page
from minimos.kernel.swap import SwapArea
from minimos.machine import CpuContext, Machine, REGISTER_COUNT, TrapKind
from minimos.programs.assembler import assemble
from minimos.programs.recursion import DEEP_ENOUGH, TOO_DEEP
from minimos.trace import Trace

from .helpers import make_kernel, spawn_source

EXIT = """
        LOADI r0, 0
        LOADI r1, 0
        SYSCALL
"""


def run_bare_with_stack(source, stack_pointer=0x400):
    """Máquina sin kernel ni MMU, con el sp en `stack_pointer`."""
    machine = Machine(timer_interval=1000)
    traps = []

    def handle_trap(trap):
        traps.append(trap)
        machine.halt()

    machine.write_physical(0, assemble(source))
    machine.write_context(CpuContext([0] * REGISTER_COUNT, 0, stack_pointer))
    machine.set_trap_handler(handle_trap)
    machine.return_to_user()
    machine.run(1000)
    return machine, traps


def test_push_and_pop_use_the_stack_pointer():
    machine, _traps = run_bare_with_stack("""
        LOADI r1, 7
        LOADI r2, 9
        PUSH r1
        PUSH r2
        POP r3                 ; el último en entrar sale primero
        POP r0
        HALT
    """)
    _mode, context = machine.observe_cpu()
    assert context.registers[3] == 9
    assert context.registers[0] == 7
    assert context.stack_pointer == 0x400
    assert machine.read_physical(0x3FC, 4) == bytes([0, 9, 0, 7])


def test_call_saves_the_return_address_and_ret_comes_back():
    machine, _traps = run_bare_with_stack("""
        CALL doble             ; en 0: vuelve a 4
        HALT
    doble:
        LOADI r1, 21
        ADD r1, r1
        RET
    """)
    _mode, context = machine.observe_cpu()
    assert context.registers[1] == 42
    assert context.program_counter == 4  # el HALT, que es donde paró
    assert machine.read_physical(0x3FE, 2) == bytes([0, 4])


def test_a_faulting_push_leaves_the_stack_pointer_untouched():
    machine, traps = run_bare_with_stack("PUSH r1", stack_pointer=0)  # 0xFFFE: fuera de la RAM
    _mode, context = machine.observe_cpu()
    assert traps[0].kind == TrapKind.PAGE_FAULT
    assert context.stack_pointer == 0
    assert context.program_counter == 0


def test_new_processes_start_with_an_empty_stack_and_no_stack_pages():
    _machine, kernel, _trace = make_kernel()
    process = spawn_source(kernel, "p", EXIT)
    assert process.saved_context.stack_pointer == STACK_TOP
    stack_pages = range(STACK_LIMIT // 256, STACK_TOP // 256)
    assert all(process.page_table[page] is None for page in stack_pages)


def test_recursion_grows_the_stack_page_by_page():
    kernel, trace, process = run_recursive_sum(DEEP_ENOUGH)
    assert kernel.printed_numbers == [(process.pid, DEEP_ENOUGH * (DEEP_ENOUGH + 1) // 2)]
    grown = [dict(event.details)["page"] for event in trace.events_of_kind("stack_grow")]
    assert grown == [0xEF, 0xEE]


def test_too_much_recursion_is_a_stack_overflow():
    kernel, trace, process = run_recursive_sum(TOO_DEEP)
    assert kernel.printed_numbers == []
    assert process.exit_status == -1
    grown = [dict(event.details)["page"] for event in trace.events_of_kind("stack_grow")]
    assert grown == [0xEF, 0xEE, 0xED, 0xEC]
    reason = dict(trace.events_of_kind("exit")[-1].details)["reason"]
    assert str(STACK_LIMIT - 2) in reason


def test_heap_stops_where_the_stack_begins():
    from minimos.kernel.syscalls_memory import HEAP_LIMIT
    assert HEAP_LIMIT == STACK_LIMIT


def test_fork_gives_the_child_its_own_copy_of_the_stack():
    _machine, kernel, _trace = make_kernel()
    process = spawn_source(kernel, "p", """
        LOADI r1, 5
        PUSH r1                ; los dos tendrán un 5 en la pila
        LOADI r0, 3            ; fork()
        SYSCALL
        JZ r0, hijo
        LOADI r0, 4            ; el padre espera al hijo
        SYSCALL
        POP r1                 ; y saca SU 5, que el hijo no tocó
        LOADI r0, 1
        SYSCALL
        JMP fin
    hijo:
        POP r1                 ; el hijo cambia lo que hay en SU pila
        LOADI r1, 99
        PUSH r1
        POP r1
        LOADI r0, 1
        SYSCALL
    fin:
    """ + EXIT)
    kernel.run()
    printed = [number for _pid, number in kernel.printed_numbers]
    assert printed == [99, 5]
    assert process.exit_status == 0


def test_exec_starts_the_new_program_with_an_empty_stack():
    _machine, kernel, _trace = make_kernel()
    kernel.install_program("hoja", assemble("""
        POP r1                 ; pila vacía: 0xF000 no es de la pila
    """ + EXIT))
    process = spawn_source(kernel, "p", """
        PUSH r1
        LOADI r0, 5            ; exec("hoja")
        LOADI r1, nombre
        SYSCALL
    nombre:
        .string "hoja"
    """)
    kernel.run()
    # El POP lee 0xF000, que no es de la pila: muere. Si exec hubiera dejado
    # la pila vieja, el POP habría funcionado.
    assert process.exit_status == -1


def test_a_stack_page_sent_to_swap_comes_back(tmp_path):
    trace = Trace()
    machine = Machine(ram_size=8 * Machine.page_size, disk_path=tmp_path / "disco.img", trace=trace)
    kernel = Kernel(machine, quantum=10, swap=SwapArea(machine.disk))
    process = kernel.spawn("p", assemble("""
        LOADI r1, 77
        PUSH r1
        LOADI r0, 9            ; yield(): aquí el test expulsa la pila
        SYSCALL
        POP r1
        LOADI r0, 1
        SYSCALL
    """ + EXIT))
    name, original_yield = kernel.syscall_table[9]
    evicted = []

    def yield_and_evict_stack(kernel, process, *arguments):
        evict_page(kernel, process, 0xEF)
        evicted.append(process.page_table[0xEF].present)
        return original_yield(kernel, process, *arguments)

    kernel.syscall_table[9] = (name, yield_and_evict_stack)
    kernel.run()
    assert evicted == [False]
    assert kernel.printed_numbers == [(process.pid, 77)]
