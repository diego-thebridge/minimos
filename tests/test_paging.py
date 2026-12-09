from minimos.demos.chapter_04_paging import build_scenario
from minimos.kernel.loader import HEAP_START, VARIABLES_ADDRESS
from minimos.kernel.syscalls_memory import HEAP_LIMIT
from minimos.kernel.user_memory import BadUserAddress, copy_to_user

from .helpers import make_kernel, spawn_source

EXIT = """
        LOADI r0, 0
        LOADI r1, 0
        SYSCALL
"""


def sbrk_and_report(amount):
    return f"""
        LOADI r0, 7            ; sbrk(amount)
        LOADI r1, {amount}
        SYSCALL
        MOV r1, r0
        LOADI r0, 1            ; print_number(lo que devolvió sbrk)
        SYSCALL
    """ + EXIT


def test_code_pages_are_read_only_and_data_page_is_writable():
    _machine, kernel, _trace = make_kernel()
    process = spawn_source(kernel, "p", EXIT)
    code_entry = process.page_table[0]
    data_entry = process.page_table[VARIABLES_ADDRESS // 256]
    assert code_entry.writable is False
    assert data_entry.writable is True


def test_writing_to_code_kills_the_process():
    _machine, kernel, trace, _data, vandal = build_scenario()
    kernel.run()
    exits = {dict(e.details)["pid"]: dict(e.details)["status"] for e in trace.events_of_kind("exit")}
    assert exits[vandal.pid] == -1


def test_demo_data_program_prints_what_it_stored_in_the_heap():
    _machine, kernel, _trace, data, _vandal = build_scenario()
    kernel.run()
    assert (data.pid, 1234) in kernel.printed_numbers


def test_sbrk_returns_the_old_break_and_maps_new_pages():
    _machine, kernel, _trace = make_kernel()
    process = spawn_source(kernel, "p", sbrk_and_report(300))
    kernel.run()
    assert kernel.printed_numbers == [(process.pid, HEAP_START)]


def test_sbrk_maps_exactly_the_pages_it_needs():
    _machine, kernel, _trace = make_kernel()
    process = spawn_source(kernel, "p", """
        LOADI r0, 7
        LOADI r1, 300
        SYSCALL
        LOADI r0, 4            ; wait(): no tiene hijos, así que sigue
        SYSCALL
    """ + EXIT)
    pages_before = [n for n, entry in enumerate(process.page_table) if entry is not None]
    machine = kernel.machine
    kernel.schedule()
    machine.run(max_instructions=3)
    pages_after = [n for n, entry in enumerate(process.page_table) if entry is not None]
    # 0x8100 + 300 = 0x822C: hacen falta las páginas 0x81 y 0x82.
    assert sorted(set(pages_after) - set(pages_before)) == [0x81, 0x82]
    assert process.break_address == HEAP_START + 300


def test_sbrk_beyond_the_limit_returns_minus_one():
    _machine, kernel, _trace = make_kernel()
    too_much = HEAP_LIMIT - HEAP_START + 1
    process = spawn_source(kernel, "p", sbrk_and_report(too_much))
    kernel.run()
    assert kernel.printed_numbers == [(process.pid, 0xFFFF)]
    assert process.break_address == HEAP_START


def test_sbrk_frees_its_pages_when_the_process_exits():
    _machine, kernel, _trace = make_kernel()
    free_before = kernel.frame_allocator.free_frame_count()
    spawn_source(kernel, "p", sbrk_and_report(1000))
    kernel.run()
    assert kernel.frame_allocator.free_frame_count() == free_before


def test_fork_copies_permissions_and_heap():
    _machine, kernel, _trace = make_kernel()
    spawn_source(kernel, "padre", f"""
        LOADI r0, 7            ; sbrk(10)
        LOADI r1, 10
        SYSCALL
        MOV r3, r0
        LOADI r2, 77
        STORE r2, [r3]         ; guarda 77 en el heap
        LOADI r0, 3            ; fork()
        SYSCALL
        JZ r0, hijo
        LOADI r0, 4
        SYSCALL
    """ + EXIT + f"""
    hijo:
        LOADI r3, {HEAP_START}
        LOAD r1, [r3]          ; el hijo ve el 77 en su copia del heap
        LOADI r0, 1
        SYSCALL
        LOADI r3, 0
        STORE r1, [r3]         ; y su código también es de solo lectura
    """ + EXIT)
    kernel.run()
    assert kernel.printed_numbers == [(2, 77)]
    exits = {dict(e.details)["pid"]: dict(e.details)["status"] for e in _trace.events_of_kind("exit")}
    assert exits[2] == -1
    assert exits[1] == 0


def test_kernel_refuses_to_copy_into_read_only_pages():
    machine, kernel, _trace = make_kernel()
    process = spawn_source(kernel, "p", EXIT)
    try:
        copy_to_user(machine, process, 0, b"hola")
    except BadUserAddress:
        pass
    else:
        raise AssertionError("copy_to_user escribió en una página de código")
