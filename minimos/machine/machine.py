# Capítulo 0 del libro: book/00-la-maquina.md (sección "La máquina completa").
#
# La máquina junta todas las piezas: CPU, RAM, MMU, reloj y disco.
#
# Esta clase es la ÚNICA puerta del kernel al hardware. El kernel solo usa sus
# métodos públicos (los que no empiezan por "_") y nunca toca las piezas
# internas directamente. Esa frontera es lo que hace honesto al simulador.
#
# Un detalle importante del diseño: en una máquina real el kernel también son
# instrucciones que ejecuta la CPU. Aquí el kernel es código Python. Cuando
# salta una trampa, la máquina pasa a modo kernel y llama a una función Python
# del kernel (el "manejador de trampas"). Mientras esa función corre, la CPU
# simulada está quieta. Cuando el kernel termina, llama a return_to_user() y
# la CPU sigue ejecutando el programa de usuario que el kernel haya dejado
# preparado.

import random

from .clock import Clock
from .cpu import CentralProcessingUnit, CpuContext, CpuMode
from .disk import Disk
from .memory import PhysicalMemory
from .mmu import ADDRESS_SPACE_SIZE, PAGE_SIZE, VIRTUAL_PAGE_COUNT, MemoryManagementUnit
from .traps import Trap, TrapKind

DEFAULT_RAM_SIZE = 16 * 1024
DEFAULT_TIMER_INTERVAL = 10


class Machine:
    page_size = PAGE_SIZE
    address_space_size = ADDRESS_SPACE_SIZE
    virtual_page_count = VIRTUAL_PAGE_COUNT

    def __init__(
        self,
        ram_size=DEFAULT_RAM_SIZE,
        timer_interval=DEFAULT_TIMER_INTERVAL,
        timer_jitter=0,
        seed=0,
        disk_path=None,
        trace=None,
    ):
        # Todo lo aleatorio de la máquina sale de este generador con semilla.
        self._random_generator = random.Random(seed)
        self._memory = PhysicalMemory(ram_size)
        self._mmu = MemoryManagementUnit()
        self._cpu = CentralProcessingUnit(self._memory, self._mmu)
        self._clock = Clock(timer_interval, timer_jitter, self._random_generator)
        self._disk = Disk(disk_path) if disk_path is not None else None
        self._trap_handler = None
        self._timer_interrupt_pending = False
        self._halted = False
        self._instructions_executed = 0
        self.seed = seed
        self.ram_size = ram_size
        self.trace = trace

    # --- Información pública ----------------------------------------------

    @property
    def instructions_executed(self):
        return self._instructions_executed

    @property
    def is_halted(self):
        return self._halted

    @property
    def cpu_mode(self):
        return self._cpu.mode

    @property
    def timer_interrupts(self):
        return self._clock.interrupts_raised

    @property
    def disk(self):
        return self._disk

    def observe_cpu(self):
        """Copia del estado de la CPU, para la visualización y los tests.

        El kernel no la necesita: él usa read_context() durante una trampa.
        """
        return self._cpu.mode, self._snapshot()

    # --- Lo que el kernel puede hacer (solo en modo kernel) ------------------

    def set_trap_handler(self, handler):
        """Indica qué función del kernel atiende las trampas.

        Es el equivalente a escribir la dirección del vector de trampas en un
        registro especial de la CPU real.
        """
        self._trap_handler = handler

    def read_context(self):
        """Devuelve una copia de los registros, el pc y el sp del programa interrumpido."""
        self._require_kernel_mode("read_context")
        return self._snapshot()

    def write_context(self, context):
        """Carga en la CPU los registros, el pc y el sp que se le pasan."""
        self._require_kernel_mode("write_context")
        self._cpu.registers = list(context.registers)
        self._cpu.program_counter = context.program_counter
        self._cpu.stack_pointer = context.stack_pointer

    def set_page_table(self, page_table):
        """Indica a la MMU qué tabla de páginas usar (None la apaga)."""
        self._require_kernel_mode("set_page_table")
        self._mmu.page_table = page_table

    def read_physical(self, address, count):
        self._require_kernel_mode("read_physical")
        return self._memory.read_bytes(address, count)

    def write_physical(self, address, data):
        self._require_kernel_mode("write_physical")
        self._memory.write_bytes(address, data)

    def set_timer_interval(self, instructions):
        """Programa el reloj: interrumpirá cada `instructions` instrucciones."""
        self._require_kernel_mode("set_timer_interval")
        self._clock.set_interval(instructions)

    def return_to_user(self):
        """Vuelve a modo usuario. La CPU seguirá por el pc que haya cargado."""
        self._require_kernel_mode("return_to_user")
        self._cpu.mode = CpuMode.USER

    def halt(self):
        """Apaga la máquina: run() dejará de ejecutar instrucciones."""
        self._require_kernel_mode("halt")
        self._halted = True
        self._record("halt")

    # --- Funcionamiento ------------------------------------------------------

    def step(self):
        """Ejecuta una instrucción de usuario y atiende la trampa que salte."""
        if self._halted:
            return
        if self._cpu.mode != CpuMode.USER:
            raise RuntimeError(
                "la CPU solo ejecuta instrucciones en modo usuario: "
                "el kernel tiene que llamar a return_to_user() antes"
            )

        # Una interrupción de reloj que quedó pendiente se atiende antes de
        # ejecutar nada más.
        if self._timer_interrupt_pending:
            self._timer_interrupt_pending = False
            self._deliver_trap(Trap(TrapKind.TIMER_INTERRUPT, self._cpu.program_counter))
            return

        trap = self._cpu.step()
        self._instructions_executed += 1
        if self._clock.tick():
            self._timer_interrupt_pending = True

        if trap is not None:
            self._deliver_trap(trap)
        elif self._timer_interrupt_pending:
            self._timer_interrupt_pending = False
            self._deliver_trap(Trap(TrapKind.TIMER_INTERRUPT, self._cpu.program_counter))

    def run(self, max_instructions=100_000):
        """Ejecuta hasta que el kernel apague la máquina.

        max_instructions es un seguro para que un programa que no termina no
        cuelgue la demo o los tests.
        """
        while not self._halted and self._instructions_executed < max_instructions:
            self.step()

    # --- Interno -------------------------------------------------------------

    def _deliver_trap(self, trap):
        """La CPU pasa a modo kernel y entrega el control al manejador."""
        if self._trap_handler is None:
            raise RuntimeError(f"trampa sin manejador: {trap}")
        self._cpu.mode = CpuMode.KERNEL
        self._record("trap", trap=trap.kind.name, pc=trap.program_counter, detail=trap.detail)
        self._trap_handler(trap)
        if not self._halted and self._cpu.mode != CpuMode.USER:
            raise RuntimeError("el manejador de trampas terminó sin llamar a return_to_user() ni a halt()")

    def _snapshot(self):
        cpu = self._cpu
        return CpuContext(list(cpu.registers), cpu.program_counter, cpu.stack_pointer)

    def _require_kernel_mode(self, operation):
        if self._cpu.mode != CpuMode.KERNEL:
            raise PermissionError(f"{operation} solo se puede usar en modo kernel")

    def _record(self, kind, **details):
        if self.trace is not None:
            self.trace.record(self._instructions_executed, "machine", kind, **details)
