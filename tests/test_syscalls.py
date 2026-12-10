from minimos.demos.chapter_03_syscalls import build_scenario
from minimos.kernel import ProcessState
from minimos.kernel.loader import VARIABLES_ADDRESS
from minimos.kernel.process import MAX_PROCESSES
from minimos.programs.assembler import assemble

from .helpers import make_kernel, spawn_source

FORK_AND_REPORT = """
    LOADI r0, 3            ; fork()
    SYSCALL
    MOV r1, r0
    LOADI r0, 1            ; print_number(lo que devolvió fork)
    SYSCALL
    LOADI r0, 0
    LOADI r1, 0
    SYSCALL
"""


def test_fork_returns_zero_to_child_and_pid_to_parent():
    _machine, kernel, _trace = make_kernel()
    parent = spawn_source(kernel, "padre", FORK_AND_REPORT)
    kernel.run()
    printed = dict((pid, number) for pid, number in kernel.printed_numbers)
    assert printed[parent.pid] == 2
    assert printed[2] == 0


def test_fork_copies_memory_instead_of_sharing_it():
    _machine, kernel, _trace = make_kernel()
    spawn_source(kernel, "padre", f"""
        LOADI r0, 3            ; fork()
        SYSCALL
        JZ r0, hijo
        LOADI r0, 4            ; padre: wait()
        SYSCALL
        LOADI r3, {VARIABLES_ADDRESS}
        LOAD r1, [r3]          ; el padre lee su variable
        LOADI r0, 1
        SYSCALL
        LOADI r0, 0
        SYSCALL
    hijo:
        LOADI r3, {VARIABLES_ADDRESS}
        LOADI r2, 99
        STORE r2, [r3]         ; el hijo escribe en SU copia
        LOADI r0, 0
        SYSCALL
    """)
    kernel.run()
    assert kernel.printed_numbers == [(1, 0)]


def test_wait_returns_child_pid_and_exit_status_and_frees_the_slot():
    _machine, kernel, trace = build_scenario()
    kernel.run()
    assert kernel.printed_numbers == [(1, len("MinimOS"))]
    wait_results = [dict(event.details)["result"] for event in trace.events_of_kind("syscall")
                    if dict(event.details)["name"] == "wait"]
    assert wait_results == [None, 2]  # Primero duerme; al repetir, recoge al hijo 2.
    assert kernel.process_table.find(2) is None


def test_parent_sleeps_while_waiting():
    _machine, kernel, trace = build_scenario()
    kernel.run()
    assert [dict(event.details)["pid"] for event in trace.events_of_kind("sleep")] == [1]
    assert [dict(event.details)["pid"] for event in trace.events_of_kind("wakeup")] == [1]


def test_wait_without_children_returns_minus_one():
    _machine, kernel, _trace = make_kernel()
    spawn_source(kernel, "solo", """
        LOADI r0, 4
        SYSCALL
        MOV r1, r0
        LOADI r0, 1
        SYSCALL
        LOADI r0, 0
        SYSCALL
    """)
    kernel.run()
    assert kernel.printed_numbers == [(1, 0xFFFF)]


def test_exec_runs_the_new_program_with_arguments():
    _machine, kernel, _trace = build_scenario(command="saluda a todo el mundo")
    kernel.run()
    assert kernel.console.output == "hola, a todo el mundo\n"
    assert kernel.printed_numbers == [(1, len("a todo el mundo"))]


def test_exec_of_unknown_program_fails_and_process_continues():
    _machine, kernel, _trace = build_scenario(command="noexiste")
    kernel.run()
    assert kernel.console.output == ""
    assert kernel.printed_numbers == [(1, 1)]  # El hijo hizo exit(1) tras el fallo.


def test_write_with_bad_address_returns_error():
    _machine, kernel, _trace = make_kernel()
    process = spawn_source(kernel, "torpe", """
        LOADI r0, 6
        LOADI r1, 1
        LOADI r2, 0x4000       ; dirección que no es suya
        LOADI r3, 5
        SYSCALL
        MOV r1, r0
        LOADI r0, 1
        SYSCALL
        LOADI r0, 0
        LOADI r1, 0
        SYSCALL
    """)
    kernel.run()
    assert kernel.printed_numbers == [(process.pid, 0xFFFF)]
    assert process.exit_status == 0, "un error en una llamada no mata al proceso"


def test_orphans_keep_running():
    _machine, kernel, _trace = make_kernel(quantum=3)
    spawn_source(kernel, "padre", """
        LOADI r0, 3
        SYSCALL
        JZ r0, hijo
        LOADI r0, 0            ; el padre termina enseguida
        SYSCALL
    hijo:
        LOADI r2, 20
    bucle:
        ADDI r2, -1
        JNZ r2, bucle
        LOADI r0, 1
        LOADI r1, 5
        SYSCALL
        LOADI r0, 0
        SYSCALL
    """)
    kernel.run()
    child = kernel.process_table.find(2)
    assert child.parent_pid is None
    assert child.state == ProcessState.ZOMBIE
    assert kernel.printed_numbers == [(2, 5)]


def test_fork_fails_when_process_table_is_full():
    _machine, kernel, _trace = make_kernel()
    for number in range(MAX_PROCESSES - 1):
        spawn_source(kernel, f"relleno{number}", "LOADI r0, 0\nSYSCALL")
    spawn_source(kernel, "padre", FORK_AND_REPORT)
    kernel.run()
    assert kernel.printed_numbers == [(MAX_PROCESSES, 0xFFFF)]


def test_each_kernel_has_its_own_syscall_table():
    _machine, kernel, _trace = make_kernel()
    kernel.syscall_table[42] = ("cuarenta_y_dos", lambda kernel, process, a, b, c: 4242)
    spawn_source(kernel, "p", """
        LOADI r0, 42
        SYSCALL
        MOV r1, r0
        LOADI r0, 1
        SYSCALL
        LOADI r0, 0
        SYSCALL
    """)
    kernel.run()
    assert kernel.printed_numbers == [(1, 4242)]
    _machine, other_kernel, _trace = make_kernel()
    assert 42 not in other_kernel.syscall_table


def test_string_directive_adds_terminating_zero():
    assert assemble('.string "hola; a, b"') == b"hola; a, b\x00"
