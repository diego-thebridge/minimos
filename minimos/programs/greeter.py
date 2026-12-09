# Capítulo 3 del libro: book/03-llamadas-al-sistema.md.
#
# Dos programas para enseñar fork, exec, exit y wait:
#
#   launcher  hace fork; el hijo hace exec("saluda MinimOS") y el padre
#             espera con wait e imprime el código de salida del hijo.
#   saluda    escribe "hola, " seguido de sus argumentos y termina con un
#             código de salida igual a la longitud de los argumentos.
#
# Llamadas al sistema que usan (número en r0):
#   0 exit(código)   1 print_number(n)   3 fork()   4 wait()
#   5 exec(texto)    6 write(fd, dirección, longitud)

VARIABLES_ADDRESS = 0x8080  # Ver el mapa de memoria en minimos/kernel/loader.py


def make_launcher_source(command="saluda MinimOS"):
    return f"""
        LOADI r0, 3            ; fork()
        SYSCALL
        JZ r0, hijo            ; el hijo recibe un 0; el padre, el pid del hijo
    padre:
        LOADI r0, 4            ; wait(): r0 = pid del hijo, r1 = su código
        SYSCALL
        LOADI r0, 1            ; print_number(r1)
        SYSCALL
        LOADI r0, 0            ; exit(0)
        LOADI r1, 0
        SYSCALL
    hijo:
        LOADI r0, 5            ; exec(orden)
        LOADI r1, orden
        SYSCALL
        LOADI r0, 0            ; si exec vuelve es que ha fallado: exit(1)
        LOADI r1, 1
        SYSCALL
    orden:
        .string "{command}"
    """


GREETER_SOURCE = f"""
        ; Al empezar, exec deja en r1 la dirección de los argumentos y en r2
        ; su longitud. Las guardamos en variables porque vamos a necesitar
        ; los registros para otras llamadas.
        LOADI r3, {VARIABLES_ADDRESS}
        STORE r1, [r3]         ; variable 0: dirección de los argumentos
        ADDI r3, 2
        STORE r2, [r3]         ; variable 1: longitud

        LOADI r0, 6            ; write(1, "hola, ", 6)
        LOADI r1, 1
        LOADI r2, saludo
        LOADI r3, 6
        SYSCALL

        LOADI r3, {VARIABLES_ADDRESS}
        LOAD r2, [r3]          ; r2 = dirección de los argumentos
        ADDI r3, 2
        LOAD r3, [r3]          ; r3 = longitud
        LOADI r0, 6            ; write(1, argumentos, longitud)
        LOADI r1, 1
        SYSCALL

        LOADI r0, 6            ; write(1, "\\n", 1)
        LOADI r1, 1
        LOADI r2, salto
        LOADI r3, 1
        SYSCALL

        LOADI r3, {VARIABLES_ADDRESS + 2}
        LOAD r1, [r3]          ; r1 = longitud de los argumentos
        LOADI r0, 0            ; exit(longitud)
        SYSCALL
    saludo:
        .string "hola, "
    salto:
        .string "\\n"
"""
