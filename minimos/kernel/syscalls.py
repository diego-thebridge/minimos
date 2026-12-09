# Capítulo 1 del libro: book/01-procesos.md (sección "Terminar e imprimir").
# El capítulo 3 explica las llamadas al sistema a fondo y añade muchas más.
#
# Una llamada al sistema es un programa pidiendo algo al kernel. Convención:
#   - r0 lleva el número de la llamada.
#   - r1 lleva el argumento.
# De momento solo hay dos llamadas: las mínimas para que un proceso pueda
# enseñar resultados y terminar.

from minimos.machine import INSTRUCTION_SIZE

SYSCALL_EXIT = 0
SYSCALL_PRINT_NUMBER = 1


def handle_system_call(kernel, process):
    """Atiende la llamada al sistema que acaba de hacer `process`."""
    context = process.saved_context

    # El pc apunta a la propia instrucción SYSCALL. Al volver, el programa
    # tiene que seguir por la siguiente, no repetir la llamada.
    context.program_counter += INSTRUCTION_SIZE

    syscall_number = context.registers[0]
    argument = context.registers[1]

    if syscall_number == SYSCALL_EXIT:
        kernel.terminate_process(process, exit_status=argument)
    elif syscall_number == SYSCALL_PRINT_NUMBER:
        kernel.print_number(process, argument)
    else:
        kernel.terminate_process(process, exit_status=-1, reason=f"llamada al sistema desconocida: {syscall_number}")
