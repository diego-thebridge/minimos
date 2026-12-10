# Capítulos 1 y 2 del libro: book/01-procesos.md y book/02-planificacion.md.
# El capítulo 3 (book/03-llamadas-al-sistema.md) añade dormir y despertar,
# la consola y el catálogo de programas para exec. El capítulo 5
# (book/05-memoria-virtual.md) añade el área de intercambio en el disco.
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

from .console import Console
from .files import ConsoleFile, close_all, install
from .context_switch import restore_context, save_context
from .frame_allocator import FrameAllocator
from .loader import STACK_TOP, load_program
from .paging import evict_one_page, handle_page_fault, record_page_usage
from .process import ProcessState, ProcessTable
from .replacement import FifoPolicy
from .scheduler import RoundRobinScheduler
from .shared_memory import release_shared_page_if_unused
from .stack import grow_stack
from .syscalls import SYSCALL_TABLE, handle_system_call

DEFAULT_QUANTUM = 10


class Kernel:
    def __init__(self, machine, scheduler=None, quantum=DEFAULT_QUANTUM, console=None,
                 swap=None, replacement_policy=None, file_system=None):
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
        # Capítulo 3: la consola, la tabla de llamadas al sistema (cada kernel
        # tiene su copia, así los ejercicios pueden añadir filas) y los
        # programas que exec sabe arrancar, por nombre.
        self.console = console if console is not None else Console()
        self.syscall_table = dict(SYSCALL_TABLE)
        self.program_catalog = {}
        # Capítulo 5: si hay área de intercambio, cuando faltan marcos el
        # kernel echa páginas al disco en vez de rendirse.
        self.swap = swap
        # Capítulo 6: el marco de la página compartida, si alguien la ha pedido.
        self.shared_frame = None
        # Capítulo 7: el sistema de ficheros (si hay disco formateado) y la
        # consola vista como fichero, que todo proceso tiene en los
        # descriptores 0 y 1.
        self.file_system = file_system
        self.console_file = ConsoleFile(self.console)
        self.replacement_policy = replacement_policy if replacement_policy is not None else FifoPolicy()
        if swap is not None:
            self.frame_allocator.policy = self.replacement_policy
            self.frame_allocator.reclaim = lambda: evict_one_page(self)

        machine.set_trap_handler(self.handle_trap)
        machine.set_timer_interval(quantum)

    # --- Crear procesos -------------------------------------------------------

    def spawn(self, name, program_bytes, priority=0):
        """Crea un proceso que ejecutará program_bytes y lo pone en la cola."""
        process = self.process_table.allocate(name)
        process.priority = priority
        process.page_table, process.frames = load_program(self.machine, self.frame_allocator, program_bytes)
        install(process, self.console_file)  # descriptor 0: entrada estándar
        install(process, self.console_file)  # descriptor 1: salida estándar
        # Un proceso nuevo empieza con todos los registros a 0 y el pc en 0,
        # que es donde el cargador ha puesto la primera instrucción. La pila
        # está vacía: sp apunta justo encima de ella (capítulo 4).
        process.saved_context.program_counter = 0
        process.saved_context.stack_pointer = STACK_TOP
        process.state = ProcessState.RUNNABLE
        self.scheduler.add_ready_process(process)
        self._record("spawn", pid=process.pid, name=name)
        return process

    def install_program(self, name, program_bytes):
        """Deja un programa disponible para exec con ese nombre."""
        self.program_catalog[name] = program_bytes

    def find_program(self, name):
        """Busca el programa que exec tiene que cargar. None si no existe."""
        return self.program_catalog.get(name)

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
        if self.swap is not None:
            record_page_usage(self)  # Capítulo 5.

        if trap.kind == TrapKind.TIMER_INTERRUPT:
            self.yield_cpu(process)
        elif trap.kind == TrapKind.SYSTEM_CALL:
            handle_system_call(self, process)
        elif trap.kind == TrapKind.PAGE_FAULT and grow_stack(self, process, trap.fault_address):
            # Capítulo 4: la pila necesitaba una página más y ya la tiene.
            # El pc sigue en la instrucción que falló: el proceso la repite.
            pass
        elif (trap.kind == TrapKind.PAGE_FAULT and self.swap is not None
              and handle_page_fault(self, process, trap.fault_address)):
            # Capítulo 5: la página estaba en el disco y ya está en la RAM.
            # El pc sigue en la instrucción que falló: el proceso la repite.
            pass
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
        """Termina un proceso: libera su memoria y lo deja como zombi.

        La ficha se queda en la tabla con el código de salida hasta que el
        padre la recoja con wait (capítulo 3). Si el padre está dormido
        esperando, lo despierta.
        """
        process.state = ProcessState.ZOMBIE
        process.exit_status = exit_status
        self.free_memory(process)
        close_all(process)  # Capítulo 7.
        # Los hijos que deja huérfanos ya no tienen a quién avisar.
        for other in self.process_table.live_processes():
            if other.parent_pid == process.pid:
                other.parent_pid = None
        self._record("exit", pid=process.pid, status=exit_status, reason=reason)
        if process.parent_pid is not None:
            self.wakeup(("wait", process.parent_pid))

    def free_memory(self, process):
        for frame_number in process.frames:
            self.frame_allocator.free_frame(frame_number)
        process.frames = []
        process.page_table = []
        release_shared_page_if_unused(self)  # Capítulo 6.
        # Capítulo 5: también sus copias en el disco.
        for slot in process.swap_slots.values():
            self.swap.free_slot(slot)
        process.swap_slots = {}

    # --- Dormir y despertar (capítulo 3) -------------------------------------

    def sleep(self, process, channel):
        """El proceso deja de competir por la CPU hasta que alguien lo despierte.

        `channel` es cualquier valor que identifique aquello que espera. Quien
        provoque ese suceso llamará a wakeup con el mismo valor.
        """
        process.state = ProcessState.SLEEPING
        process.sleep_channel = channel
        self._record("sleep", pid=process.pid, channel=str(channel))

    def wakeup(self, channel):
        """Despierta a todos los procesos que duermen en `channel`."""
        for process in self.process_table.live_processes():
            if process.state == ProcessState.SLEEPING and process.sleep_channel == channel:
                process.state = ProcessState.RUNNABLE
                process.sleep_channel = None
                self.scheduler.add_ready_process(process)
                self._record("wakeup", pid=process.pid, channel=str(channel))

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
            sleeping = [process.pid for process in self.process_table.live_processes()
                        if process.state == ProcessState.SLEEPING]
            if sleeping:
                # Todos esperan algo que ya nunca va a pasar: bloqueo total.
                self._record("deadlock", sleeping=tuple(sleeping))
            else:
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

    def record_event(self, kind, **details):
        """Anota un suceso en la traza. Lo usan también las llamadas al sistema."""
        self._record(kind, **details)

    def _record(self, kind, **details):
        if self.machine.trace is not None:
            self.machine.trace.record(self.machine.instructions_executed, "kernel", kind, **details)
