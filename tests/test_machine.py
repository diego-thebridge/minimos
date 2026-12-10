import pytest

from minimos.machine import CpuMode, Machine, PageTableEntry, TrapKind
from minimos.programs.assembler import assemble
from minimos.programs.sum_numbers import RESULT_ADDRESS, make_sum_numbers_source

from .helpers import run_on_bare_machine


def read_word(machine, address):
    high_byte, low_byte = machine.read_physical(address, 2)
    return (high_byte << 8) | low_byte


def test_sum_program_stores_result_and_halt_is_illegal_in_user_mode():
    machine, traps = run_on_bare_machine(make_sum_numbers_source(5))
    assert read_word(machine, RESULT_ADDRESS) == 15
    assert traps[-1].kind == TrapKind.ILLEGAL_INSTRUCTION
    assert "HALT" in traps[-1].detail


def test_trap_switches_cpu_to_kernel_mode():
    machine, _traps = run_on_bare_machine("HALT")
    assert machine.cpu_mode == CpuMode.KERNEL


def test_timer_interrupts_every_n_instructions():
    machine, traps = run_on_bare_machine("""
    bucle:
        JMP bucle
    """, timer_interval=10, max_instructions=100)
    assert machine.instructions_executed == 100
    assert [trap.kind for trap in traps] == [TrapKind.TIMER_INTERRUPT] * 10


def test_unknown_opcode_is_an_illegal_instruction():
    machine, traps = run_on_bare_machine(".word 0xFF00\n.word 0")
    assert traps[0].kind == TrapKind.ILLEGAL_INSTRUCTION


def test_syscall_traps_with_pc_still_on_the_syscall():
    _machine, traps = run_on_bare_machine("""
        NOP
        SYSCALL
    """)
    assert traps[0].kind == TrapKind.SYSTEM_CALL
    assert traps[0].program_counter == 4


def test_mmu_translates_virtual_pages_to_physical_frames():
    machine = Machine()
    page_size = machine.page_size
    # El programa está físicamente en el marco 3, pero el proceso lo ve en 0.
    machine.write_physical(3 * page_size, assemble("LOADI r1, 7\nHALT"))
    page_table = [None] * machine.virtual_page_count
    page_table[0] = PageTableEntry(3)
    machine.set_page_table(page_table)
    machine.set_trap_handler(lambda trap: machine.halt())
    machine.return_to_user()
    machine.run()
    _mode, context = machine.observe_cpu()
    assert context.registers[1] == 7


def test_access_to_unmapped_page_is_a_page_fault():
    machine = Machine()
    traps = []

    def handle_trap(trap):
        traps.append(trap)
        machine.halt()

    machine.set_page_table([None] * machine.virtual_page_count)  # Ninguna página existe.
    machine.set_trap_handler(handle_trap)
    machine.return_to_user()
    machine.run()
    assert traps[0].kind == TrapKind.PAGE_FAULT


def test_kernel_operations_are_refused_in_user_mode():
    machine = Machine()
    machine.set_trap_handler(lambda trap: None)
    machine.return_to_user()
    with pytest.raises(PermissionError):
        machine.read_context()
    with pytest.raises(PermissionError):
        machine.write_physical(0, b"\x00")


def test_disk_reads_back_what_was_written(tmp_path):
    machine = Machine(disk_path=tmp_path / "disco.img")
    block = bytes(range(256))
    machine.disk.write_block(3, block)
    assert machine.disk.read_block(3) == block
    assert machine.disk.read_block(4) == bytes(256)


def test_disk_only_accepts_whole_blocks(tmp_path):
    machine = Machine(disk_path=tmp_path / "disco.img")
    with pytest.raises(ValueError):
        machine.disk.write_block(0, b"corto")
