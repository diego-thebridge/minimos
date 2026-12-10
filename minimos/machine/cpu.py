# Capítulo 0 del libro: book/00-la-maquina.md (sección "La CPU").
#
# La CPU repite siempre el mismo ciclo:
#   1. Leer la instrucción a la que apunta el contador de programa (pc).
#   2. Decodificarla.
#   3. Ejecutarla, lo que normalmente avanza el pc a la siguiente.
#
# La CPU tiene un bit de modo: usuario o kernel. En modo usuario hay
# instrucciones prohibidas y toda dirección pasa por la MMU.

from dataclasses import dataclass
from enum import Enum

from .instructions import (
    INSTRUCTION_SIZE,
    PRIVILEGED_OPCODES,
    REGISTER_COUNT,
    WORD_MASK,
    Opcode,
    decode_instruction,
)
from .memory import join_word, split_word
from .mmu import PageFault
from .traps import Trap, TrapKind


class CpuMode(Enum):
    USER = "usuario"
    KERNEL = "kernel"


@dataclass
class CpuContext:
    """Una foto del estado de la CPU: los registros, el contador de programa
    y el puntero de pila.

    Es exactamente lo que el kernel guarda y restaura al cambiar de proceso.
    """

    registers: list
    program_counter: int
    stack_pointer: int = 0

    def copy(self):
        return CpuContext(list(self.registers), self.program_counter, self.stack_pointer)


def page_fault_trap(program_counter, fault):
    """Convierte el aviso de la MMU en una trampa para el kernel."""
    return Trap(
        TrapKind.PAGE_FAULT,
        program_counter,
        f"dirección {fault.virtual_address}: {fault.reason}",
        fault_address=fault.virtual_address,
        fault_on_write=fault.is_write,
    )


class CentralProcessingUnit:
    def __init__(self, memory, mmu):
        self.memory = memory
        self.mmu = mmu
        self.registers = [0] * REGISTER_COUNT
        self.program_counter = 0
        # El puntero de pila no es uno de los 4 registros de uso general:
        # solo lo mueven PUSH, POP, CALL y RET (y el kernel, al cambiar de
        # proceso).
        self.stack_pointer = 0
        # La máquina arranca en modo kernel, como una de verdad.
        self.mode = CpuMode.KERNEL

    # --- Acceso a memoria, siempre a través de la MMU -----------------------

    def read_virtual_byte(self, virtual_address):
        physical_address = self.mmu.translate(virtual_address)
        return self.memory.read_byte(physical_address)

    def write_virtual_byte(self, virtual_address, value):
        physical_address = self.mmu.translate(virtual_address, is_write=True)
        self.memory.write_byte(physical_address, value)

    def read_virtual_word(self, virtual_address):
        high_byte = self.read_virtual_byte(virtual_address)
        low_byte = self.read_virtual_byte(virtual_address + 1)
        return join_word(high_byte, low_byte)

    def write_virtual_word(self, virtual_address, value):
        high_byte, low_byte = split_word(value)
        self.write_virtual_byte(virtual_address, high_byte)
        self.write_virtual_byte(virtual_address + 1, low_byte)

    # --- El ciclo de instrucción ---------------------------------------------

    def fetch_and_decode(self):
        """Lee y decodifica la instrucción a la que apunta el pc."""
        instruction_bytes = bytes(
            self.read_virtual_byte(self.program_counter + offset)
            for offset in range(INSTRUCTION_SIZE)
        )
        return decode_instruction(instruction_bytes)

    def step(self):
        """Ejecuta una instrucción. Devuelve una Trap si hay que avisar al kernel.

        Si salta una trampa, el pc se queda apuntando a la instrucción que la
        provocó, para que el kernel sepa dónde estaba el programa.
        """
        try:
            instruction = self.fetch_and_decode()
        except PageFault as fault:
            return page_fault_trap(self.program_counter, fault)
        except IndexError as error:
            return Trap(TrapKind.PAGE_FAULT, self.program_counter, str(error))
        except ValueError as error:
            return Trap(TrapKind.ILLEGAL_INSTRUCTION, self.program_counter, str(error))

        if self.mode == CpuMode.USER and instruction.opcode in PRIVILEGED_OPCODES:
            return Trap(
                TrapKind.ILLEGAL_INSTRUCTION,
                self.program_counter,
                f"{instruction.opcode.name} solo se permite en modo kernel",
            )

        if instruction.opcode == Opcode.SYSCALL:
            return Trap(TrapKind.SYSTEM_CALL, self.program_counter)

        try:
            self.execute(instruction)
        except PageFault as fault:
            return page_fault_trap(self.program_counter, fault)
        except IndexError as error:
            # Con la MMU apagada, una dirección más allá del final de la RAM.
            # Lo tratamos como un fallo de página: no hay memoria detrás.
            return Trap(TrapKind.PAGE_FAULT, self.program_counter, str(error))
        return None

    def execute(self, instruction):
        """Aplica el efecto de una instrucción normal (que no es trampa)."""
        opcode = instruction.opcode
        a = instruction.register_a
        b = instruction.register_b
        value = instruction.immediate
        next_program_counter = self.program_counter + INSTRUCTION_SIZE

        if opcode == Opcode.NOP:
            pass
        elif opcode == Opcode.LOADI:
            self.registers[a] = value
        elif opcode == Opcode.LOAD:
            self.registers[a] = self.read_virtual_word(self.registers[b])
        elif opcode == Opcode.STORE:
            self.write_virtual_word(self.registers[b], self.registers[a])
        elif opcode == Opcode.MOV:
            self.registers[a] = self.registers[b]
        elif opcode == Opcode.ADD:
            self.registers[a] = (self.registers[a] + self.registers[b]) & WORD_MASK
        elif opcode == Opcode.SUB:
            self.registers[a] = (self.registers[a] - self.registers[b]) & WORD_MASK
        elif opcode == Opcode.ADDI:
            self.registers[a] = (self.registers[a] + value) & WORD_MASK
        elif opcode == Opcode.JMP:
            next_program_counter = value
        elif opcode == Opcode.JZ:
            if self.registers[a] == 0:
                next_program_counter = value
        elif opcode == Opcode.JNZ:
            if self.registers[a] != 0:
                next_program_counter = value
        elif opcode == Opcode.SWAP:
            # Capítulo 6. Leer y escribir en la misma instrucción: entre las
            # dos cosas no puede colarse una interrupción del reloj, porque el
            # reloj solo interrumpe ENTRE instrucciones. Por eso es atómica.
            old_value = self.read_virtual_word(self.registers[b])
            self.write_virtual_word(self.registers[b], self.registers[a])
            self.registers[a] = old_value
        elif opcode in (Opcode.PUSH, Opcode.CALL):
            # Primero escribimos y solo después movemos sp: si la escritura
            # provoca un fallo de página, la CPU queda como estaba y el kernel
            # puede reintentar la instrucción (capítulos 4 y 5).
            new_stack_pointer = (self.stack_pointer - 2) & WORD_MASK
            if opcode == Opcode.PUSH:
                self.write_virtual_word(new_stack_pointer, self.registers[a])
            else:
                self.write_virtual_word(new_stack_pointer, next_program_counter)
                next_program_counter = value
            self.stack_pointer = new_stack_pointer
        elif opcode in (Opcode.POP, Opcode.RET):
            top = self.read_virtual_word(self.stack_pointer)
            if opcode == Opcode.POP:
                self.registers[a] = top
            else:
                next_program_counter = top
            self.stack_pointer = (self.stack_pointer + 2) & WORD_MASK
        elif opcode == Opcode.HALT:
            # En MinimOS el kernel es código Python y nunca ejecuta
            # instrucciones de la máquina, así que HALT solo sirve para
            # comprobar que el modo usuario la tiene prohibida.
            pass

        self.program_counter = next_program_counter & WORD_MASK
