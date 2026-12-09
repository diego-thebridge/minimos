# Capítulo 0 del libro: book/00-la-maquina.md (sección "Trampas e interrupciones").
#
# Una trampa es el momento en que la CPU deja de ejecutar el programa de
# usuario, pasa a modo kernel y entrega el control al kernel. Hay tres motivos:
#
#   - Una interrupción: algo externo al programa (el reloj) pide atención.
#   - Una llamada al sistema: el programa pide un servicio a propósito.
#   - Una excepción: el programa ha hecho algo que no puede hacer
#     (instrucción prohibida, dirección sin traducción...).

from dataclasses import dataclass
from enum import Enum


class TrapKind(Enum):
    TIMER_INTERRUPT = "interrupción de reloj"
    SYSTEM_CALL = "llamada al sistema"
    ILLEGAL_INSTRUCTION = "instrucción ilegal"
    PAGE_FAULT = "fallo de página"


@dataclass(frozen=True)
class Trap:
    """Lo que la CPU le cuenta al kernel cuando le cede el control.

    program_counter: dónde estaba el programa cuando saltó la trampa.
        En una llamada al sistema apunta a la propia instrucción SYSCALL;
        es el kernel quien decide avanzar a la siguiente.
    detail: información extra, como texto legible.
    fault_address: en un fallo de página, la dirección virtual que falló.
    fault_on_write: en un fallo de página, si era una escritura.
    """

    kind: TrapKind
    program_counter: int
    detail: str = ""
    fault_address: int = None
    fault_on_write: bool = False
