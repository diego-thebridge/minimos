# Capítulo 4 del libro: book/04-paginacion.md.
#
# Dos programas para ver la paginación en acción:
#
#   datos    pide 300 bytes más con sbrk (llamada 7), escribe 1234 al final
#            del trozo nuevo, lo vuelve a leer y lo imprime.
#   vándalo  intenta escribir encima de su propio código, que es de solo
#            lectura. La MMU lo impide y el kernel lo mata.

DATA_SOURCE = """
        LOADI r0, 7            ; sbrk(300)
        LOADI r1, 300
        SYSCALL                ; r0 = dónde empieza el trozo nuevo (0x8100)
        MOV r3, r0
        ADDI r3, 298           ; la última palabra del trozo nuevo
        LOADI r2, 1234
        STORE r2, [r3]         ; memoria[r3] = 1234
        LOAD r1, [r3]          ; y la leemos de vuelta
        LOADI r0, 1            ; print_number(r1)
        SYSCALL
        LOADI r0, 0            ; exit(0)
        LOADI r1, 0
        SYSCALL
"""

VANDAL_SOURCE = """
        LOADI r3, 0            ; la dirección 0: la primera instrucción
        LOADI r2, 0xFFFF
        STORE r2, [r3]         ; ¡intenta escribir encima de su código!
        LOADI r0, 0
        LOADI r1, 0
        SYSCALL
"""

# Cuántas instrucciones ejecuta "datos" hasta su STORE incluido.
DATA_INSTRUCTIONS_UNTIL_STORE = 7
