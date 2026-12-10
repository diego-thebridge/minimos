from minimos.demos.chapter_06_concurrency import run_counter
from minimos.kernel.paging import resident_pages
from minimos.machine import CpuContext, Machine, PageTableEntry, TrapKind
from minimos.programs.assembler import assemble
from minimos.programs.shared_counter import SPIN_LOCK, SPIN_YIELD_LOCK, UNLOCK, make_counter_source

from .helpers import make_kernel, run_on_bare_machine, spawn_source


def test_swap_exchanges_register_and_memory():
    machine, _traps = run_on_bare_machine("""
        LOADI r1, 0x100
        LOADI r2, 7
        STORE r2, [r1]         ; memoria[0x100] = 7
        LOADI r0, 1
        SWAP r0, [r1]          ; r0 = 7, memoria[0x100] = 1
        HALT
    """)
    context = machine.read_context()
    assert context.registers[0] == 7
    assert machine.read_physical(0x100, 2) == bytes([0, 1])


def test_swap_on_read_only_page_faults_without_changing_anything():
    machine = Machine()
    traps = []

    def handle_trap(trap):
        traps.append(trap)
        machine.halt()

    machine.write_physical(0, assemble("LOADI r0, 5\nLOADI r1, 0\nSWAP r0, [r1]"))
    table = [None] * Machine.virtual_page_count
    table[0] = PageTableEntry(0, writable=False)
    machine.set_page_table(table)
    machine.write_context(CpuContext([0, 0, 0, 0], 0))
    machine.set_trap_handler(handle_trap)
    machine.return_to_user()
    machine.run(100)
    assert traps[0].kind == TrapKind.PAGE_FAULT
    assert machine.read_context().registers[0] == 5


def test_shared_page_is_shared_after_fork_and_freed_at_the_end():
    _machine, kernel, _trace = make_kernel()
    free_at_start = kernel.frame_allocator.free_frame_count()
    spawn_source(kernel, "p", """
        LOADI r0, 8            ; shared_page()
        SYSCALL
        LOADI r0, 3            ; fork()
        SYSCALL
        JZ r0, hijo
        LOADI r0, 4            ; el padre espera...
        SYSCALL
        LOADI r3, 0xF000
        LOAD r1, [r3]          ; ...y lee lo que escribió el hijo
        LOADI r0, 1
        SYSCALL
        LOADI r0, 0
        SYSCALL
    hijo:
        LOADI r3, 0xF000
        LOADI r2, 42
        STORE r2, [r3]
        LOADI r0, 0
        LOADI r1, 0
        SYSCALL
    """)
    loaded = kernel.frame_allocator.free_frame_count()
    kernel.run()
    assert kernel.printed_numbers == [(1, 42)]
    assert kernel.shared_frame is None
    assert kernel.frame_allocator.free_frame_count() == free_at_start
    assert loaded < free_at_start


def test_shared_page_never_goes_to_disk():
    _machine, kernel, _trace = make_kernel()
    process = spawn_source(kernel, "p", "LOADI r0, 0\nSYSCALL")
    from minimos.kernel.shared_memory import map_shared_page
    map_shared_page(kernel, process)
    assert kernel.shared_frame not in resident_pages(kernel)


def test_without_lock_the_counter_loses_updates():
    source = make_counter_source()
    results = [run_counter(source, seed=seed)[0] for seed in range(3)]
    assert all(printed < 400 for printed in results)


def test_spin_locks_protect_the_counter():
    for acquire in (SPIN_LOCK, SPIN_YIELD_LOCK):
        source = make_counter_source(acquire, UNLOCK)
        assert [run_counter(source, seed=seed)[0] for seed in range(3)] == [400, 400, 400]


def test_yield_wastes_fewer_instructions_than_spinning():
    spin = run_counter(make_counter_source(SPIN_LOCK, UNLOCK), seed=0)[1]
    polite = run_counter(make_counter_source(SPIN_YIELD_LOCK, UNLOCK), seed=0)[1]
    assert polite < spin
