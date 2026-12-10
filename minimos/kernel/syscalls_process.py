# Capítulo 3 del libro: book/03-llamadas-al-sistema.md (sección "fork, exec, exit y wait").
#
# Las cuatro llamadas con las que Unix crea y gestiona procesos:
#   fork()   copia el proceso: a partir de ahí hay dos, padre e hijo.
#   exec(t)  cambia el programa del proceso por otro (t = "nombre argumentos").
#   exit(c)  termina el proceso con el código c.
#   wait()   espera a que termine un hijo y recoge su código.

from minimos.machine import INSTRUCTION_SIZE, CpuContext, PageTableEntry

from .files import share_all
from .loader import ARGUMENTS_ADDRESS, HEAP_START, MAX_ARGUMENT_LENGTH, STACK_TOP, load_program
from .paging import make_resident, read_page_content
from .process import ProcessState
from .user_memory import BadUserAddress, copy_string_from_user, copy_to_user

ERROR = 0xFFFF
MAX_EXEC_LINE = 64  # El texto que recibe exec, como mucho.


def sys_exit(kernel, process, exit_status, _unused_1, _unused_2):
    kernel.terminate_process(process, exit_status=exit_status)
    return None


def sys_getpid(kernel, process, _unused_1, _unused_2, _unused_3):
    return process.pid


def sys_fork(kernel, process, _unused_1, _unused_2, _unused_3):
    """Crea un hijo idéntico al padre. Al padre le devuelve el pid del hijo;
    al hijo, 0. Es la única pista que tiene cada uno para saber quién es."""
    try:
        child = kernel.process_table.allocate(process.name)
    except RuntimeError:
        return ERROR  # La tabla de procesos está llena.

    try:
        child.page_table, child.frames = copy_memory(kernel, process)
    except MemoryError:
        kernel.process_table.release(child)
        return ERROR

    child.parent_pid = process.pid
    child.priority = process.priority
    child.break_address = process.break_address
    share_all(process, child)  # Capítulo 7: el hijo hereda los ficheros abiertos.
    # Los registros del hijo son una copia de los del padre, con el pc ya
    # avanzado tras la SYSCALL. Solo cambia r0: el hijo recibe un 0.
    child.saved_context = process.saved_context.copy()
    child.saved_context.registers[0] = 0
    child.state = ProcessState.RUNNABLE
    kernel.scheduler.add_ready_process(child)
    kernel.record_event("spawn", pid=child.pid, name=child.name, parent=process.pid)
    return child.pid


def copy_memory(kernel, parent):
    """Copia página a página la memoria del padre en marcos nuevos.

    Cada página del hijo tiene los mismos permisos que la del padre.
    """
    machine = kernel.machine
    page_size = machine.page_size
    page_table = [None] * len(parent.page_table)
    frames = []
    try:
        for virtual_page, parent_entry in enumerate(parent.page_table):
            if parent_entry is None:
                continue
            if parent_entry.present and parent_entry.frame == kernel.shared_frame:
                # Capítulo 6: la página compartida no se copia; el hijo ve el
                # mismo marco que el padre.
                page_table[virtual_page] = PageTableEntry(parent_entry.frame, writable=parent_entry.writable)
                continue
            # Primero leemos la página del padre (de la RAM o, desde el
            # capítulo 5, del disco) y luego reservamos el marco del hijo:
            # reservar puede echar al disco justo esa página del padre.
            content = read_page_content(kernel, parent, virtual_page)
            child_frame = kernel.frame_allocator.allocate_frame()
            frames.append(child_frame)
            machine.write_physical(child_frame * page_size, content)
            page_table[virtual_page] = PageTableEntry(child_frame, writable=parent_entry.writable)
    except MemoryError:
        for frame in frames:
            kernel.frame_allocator.free_frame(frame)
        raise
    return page_table, frames


def sys_wait(kernel, process, _unused_1, _unused_2, _unused_3):
    """Espera a que termine un hijo. Devuelve su pid en r0 y su código en r1.

    Si no tiene hijos, devuelve -1. Si tiene hijos pero ninguno ha terminado,
    el proceso se duerme. Truco: antes de dormirlo, el kernel retrasa su pc
    para que vuelva a apuntar a la SYSCALL. Cuando un hijo termine y lo
    despierte, el proceso repetirá la llamada wait y esta vez sí encontrará
    un hijo terminado.
    """
    children = [other for other in kernel.process_table.live_processes() if other.parent_pid == process.pid]
    if not children:
        return ERROR

    for child in children:
        if child.state == ProcessState.ZOMBIE:
            process.saved_context.registers[1] = child.exit_status & 0xFFFF
            child_pid = child.pid
            # Ahora sí: el hueco del hijo en la tabla queda libre.
            kernel.process_table.release(child)
            return child_pid

    process.saved_context.program_counter -= INSTRUCTION_SIZE
    kernel.sleep(process, ("wait", process.pid))
    return None


def sys_exec(kernel, process, line_address, _unused_1, _unused_2):
    """exec("nombre argumentos"): sustituye el programa del proceso.

    Si todo va bien, exec no vuelve: el proceso empieza el programa nuevo
    desde el principio, con r1 = dirección del texto de los argumentos y
    r2 = su longitud. Si el programa no existe, devuelve -1 y el proceso
    sigue con su programa de siempre.
    """
    make_resident(kernel, process, line_address, MAX_EXEC_LINE)
    try:
        line = copy_string_from_user(kernel.machine, process, line_address, MAX_EXEC_LINE)
    except BadUserAddress:
        return ERROR
    words = line.strip().split(" ", 1)
    name = words[0]
    argument = words[1].encode("utf-8") if len(words) == 2 else b""

    program = kernel.find_program(name)
    if program is None:
        return ERROR

    # A partir de aquí ya no hay vuelta atrás: se tira la memoria vieja.
    kernel.free_memory(process)
    try:
        process.page_table, process.frames = load_program(kernel.machine, kernel.frame_allocator, program)
    except MemoryError:
        kernel.terminate_process(process, exit_status=-1, reason="exec: no queda memoria")
        return None
    argument = argument[:MAX_ARGUMENT_LENGTH]
    copy_to_user(kernel.machine, process, ARGUMENTS_ADDRESS, argument + b"\0")

    registers = [0, ARGUMENTS_ADDRESS, len(argument), 0]
    process.saved_context = CpuContext(registers, 0, STACK_TOP)  # pila vacía
    process.break_address = HEAP_START
    process.name = name
    kernel.record_event("exec", pid=process.pid, name=name)
    return None
