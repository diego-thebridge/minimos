# Comprobaciones del ejercicio. Reciben el módulo con tu sbrk.

from minimos.kernel.loader import HEAP_START
from minimos.kernel.syscalls import SYSCALL_SBRK
from tests.helpers import make_kernel, spawn_source

EXIT = """
    LOADI r0, 0
    LOADI r1, 0
    SYSCALL
"""

GROW_AND_SHRINK = """
    LOADI r0, 7            ; sbrk(1000)
    LOADI r1, 1000
    SYSCALL
    LOADI r0, 7            ; sbrk(-1000): 0xFC18 es -1000 en 16 bits
    LOADI r1, 0xFC18
    SYSCALL
    MOV r1, r0
    LOADI r0, 1            ; print_number(lo que devolvió el segundo sbrk)
    SYSCALL
    LOADI r0, 7            ; sbrk(0): ¿dónde está ahora el break?
    LOADI r1, 0
    SYSCALL
    MOV r1, r0
    LOADI r0, 1
    SYSCALL
    LOADI r0, 7            ; sbrk(-1): ya no queda nada que devolver
    LOADI r1, 0xFFFF
    SYSCALL
    MOV r1, r0
    LOADI r0, 1
    SYSCALL
""" + EXIT


def kernel_with(solution):
    machine, kernel, trace = make_kernel()
    kernel.syscall_table[SYSCALL_SBRK] = ("sbrk", solution.sys_sbrk)
    return machine, kernel, trace


def check_shrink_returns_old_break(solution):
    _machine, kernel, _trace = kernel_with(solution)
    spawn_source(kernel, "p", GROW_AND_SHRINK)
    kernel.run()
    printed = [number for _pid, number in kernel.printed_numbers]
    assert printed[:1] == [HEAP_START + 1000], "sbrk(-1000) debe devolver el break antiguo"
    assert printed[1:2] == [HEAP_START], "tras encoger, el break debe volver a 0x8100"
    assert printed[2:] == [0xFFFF], "no se puede encoger por debajo de 0x8100: devuelve -1"


def check_shrink_frees_pages(solution):
    machine, kernel, _trace = kernel_with(solution)
    process = spawn_source(kernel, "p", GROW_AND_SHRINK)
    free_at_start = kernel.frame_allocator.free_frame_count()
    kernel.schedule()
    machine.run(max_instructions=6)  # justo tras el segundo sbrk
    first_heap_page = HEAP_START // machine.page_size
    heap_pages = [n for n, entry in enumerate(process.page_table)
                  if entry is not None and n >= first_heap_page]
    assert heap_pages == [], f"siguen mapeadas las páginas {heap_pages}"
    assert kernel.frame_allocator.free_frame_count() == free_at_start, (
        "los marcos de las páginas quitadas tienen que volver al repartidor"
    )


def check_freed_memory_is_gone(solution):
    _machine, kernel, trace = kernel_with(solution)
    spawn_source(kernel, "p", f"""
        LOADI r0, 7            ; sbrk(10)
        LOADI r1, 10
        SYSCALL
        LOADI r0, 7            ; sbrk(-10)
        LOADI r1, 0xFFF6
        SYSCALL
        LOADI r3, {HEAP_START}
        LOAD r1, [r3]          ; esta memoria ya no es nuestra
    """ + EXIT)
    kernel.run()
    status = [dict(event.details)["status"] for event in trace.events_of_kind("exit")]
    assert status == [-1], "leer memoria ya devuelta tiene que provocar un fallo de página"

