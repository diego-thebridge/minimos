from minimos.demos.chapter_05_swapping import build_scenario
from minimos.kernel import Kernel
from minimos.kernel.paging import evict_page
from minimos.kernel.replacement import FifoPolicy, count_faults, simulate
from minimos.kernel.swap import SWAP_BLOCK_COUNT, SwapArea
from minimos.kernel.syscalls_console import sys_write
from minimos.kernel.user_memory import copy_to_user
from minimos.machine import Machine
from minimos.programs.assembler import assemble
from minimos.programs.swap_demo import BELADY_REFERENCES, OSTEP_REFERENCES
from minimos.trace import Trace


def small_kernel(tmp_path, frames):
    trace = Trace()
    machine = Machine(ram_size=frames * Machine.page_size, disk_path=tmp_path / "disco.img", trace=trace)
    kernel = Kernel(machine, quantum=10, swap=SwapArea(machine.disk))
    return machine, kernel, trace


def test_fifo_simulator_counts_faults():
    assert count_faults(simulate(FifoPolicy(), OSTEP_REFERENCES, 3)) == 7


def test_belady_anomaly_more_frames_more_faults():
    assert count_faults(simulate(FifoPolicy(), BELADY_REFERENCES, 3)) == 9
    assert count_faults(simulate(FifoPolicy(), BELADY_REFERENCES, 4)) == 10


def test_processes_bigger_than_ram_still_compute_the_right_thing(tmp_path):
    _machine, kernel, trace, _first, _second = build_scenario(tmp_path / "disco.img")
    kernel.run()
    assert [number for _pid, number in kernel.printed_numbers] == [10, 10]
    assert trace.events_of_kind("swap_out")
    assert trace.events_of_kind("swap_in")


def test_clean_pages_are_not_written_again(tmp_path):
    _machine, kernel, trace, _first, _second = build_scenario(tmp_path / "disco.img")
    kernel.run()
    skipped = [event for event in trace.events_of_kind("swap_out") if not dict(event.details)["written"]]
    assert skipped
    assert kernel.swap.writes == len(trace.events_of_kind("swap_out")) - len(skipped)


def test_exit_frees_frames_and_swap_slots(tmp_path):
    machine, kernel, _trace, _first, _second = build_scenario(tmp_path / "disco.img")
    kernel.run()
    assert kernel.frame_allocator.free_frame_count() == machine.ram_size // machine.page_size
    assert len(kernel.swap.free_slots) == SWAP_BLOCK_COUNT


def test_swapping_is_deterministic(tmp_path):
    runs = []
    for attempt in range(2):
        _machine, kernel, trace, _first, _second = build_scenario(tmp_path / f"disco{attempt}.img", seed=3, jitter=2)
        kernel.run()
        runs.append([(e.instruction_count, e.kind, e.details) for e in trace.events])
    assert runs[0] == runs[1]


def test_evicted_page_is_not_present_and_comes_back(tmp_path):
    machine, kernel, _trace = small_kernel(tmp_path, frames=8)
    process = kernel.spawn("p", assemble("LOADI r0, 0\nLOADI r1, 0\nSYSCALL"))
    copy_to_user(machine, process, 0x8080, b"hola")
    evict_page(kernel, process, 0x80)
    entry = process.page_table[0x80]
    assert entry.present is False
    assert 0x80 in process.swap_slots
    # write() tiene que traer la página antes de copiar.
    assert sys_write(kernel, process, 1, 0x8080, 4) == 4
    assert kernel.console.output == "hola"
    assert process.page_table[0x80].present is True


def test_fork_copies_pages_that_are_on_disk(tmp_path):
    _machine, kernel, _trace = small_kernel(tmp_path, frames=6)
    kernel.spawn("padre", assemble("""
        LOADI r0, 7            ; sbrk(768): tres páginas más
        LOADI r1, 768
        SYSCALL
        MOV r3, r0
        LOADI r2, 5
        STORE r2, [r3]         ; 5 en la primera página nueva
        LOADI r0, 3            ; fork(): el hijo necesita 5 marcos más
        SYSCALL
        JZ r0, hijo
        LOADI r0, 4
        SYSCALL
        LOADI r0, 0
        LOADI r1, 0
        SYSCALL
    hijo:
        LOADI r3, 0x8100
        LOAD r1, [r3]
        LOADI r0, 1
        SYSCALL
        LOADI r0, 0
        LOADI r1, 0
        SYSCALL
    """))
    kernel.run()
    assert kernel.printed_numbers == [(2, 5)]
