# Capítulo 2 del libro: book/02-planificacion.md.
#
# Un programa que solo calcula: da vueltas a un bucle sin pedir nada al
# kernel, imprime su número de identificación y termina. Como nunca hace una
# llamada al sistema hasta el final, la única forma de quitarle la CPU antes
# es la interrupción de reloj.
#
# Cada vuelta del bucle son 2 instrucciones, así que el programa ejecuta
# exactamente 2 * iterations + 7 instrucciones en total.


def make_busy_loop_source(iterations, label_number):
    return f"""
        LOADI r2, {iterations}         ; r2 = vueltas que faltan
    bucle:
        ADDI r2, -1
        JNZ r2, bucle
        LOADI r0, 1            ; llamada al sistema 1: imprimir
        LOADI r1, {label_number}       ; ...nuestro número, para saber quién acabó
        SYSCALL
        LOADI r0, 0            ; llamada al sistema 0: exit
        LOADI r1, 0
        SYSCALL
    """


def make_infinite_loop_source():
    """Un programa que no termina nunca y no suelta la CPU por su cuenta."""
    return """
    bucle:
        ADDI r2, 1
        JMP bucle
    """
