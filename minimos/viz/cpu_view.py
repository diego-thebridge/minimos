# Capítulo 0 del libro: book/00-la-maquina.md (sección "Ejecútalo").
#
# Dibuja el estado de la CPU y traduce instrucciones de vuelta a texto
# (desensamblar), para poder seguir un programa paso a paso.

from minimos.machine.instructions import INSTRUCTION_SIZE, decode_instruction
from minimos.programs.assembler import OPERAND_FORMATS


def disassemble_instruction(instruction):
    """Convierte un objeto Instruction en texto como 'ADD r2, r1'."""
    operand_texts = []
    registers = [instruction.register_a, instruction.register_b]
    register_index = 0
    for operand_format in OPERAND_FORMATS[instruction.opcode]:
        if operand_format == "register":
            operand_texts.append(f"r{registers[register_index]}")
            register_index += 1
        elif operand_format == "address":
            operand_texts.append(f"[r{registers[register_index]}]")
            register_index += 1
        elif operand_format == "value":
            operand_texts.append(str(signed_value(instruction.immediate)))
    if not operand_texts:
        return instruction.opcode.name
    return f"{instruction.opcode.name} " + ", ".join(operand_texts)


def disassemble_at(program_bytes, address):
    """Desensambla la instrucción que hay en `address` dentro de un programa."""
    four_bytes = program_bytes[address:address + INSTRUCTION_SIZE]
    if len(four_bytes) < INSTRUCTION_SIZE:
        return "(fuera del programa)"
    try:
        return disassemble_instruction(decode_instruction(four_bytes))
    except ValueError:
        return "(no es una instrucción)"


def signed_value(value):
    """Muestra 0xFFFF como -1, que es como lo escribió el programador."""
    if value >= 0x8000:
        return value - 0x10000
    return value


def format_registers(context):
    parts = [f"r{index}={value:>5}" for index, value in enumerate(context.registers)]
    return "  ".join(parts)


def format_cpu_state(mode, context):
    return f"pc={context.program_counter:>4}  {format_registers(context)}  modo={mode.value}"


