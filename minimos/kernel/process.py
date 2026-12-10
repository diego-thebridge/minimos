# Capítulo 1 del libro: book/01-procesos.md (sección "Qué es un proceso").
# El capítulo 3 añade el estado SLEEPING y el parentesco entre procesos.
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
    SLEEPING = "dormido"       # Espera a que pase algo (capítulo 3).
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
    # pid del proceso que lo creó con fork (capítulo 3). None si lo creó el
    # propio kernel o si su padre ya terminó.
    parent_pid: int = None
    # Si está dormido, el "canal" por el que espera: cualquier valor que
    # identifique el suceso, como ("wait", pid_del_padre).
    sleep_channel: object = None
    # Fin de la memoria de datos del proceso: sbrk la mueve (capítulo 4).
    break_address: int = 0x8100
    # Capítulo 5: página virtual -> hueco del área de intercambio donde hay
    # una copia de esa página en el disco.
    swap_slots: dict = field(default_factory=dict)
    # Capítulo 7: la tabla de descriptores de fichero (ver files.py).
    files: list = field(default_factory=lambda: [None] * 8)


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

    def release(self, process):
        """Deja libre el hueco de un proceso terminado (capítulo 3, wait)."""
        for index, slot in enumerate(self.slots):
            if slot is process:
                self.slots[index] = Process()
                return
        raise ValueError(f"el proceso {process.pid} no está en la tabla")

    def find(self, pid):
        for process in self.slots:
            if process.state != ProcessState.UNUSED and process.pid == pid:
                return process
        return None

    def live_processes(self):
        """Todos los procesos que ocupan un hueco, en orden de pid."""
        used = [process for process in self.slots if process.state != ProcessState.UNUSED]
        return sorted(used, key=lambda process: process.pid)
