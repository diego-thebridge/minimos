# Capítulos 1 y 2 del libro: book/01-procesos.md y book/02-planificacion.md.
#
# El kernel. Su trabajo, en este punto del libro, es:
#   - crear procesos (spawn),
#   - atender las trampas que le entrega la máquina (handle_trap),
#   - y decidir quién usa la CPU después de cada trampa (schedule).
#
# Todo el kernel funciona "a saltos": la máquina ejecuta instrucciones del
# proceso de usuario hasta que salta una trampa; entonces llama a
# handle_trap(), el kernel hace su trabajo y devuelve la CPU a algún proceso.

from minimos.machine import TrapKind

from .context_switch import restore_context, save_context
from .frame_allocator import FrameAllocator
from .loader import load_program
from .process import ProcessState, ProcessTable
from .scheduler import RoundRobinScheduler
from .syscalls import handle_system_call

DEFAULT_QUANTUM = 10


class Kernel:
    def __init__(self, machine, scheduler=None, quantum=DEFAULT_QUANTUM):
        self.machine = machine
        self.scheduler = scheduler if scheduler is not None else RoundRobinScheduler()
        self.quantum = quantum
        self.process_table = ProcessTable()
        self.frame_allocator = FrameAllocator(machine)
        self.current_process = None
        # Lo que han impreso todos los procesos, en orden: (pid, número).
        self.printed_numbers = []
        # Funciones que la visualización quiere que llamemos en cada cambio
        # de contexto. Reciben (kernel, proceso_que_sale, proceso_que_entra).
        self.context_switch_observers = []

        machine.set_trap_handler(self.handle_trap)
        machine.set_timer_interval(quantum)

    # --- Crear procesos -------------------------------------------------------

    def spawn(self, name, program_bytes, priority=0):
        """Crea un proceso que ejecutará program_bytes y lo pone en la cola."""
        process = self.process_table.allocate(name)
        process.priority = priority
        process.page_table, process.frames = load_program(self.machine, self.frame_allocator, program_bytes)
        # Un proceso nuevo empieza con todos los registros a 0 y el pc en 0,
        # que es donde el cargador ha puesto la primera instrucción.
        process.saved_context.program_counter = 0
        process.state = ProcessState.RUNNABLE
        self.scheduler.add_ready_process(process)
        self._record("spawn", pid=process.pid, name=name)
        return process

    # --- Arrancar -------------------------------------------------------------

    def run(self, max_instructions=100_000):
        """Arranca el primer proceso y deja trabajar a la máquina."""
        self.schedule()
        self.machine.run(max_instructions)

    # --- Trampas --------------------------------------------------------------

    def handle_trap(self, trap):
        """La máquina llama aquí cada vez que salta una trampa.

        Pasos, siempre los mismos:
          1. Guardar el estado de la CPU en la ficha del proceso que corría.
          2. Atender el motivo de la trampa.
          3. Elegir quién usa la CPU a continuación y cargar su estado.
        """
        process = self.current_process
        self.save_context(process)

        if trap.kind == TrapKind.TIMER_INTERRUPT:
            self.yield_cpu(process)
        elif trap.kind == TrapKind.SYSTEM_CALL:
            handle_system_call(self, process)
        else:
            # Instrucción ilegal o fallo de página: el kernel mata al proceso.
            # Así un programa con errores no tumba la máquina entera.
            reason = f"{trap.kind.value} en pc={trap.program_counter} {trap.detail}".strip()
            self.terminate_process(process, exit_status=-1, reason=reason)

        self.schedule()

    def yield_cpu(self, process):
        """El proceso deja la CPU y vuelve a la cola de listos."""
        process.state = ProcessState.RUNNABLE
        self.scheduler.add_ready_process(process)

    # --- Servicios que usan las llamadas al sistema --------------------------

    def print_number(self, process, number):
        process.output.append(number)
        self.printed_numbers.append((process.pid, number))
        self._record("print", pid=process.pid, number=number)

    def terminate_process(self, process, exit_status, reason=""):
        """Termina un proceso: libera su memoria y lo deja como zombi."""
        process.state = ProcessState.ZOMBIE
        process.exit_status = exit_status
        for frame_number in process.frames:
            self.frame_allocator.free_frame(frame_number)
        process.frames = []
        self._record("exit", pid=process.pid, status=exit_status, reason=reason)

    # --- Planificación y cambio de contexto ----------------------------------

    def schedule(self):
        """Decide quién usa la CPU ahora y le devuelve el control.

        Si el proceso actual sigue ejecutándose (por ejemplo, tras imprimir),
        continúa él. Si no, el planificador elige al siguiente. Si no queda
        nadie, el kernel apaga la máquina.
        """
        previous_process = self.current_process
        if previous_process is not None and previous_process.state == ProcessState.RUNNING:
            self.restore_context(previous_process)
            self.machine.return_to_user()
            return

        next_process = self.scheduler.choose_next_process()
        if next_process is None:
            self.current_process = None
            self._record("idle")
            self.machine.halt()
            return

        self.switch_to(previous_process, next_process)

    def switch_to(self, previous_process, next_process):
        """Cambio de contexto: la CPU pasa de previous_process a next_process."""
        next_process.state = ProcessState.RUNNING
        self.current_process = next_process
        self.restore_context(next_process)
        previous_pid = previous_process.pid if previous_process is not None else None
        self._record("dispatch", pid=next_process.pid, previous_pid=previous_pid)
        for observer in self.context_switch_observers:
            observer(self, previous_process, next_process)
        self.machine.return_to_user()

    def save_context(self, process):
        save_context(self.machine, process)

    def restore_context(self, process):
        restore_context(self.machine, process)

    # --- Interno ------------------------------------------------------------------

    def _record(self, kind, **details):
        if self.machine.trace is not None:
            self.machine.trace.record(self.machine.instructions_executed, "kernel", kind, **details)
