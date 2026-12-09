import pytest

from minimos.machine.instructions import Instruction, Opcode, decode_instruction, encode_instruction
from minimos.programs.assembler import AssemblyError, assemble


def test_encode_and_decode_are_inverse():
    instruction = Instruction(Opcode.ADDI, register_a=2, register_b=0, immediate=0xFFFF)
    assert decode_instruction(encode_instruction(instruction)) == instruction


def test_every_instruction_takes_four_bytes():
    program = assemble("""
        LOADI r1, 3
        HALT
    """)
    assert len(program) == 8


def test_labels_can_point_forward_and_backward():
    program = assemble("""
        JMP final
    inicio:
        NOP
    final:
        JMP inicio
    """)
    first = decode_instruction(program[0:4])
    last = decode_instruction(program[8:12])
    assert first.immediate == 8
    assert last.immediate == 4


def test_negative_numbers_are_twos_complement():
    program = assemble("ADDI r1, -1")
    assert decode_instruction(program).immediate == 0xFFFF


def test_word_directive_reserves_two_bytes():
    assert assemble(".word 0x1234") == bytes([0x12, 0x34])


@pytest.mark.parametrize("bad_source", [
    "FOO r1",             # instrucción desconocida
    "LOADI r9, 1",        # registro que no existe
    "LOAD r1, r2",        # faltan los corchetes
    "ADD r1",             # faltan operandos
    "JMP nowhere",        # etiqueta que no existe
])
def test_assembler_reports_errors_with_line_number(bad_source):
    with pytest.raises(AssemblyError, match="línea 1"):
        assemble(bad_source)
