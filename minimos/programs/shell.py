# Capítulo 8 del libro: book/08-shell.md.
#
# La shell de MinimOS, en su propio ensamblador. Hace lo mismo que
# cualquier shell de Unix, en su versión más pequeña:
#
#   1. Escribe el indicador "$ ".
#   2. Lee una línea del teclado (descriptor 0).
#   3. Si no queda nada que leer, termina. Si la línea está vacía, vuelve a 1.
#   4. fork(). El hijo hace exec(línea): exec ya sabe separar el nombre del
#      programa de sus argumentos. Si exec falla, el hijo avisa y termina.
#   5. El padre espera al hijo con wait() y vuelve a 1.
#
# La línea se guarda en 0x8090. read no pone un byte 0 al final, y exec lo
# necesita para saber dónde acaba el texto: lo ponemos nosotros.

LINE_BUFFER = 0x8090
LINE_MAX = 62  # Deja sitio para el byte 0 dentro de la página de datos.

PROMPT_SOURCE = """
indicador:
        LOADI r0, 6            ; write(1, "$ ", 2)
        LOADI r1, 1
        LOADI r2, dolar
        LOADI r3, 2
        SYSCALL
"""

READ_LINE_SOURCE = f"""
        LOADI r0, 13           ; read(0, línea, {LINE_MAX})
        LOADI r1, 0
        LOADI r2, {LINE_BUFFER}
        LOADI r3, {LINE_MAX}
        SYSCALL
        JZ r0, salir           ; 0 bytes: no hay más que leer
        LOADI r3, {LINE_BUFFER}
        ADD r3, r0             ; r3 = justo detrás de lo leído
        LOADI r2, 0
        STORE r2, [r3]         ; el byte 0 que necesita exec
        ADDI r0, -1
        JZ r0, indicador       ; solo había un salto de línea: línea vacía
"""

BUILTINS_SOURCE = ""  # Órdenes internas: el ejercicio "cámbialo" añade exit.

RUN_COMMAND_SOURCE = f"""
        LOADI r0, 3            ; fork()
        SYSCALL
        JZ r0, hijo
        LOADI r0, 4            ; el padre espera a que termine la orden
        SYSCALL
        JMP indicador
hijo:
        LOADI r0, 5            ; exec(línea)
        LOADI r1, {LINE_BUFFER}
        SYSCALL
        LOADI r0, 6            ; si exec vuelve, la orden no existe
        LOADI r1, 1
        LOADI r2, no_existe
        LOADI r3, 23
        SYSCALL
        LOADI r0, 0            ; exit(1)
        LOADI r1, 1
        SYSCALL
salir:
        LOADI r0, 0            ; exit(0)
        LOADI r1, 0
        SYSCALL
dolar:
        .string "$ "
no_existe:
        .string "sh: no existe la orden\\n"
"""


def make_shell_source(builtins=BUILTINS_SOURCE, run_command=RUN_COMMAND_SOURCE):
    return PROMPT_SOURCE + READ_LINE_SOURCE + builtins + run_command


SHELL_SOURCE = make_shell_source()
