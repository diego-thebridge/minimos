# Capítulo 8 · Ejercicio "rómpelo": una shell que no espera.
# Enunciado en enunciado.md, en esta misma carpeta.
#
# Esta es una copia exacta de RUN_COMMAND_SOURCE (minimos/programs/shell.py).
# Borra las dos líneas que hacen wait().

RUN_COMMAND = """
        LOADI r0, 3            ; fork()
        SYSCALL
        JZ r0, hijo
        LOADI r0, 4            ; el padre espera a que termine la orden
        SYSCALL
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
