from minimos.kernel import ProcessState
from minimos.kernel.process import MAX_PROCESSES
from minimos.programs.counter import make_counter_source

import pytest

from .helpers import make_kernel, spawn_source


def test_each_process_prints_its_own_sequence():
    _machine, kernel, _trace = make_kernel(quantum=5)
    process_a = spawn_source(kernel, "A", make_counter_source(1, 5))
    process_b = spawn_source(kernel, "B", make_counter_source(100, 5))
    kernel.run()
    assert process_a.output == [1, 2, 3, 4, 5]
    assert process_b.output == [100, 101, 102, 103, 104]


def test_processes_really_interleave():
    _machine, kernel, _trace = make_kernel(quantum=5)
    spawn_source(kernel, "A", make_counter_source(1, 5))
    spawn_source(kernel, "B", make_counter_source(100, 5))
    kernel.run()
    pids_in_print_order = [pid for pid, _number in kernel.printed_numbers]
    # Si no se alternasen, veríamos 1,1,1,1,1,2,2,2,2,2.
    assert pids_in_print_order != sorted(pids_in_print_order)


def test_finished_processes_are_zombies_with_exit_status():
    _machine, kernel, _trace = make_kernel()
    process = spawn_source(kernel, "A", make_counter_source(1, 2))
    kernel.run()
    assert process.state == ProcessState.ZOMBIE
    assert process.exit_status == 0


def test_kernel_halts_machine_when_no_process_is_left():
    machine, kernel, _trace = make_kernel()
    spawn_source(kernel, "A", make_counter_source(1, 2))
    kernel.run()
    assert machine.is_halted


def test_faulty_process_is_killed_and_the_rest_continue():
    _machine, kernel, _trace = make_kernel(quantum=3)
    faulty = spawn_source(kernel, "roto", """
        LOADI r1, 0x4000       ; una dirección que este proceso no tiene
        LOAD r2, [r1]
    """)
    healthy = spawn_source(kernel, "sano", make_counter_source(1, 3))
    kernel.run()
    assert faulty.state == ProcessState.ZOMBIE
    assert faulty.exit_status == -1
    assert healthy.output == [1, 2, 3]


def test_privileged_instruction_kills_only_that_process():
    _machine, kernel, _trace = make_kernel()
    rebel = spawn_source(kernel, "rebelde", "HALT")
    healthy = spawn_source(kernel, "sano", make_counter_source(1, 2))
    kernel.run()
    assert rebel.exit_status == -1
    assert healthy.output == [1, 2]


def test_processes_share_virtual_address_zero_without_clashing():
    _machine, kernel, _trace = make_kernel()
    process_a = spawn_source(kernel, "A", make_counter_source(1, 1))
    process_b = spawn_source(kernel, "B", make_counter_source(1, 1))
    assert process_a.page_table[0].frame != process_b.page_table[0].frame


def test_memory_is_returned_when_a_process_ends():
    _machine, kernel, _trace = make_kernel()
    free_before = kernel.frame_allocator.free_frame_count()
    spawn_source(kernel, "A", make_counter_source(1, 2))
    assert kernel.frame_allocator.free_frame_count() < free_before
    kernel.run()
    assert kernel.frame_allocator.free_frame_count() == free_before


def test_process_table_has_a_fixed_size():
    _machine, kernel, _trace = make_kernel()
    for number in range(MAX_PROCESSES):
        spawn_source(kernel, f"p{number}", make_counter_source(1, 1))
    with pytest.raises(RuntimeError, match="llena"):
        spawn_source(kernel, "uno_de_mas", make_counter_source(1, 1))


def test_unknown_system_call_kills_the_process():
    _machine, kernel, _trace = make_kernel()
    process = spawn_source(kernel, "raro", """
        LOADI r0, 99
        SYSCALL
    """)
    kernel.run()
    assert process.exit_status == -1
