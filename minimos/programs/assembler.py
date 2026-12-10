# Apéndice A del libro: book/apendice-a-instrucciones.md (sección "Escribir programas").
#
# El ensamblador traduce un programa escrito como texto a los bytes que
# entiende la CPU. Ejemplo de programa:
#
#       LOADI r1, 3        ; r1 = 3
#   bucle:
#       ADDI r1, -1        ; r1 = r1 - 1
#       JNZ r1, bucle      ; si r1 no es 0, vuelve a "bucle"
#
# Reglas del formato:
#   - Lo que va detrás de ";" es un comentario.
#   - "nombre:" define una etiqueta: un nombre para la dirección siguiente.
#   - Los registros se escriben r0, r1, r2, r3.
#   - Las direcciones de memoria se escriben entre corchetes: [r2].
#   - Los números pueden ser decimales (42, -1) o hexadecimales (0x2A).
#   - ".word 42" reserva una palabra de datos (2 bytes) con ese valor.
#   - '.string "hola\n"' guarda los bytes de un texto seguidos de un byte 0,
#     que marca dónde acaba (como en C). Entiende \n, \t, \" y \\.
#
# El ensamblador da dos pasadas: en la primera solo apunta en qué dirección
# cae cada etiqueta; en la segunda ya puede traducir los saltos a etiquetas
# que aparecen más abajo.

from minimos.machine.instructions import (
    INSTRUCTION_SIZE,
    REGISTER_COUNT,
    WORD_SIZE,
    Instruction,
    Opcode,
    encode_instruction,
)

# Qué operandos lleva cada instrucción:
#   "register"  -> un registro (va al campo register_a o register_b)
#   "address"   -> un registro entre corchetes, [rX]
#   "value"     -> un número o una etiqueta (va al campo immediate)
OPERAND_FORMATS = {
    Opcode.NOP: [],
    Opcode.LOADI: ["register", "value"],
    Opcode.LOAD: ["register", "address"],
    Opcode.STORE: ["register", "address"],
    Opcode.MOV: ["register", "register"],
    Opcode.ADD: ["register", "register"],
    Opcode.SUB: ["register", "register"],
    Opcode.ADDI: ["register", "value"],
    Opcode.JMP: ["value"],
    Opcode.JZ: ["register", "value"],
    Opcode.JNZ: ["register", "value"],
    Opcode.SYSCALL: [],
    Opcode.HALT: [],
    Opcode.SWAP: ["register", "address"],
    Opcode.PUSH: ["register"],
    Opcode.POP: ["register"],
    Opcode.CALL: ["value"],
    Opcode.RET: [],
}


class AssemblyError(Exception):
    def __init__(self, line_number, message):
        super().__init__(f"línea {line_number}: {message}")


def assemble(source):
    """Traduce el texto de un programa a bytes listos para cargar en memoria."""
    statements = parse_statements(source)
    labels = find_label_addresses(statements)
    program = bytearray()
    for line_number, mnemonic, operands in statements:
        if mnemonic == "LABEL":
            continue
        if mnemonic == ".WORD":
            value = parse_value(operands[0], labels, line_number)
            program += bytes([(value >> 8) & 0xFF, value & 0xFF])
        elif mnemonic == ".STRING":
            program += operands[0]
        else:
            instruction = build_instruction(line_number, mnemonic, operands, labels)
            program += encode_instruction(instruction)
    return bytes(program)


def parse_statements(source):
    """Primera limpieza: quita comentarios y separa etiquetas e instrucciones.

    Devuelve una lista de (número_de_línea, mnemónico, operandos), donde las
    etiquetas aparecen como mnemónico "LABEL".
    """
    statements = []
    for line_number, raw_line in enumerate(source.splitlines(), start=1):
        # .string va primero: su texto puede contener ";" o ",".
        if raw_line.strip().lower().startswith(".string"):
            text_bytes = parse_string(raw_line.strip()[len(".string"):], line_number)
            statements.append((line_number, ".STRING", [text_bytes + b"\0"]))
            continue
        line = raw_line.split(";")[0].strip()
        if not line:
            continue
        if line.endswith(":"):
            statements.append((line_number, "LABEL", [line[:-1].strip()]))
            continue
        parts = line.split(None, 1)
        mnemonic = parts[0].upper()
        operands = []
        if len(parts) == 2:
            operands = [operand.strip() for operand in parts[1].split(",")]
        statements.append((line_number, mnemonic, operands))
    return statements


def find_label_addresses(statements):
    """Primera pasada: calcula la dirección de cada etiqueta."""
    labels = {}
    address = 0
    for line_number, mnemonic, operands in statements:
        if mnemonic == "LABEL":
            label = operands[0]
            if label in labels:
                raise AssemblyError(line_number, f"etiqueta repetida: {label}")
            labels[label] = address
        elif mnemonic == ".WORD":
            address += WORD_SIZE
        elif mnemonic == ".STRING":
            address += len(operands[0])
        else:
            address += INSTRUCTION_SIZE
    return labels


def build_instruction(line_number, mnemonic, operands, labels):
    """Segunda pasada: convierte una línea en un objeto Instruction."""
    if mnemonic not in Opcode.__members__:
        raise AssemblyError(line_number, f"instrucción desconocida: {mnemonic}")
    opcode = Opcode[mnemonic]
    expected_formats = OPERAND_FORMATS[opcode]
    if len(operands) != len(expected_formats):
        raise AssemblyError(
            line_number, f"{mnemonic} lleva {len(expected_formats)} operandos y hay {len(operands)}"
        )

    registers = []
    immediate = 0
    for operand_format, operand in zip(expected_formats, operands):
        if operand_format == "register":
            registers.append(parse_register(operand, line_number))
        elif operand_format == "address":
            if not (operand.startswith("[") and operand.endswith("]")):
                raise AssemblyError(line_number, f"se esperaba una dirección entre corchetes: {operand}")
            registers.append(parse_register(operand[1:-1].strip(), line_number))
        elif operand_format == "value":
            immediate = parse_value(operand, labels, line_number)

    register_a = registers[0] if len(registers) > 0 else 0
    register_b = registers[1] if len(registers) > 1 else 0
    return Instruction(opcode, register_a, register_b, immediate)


def parse_register(text, line_number):
    text = text.lower()
    if not text.startswith("r") or not text[1:].isdigit():
        raise AssemblyError(line_number, f"se esperaba un registro (r0..r3): {text}")
    number = int(text[1:])
    if number >= REGISTER_COUNT:
        raise AssemblyError(line_number, f"solo hay {REGISTER_COUNT} registros: {text}")
    return number


def parse_value(text, labels, line_number):
    """Un número (decimal o hexadecimal) o el nombre de una etiqueta."""
    if text in labels:
        return labels[text]
    try:
        value = int(text, 0)
    except ValueError:
        raise AssemblyError(line_number, f"ni número ni etiqueta conocida: {text}") from None
    # Los números negativos se guardan en complemento a dos de 16 bits.
    return value & 0xFFFF


ESCAPES = {"n": "\n", "t": "\t", '"': '"', "\\": "\\", "0": "\0"}


def parse_string(text, line_number):
    """Convierte '  "hola\\n"  ; comentario' en los bytes de hola + salto de línea."""
    text = text.strip()
    if not text.startswith('"'):
        raise AssemblyError(line_number, ".string necesita un texto entre comillas")
    characters = []
    position = 1
    while position < len(text):
        character = text[position]
        if character == '"':
            return "".join(characters).encode("utf-8")
        if character == "\\":
            position += 1
            escaped = text[position] if position < len(text) else ""
            if escaped not in ESCAPES:
                raise AssemblyError(line_number, f"secuencia de escape desconocida: \\{escaped}")
            characters.append(ESCAPES[escaped])
        else:
            characters.append(character)
        position += 1
    raise AssemblyError(line_number, "falta la comilla que cierra el texto")
