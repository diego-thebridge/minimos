# Apéndice A del libro: book/apendice-a-instrucciones.md (sección "El juego de instrucciones").
#
# El juego de instrucciones de nuestra CPU: qué órdenes entiende y cómo se
# guardan en memoria como bytes.
#
# Cada instrucción ocupa siempre 4 bytes:
#
#   byte 0       byte 1                  bytes 2 y 3
#   [opcode]     [registro_a | registro_b]  [valor inmediato, 16 bits]
#
# El byte 1 guarda dos números de registro: el registro A en los 4 bits altos
# y el registro B en los 4 bits bajos.

from dataclasses import dataclass
from enum import IntEnum

INSTRUCTION_SIZE = 4
REGISTER_COUNT = 4
WORD_SIZE = 2
WORD_MASK = 0xFFFF  # Los registros y las palabras de memoria tienen 16 bits.


class Opcode(IntEnum):
    NOP = 0      # No hace nada.
    LOADI = 1    # LOADI ra, valor     ->  ra = valor
    LOAD = 2     # LOAD ra, [rb]       ->  ra = memoria[rb]
    STORE = 3    # STORE ra, [rb]      ->  memoria[rb] = ra
    MOV = 4      # MOV ra, rb          ->  ra = rb
    ADD = 5      # ADD ra, rb          ->  ra = ra + rb
    SUB = 6      # SUB ra, rb          ->  ra = ra - rb
    ADDI = 7     # ADDI ra, valor      ->  ra = ra + valor
    JMP = 8      # JMP destino         ->  salta a destino
    JZ = 9       # JZ ra, destino      ->  salta si ra == 0
    JNZ = 10     # JNZ ra, destino     ->  salta si ra != 0
    SYSCALL = 11 # Pide un servicio al kernel (provoca una trampa).
    HALT = 12    # Apaga la CPU. Solo se permite en modo kernel.
    SWAP = 13    # SWAP ra, [rb]       ->  intercambia ra y memoria[rb], de una vez
                 # (capítulo 6: book/06-concurrencia.md).
    # La pila (capítulo 4: book/04-paginacion.md, sección "La pila"). Usan
    # un registro aparte, el puntero de pila (sp), que apunta a la última
    # palabra guardada. La pila crece hacia direcciones más bajas.
    PUSH = 14    # PUSH ra             ->  sp = sp - 2; memoria[sp] = ra
    POP = 15     # POP ra              ->  ra = memoria[sp]; sp = sp + 2
    CALL = 16    # CALL destino        ->  PUSH de la dirección de vuelta y salta
    RET = 17     # RET                 ->  POP de la dirección de vuelta y salta allí


# Instrucciones que un programa de usuario no puede ejecutar.
# Si lo intenta, la CPU no la ejecuta: salta una trampa y decide el kernel.
PRIVILEGED_OPCODES = {Opcode.HALT}


@dataclass(frozen=True)
class Instruction:
    opcode: Opcode
    register_a: int = 0
    register_b: int = 0
    immediate: int = 0


def encode_instruction(instruction):
    """Convierte una instrucción en sus 4 bytes."""
    registers_byte = (instruction.register_a << 4) | instruction.register_b
    immediate = instruction.immediate & WORD_MASK
    high_byte = immediate >> 8
    low_byte = immediate & 0xFF
    return bytes([int(instruction.opcode), registers_byte, high_byte, low_byte])


def decode_instruction(four_bytes):
    """Convierte 4 bytes en una instrucción.

    Lanza ValueError si el primer byte no es un opcode conocido.
    """
    opcode_number = four_bytes[0]
    if opcode_number not in Opcode._value2member_map_:
        raise ValueError(f"opcode desconocido: {opcode_number}")
    register_a = four_bytes[1] >> 4
    register_b = four_bytes[1] & 0x0F
    immediate = (four_bytes[2] << 8) | four_bytes[3]
    return Instruction(Opcode(opcode_number), register_a, register_b, immediate)
