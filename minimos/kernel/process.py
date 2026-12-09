# Capítulo 1 del libro: book/01-procesos.md (sección "Qué es un proceso").
#
# Un proceso es un programa en ejecución. Para el kernel, un proceso es esta
# ficha: quién es, en qué estado está, dónde está su memoria y qué valores
# tenían los registros la última vez que dejó de usar la CPU.

from dataclasses import dataclass, field
from enum import Enum

from minimos.machine import CpuContext, REGISTER_COUNT

MAX_PROCESSES = 8


class ProcessState(Enum):
    # Los mismos nombres que usa xv6 en kernel/proc.h.
    UNUSED = "libre"           # Hueco de la tabla sin proceso.
    RUNNABLE = "listo"         # Quiere CPU y espera su turno.
    RUNNING = "ejecutando"     # Ahora mismo tiene la CPU.
    ZOMBIE = "terminado"       # Ha terminado; queda su ficha con el resultado.


@dataclass
class Process:
    pid: int = 0
    name: str = ""
    state: ProcessState = ProcessState.UNUSED
    # Registros y pc guardados la última vez que el proceso dejó la CPU.
    saved_context: CpuContext = field(default_factory=lambda: CpuContext([0] * REGISTER_COUNT, 0))
    # Tabla de páginas: qué marco de RAM hay detrás de cada página virtual.
    page_table: list = field(default_factory=list)
    # Marcos físicos que ocupa, para devolverlos al terminar.
    frames: list = field(default_factory=list)
    # Números que ha impreso con la llamada al sistema "imprimir".
    output: list = field(default_factory=list)
    exit_status: int = None
    # Prioridad: no la usa el planificador round-robin, sí el ejercicio
    # "cámbialo" del capítulo 2.
    priority: int = 0


class ProcessTable:
    """Tabla de procesos de tamaño fijo, como el array proc[NPROC] de xv6."""

    def __init__(self, size=MAX_PROCESSES):
        self.slots = [Process() for _ in range(size)]
        self.next_pid = 1

    def allocate(self, name):
        """Busca un hueco libre y prepara en él la ficha de un proceso nuevo."""
        for index, slot in enumerate(self.slots):
            if slot.state == ProcessState.UNUSED:
                process = Process(pid=self.next_pid, name=name, state=ProcessState.RUNNABLE)
                self.slots[index] = process
                self.next_pid += 1
                return process
        raise RuntimeError("la tabla de procesos está llena")

    def find(self, pid):
        for process in self.slots:
            if process.state != ProcessState.UNUSED and process.pid == pid:
                return process
        return None

    def live_processes(self):
        """Todos los procesos que ocupan un hueco, en orden de pid."""
        used = [process for process in self.slots if process.state != ProcessState.UNUSED]
        return sorted(used, key=lambda process: process.pid)
