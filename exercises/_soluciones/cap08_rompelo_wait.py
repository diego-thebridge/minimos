# Solución del ejercicio cap08_rompelo_wait.
#
# Sin wait, la shell escribe el indicador y lee la línea siguiente sin
# esperar al hijo: los ecos y los "$ " salen mezclados. Además, nadie recoge
# a los hijos que terminan: se quedan como zombis. La shell más 7 zombis
# llenan las 8 casillas de la tabla de procesos, así que a partir de la
# octava orden fork devuelve -1. Como -1 no es 0, la shell cree que es el
# padre y sigue como si nada: esas órdenes no se ejecutan. Salen 7 ecos.

RUN_COMMAND = """
        LOADI r0, 3            ; fork()
        SYSCALL
        JZ r0, hijo
        JMP indicador
hijo:
        LOADI r0, 5            ; exec(línea)
        LOADI r1, 0x8090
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


ECOS_QUE_SALEN = 7
